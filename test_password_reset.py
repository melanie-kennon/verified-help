"""Tests for the Verified Aid password reset flow (Dec 22, 2026).

Run with: python3 test_password_reset.py

Uses a throwaway SQLite file and a fake sender only. It never
touches Turso, Render, Resend, or a real professional.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _key in ("TURSO_DATABASE_URL", "TURSO_AUTH_TOKEN",
             "ALLOW_DEMO_LOGINS"):
    os.environ.pop(_key, None)

os.environ["VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED"] = "1"
os.environ["RESEND_API_KEY"] = "fake-key"
os.environ["VERIFIED_AID_EMAIL_FROM"] = \
    "Verified Aid <hello@mail.verifiedaid.org>"
os.environ["VERIFIED_AID_EMAIL_REPLY_TO"] = "melanie@fake-inbox.org"
os.environ["ADMIN_PASSWORD"] = "owner-test-password"

TEST_DB = "/tmp/test_verifiedhelp_pwreset.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import followup_email  # noqa: E402
import password_reset  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True

client = appmod.app.test_client()

PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


SENT = []


def fake_sender(settings, professional, reset_url, reset_id):
    SENT.append({"settings": settings, "professional": professional,
                 "reset_url": reset_url, "reset_id": reset_id})
    return "sent", "fake-message-id", None


real_reset_sender = password_reset.send_reset_email
password_reset.send_reset_email = fake_sender

EMAIL = "worker@realagency.org"
OLD_PW = "old-password-1"
NEW_PW = "new-password-2"


def db():
    return appmod.get_db()


with appmod.app.app_context():
    # --- the account under test ------------------------------------
    r = client.post("/signup", data={
        "name": "Pat Worker", "organization": "Real Agency",
        "work_email": EMAIL, "role": "Social worker",
        "password": OLD_PW})
    check("signup accepted", r.status_code == 200)
    d = db()
    d.execute("UPDATE professionals SET approved = 1, paid = 1"
              " WHERE work_email = ?", (EMAIL,))
    d.commit()

    # --- login page points at the reset flow ------------------------
    r = client.get("/login")
    check("login page shows forgot password link",
          r.status_code == 200 and b"Forgot your password?" in r.data
          and b"/forgot-password" in r.data)
    r = client.get("/forgot-password")
    check("forgot page opens with the form",
          r.status_code == 200 and b"Send the reset link" in r.data)

    # --- unknown email: same page, no email, no row -----------------
    rows_before = d.execute(
        "SELECT COUNT(*) AS n FROM password_resets").fetchone()["n"]
    r = client.post("/forgot-password",
                    data={"work_email": "nobody@nowhere.org"})
    unknown_page = r.data
    check("unknown email gets the check-your-email page",
          r.status_code == 200 and b"Check your email" in r.data)
    check("unknown email sends nothing", len(SENT) == 0)
    rows_after = d.execute(
        "SELECT COUNT(*) AS n FROM password_resets").fetchone()["n"]
    check("unknown email stores nothing", rows_after == rows_before)

    # --- known email: same page, one email, hashed token ------------
    r = client.post("/forgot-password", data={"work_email": EMAIL})
    check("known email gets the same public answer",
          r.status_code == 200 and r.data == unknown_page)
    check("known email sends exactly one email", len(SENT) == 1)
    mail = SENT[0]
    check("email goes to the account address",
          mail["professional"]["work_email"] == EMAIL)
    token = mail["reset_url"].rsplit("/", 1)[1]
    check("email carries the reset link",
          mail["reset_url"].startswith(
              "https://verifiedaid.org/reset-password/") and token)
    row = d.execute("SELECT * FROM password_resets").fetchone()
    check("database stores a hash, not the token",
          row["token_hash"] != token and token not in row["token_hash"]
          and len(row["token_hash"]) == 64)
    check("link lives for one hour",
          row["expires_epoch"] - row["created_epoch"] == 3600)
    body = password_reset.message_text("Pat Worker", mail["reset_url"])
    check("email wording is plain and signed",
          "one hour" in body and "— Melanie Kennon" in body
          and "Real help, right now" in body)
    check("email never carries a password",
          OLD_PW not in body and "password_hash" not in body)
    check("subject is exact",
          password_reset.SUBJECT == "Reset your Verified Aid password")

    # --- the link opens the set-new-password page --------------------
    r = client.get("/reset-password/" + token)
    check("live link opens the new password page",
          r.status_code == 200 and b"Set a new password" in r.data)
    r = client.get("/reset-password/not-a-real-token")
    check("made-up link gets the dead-link page",
          r.status_code == 200
          and b"That link does not work anymore" in r.data)

    # --- too-short password is refused, link stays alive -------------
    r = client.post("/reset-password/" + token,
                    data={"password": "short"})
    check("short password refused",
          r.status_code == 200 and b"at least 8 characters" in r.data)
    r = client.get("/reset-password/" + token)
    check("link still works after a short try",
          r.status_code == 200 and b"Set a new password" in r.data)

    # --- reset works, old password dies, new password logs in --------
    r = client.post("/reset-password/" + token,
                    data={"password": NEW_PW})
    check("good reset sends her to log in",
          r.status_code == 302 and "/login" in r.headers["Location"])
    r = client.post("/login", data={"work_email": EMAIL,
                                    "password": OLD_PW})
    check("old password no longer works",
          r.status_code == 200 and b"Wrong email or password" in r.data)
    r = client.post("/login", data={"work_email": EMAIL,
                                    "password": NEW_PW})
    check("new password logs in",
          r.status_code == 302 and r.headers["Location"].endswith("/"))
    client.get("/logout")

    # --- a used link is dead ------------------------------------------
    r = client.get("/reset-password/" + token)
    check("used link gets the dead-link page",
          r.status_code == 200
          and b"That link does not work anymore" in r.data)
    ok = password_reset.complete_reset(db(), token, "x" * 20)
    check("used link cannot reset again", ok is False)

    # --- an expired link is dead ---------------------------------------
    result = password_reset.request_reset(db(), EMAIL)
    check("second request sends", result["status"] == "sent")
    token2 = SENT[-1]["reset_url"].rsplit("/", 1)[1]
    d = db()
    d.execute("UPDATE password_resets SET expires_epoch = 1"
              " WHERE used_epoch IS NULL")
    d.commit()
    r = client.get("/reset-password/" + token2)
    check("expired link gets the dead-link page",
          r.status_code == 200
          and b"That link does not work anymore" in r.data)

    # --- only the newest link works ------------------------------------
    password_reset.request_reset(db(), EMAIL, now=2000000000)
    token_a = SENT[-1]["reset_url"].rsplit("/", 1)[1]
    password_reset.request_reset(db(), EMAIL, now=2000000010)
    token_b = SENT[-1]["reset_url"].rsplit("/", 1)[1]
    check("asking again kills the older link",
          password_reset.find_valid_reset(db(), token_a,
                                          now=2000000020) is None)
    check("the newest link still works",
          password_reset.find_valid_reset(db(), token_b,
                                          now=2000000020) is not None)

    # --- no unlimited reset emails to one address ----------------------
    sent_before = len(SENT)
    statuses = [
        password_reset.request_reset(db(), EMAIL, now=2000010000 + i)
        ["status"] for i in range(4)]
    check("three sends an hour go out",
          statuses[:3] == ["sent", "sent", "sent"])
    check("the fourth in the hour is held back",
          statuses[3] == "limited")
    check("the held-back request sent nothing",
          len(SENT) == sent_before + 3)

    # --- what happened with the send is written down ------------------
    result = password_reset.request_reset(db(), EMAIL, now=2000030000)
    check("a later request still sends", result["status"] == "sent")
    row = db().execute(
        "SELECT * FROM password_resets ORDER BY id DESC LIMIT 1"
    ).fetchone()
    check("a sent email is recorded on its row",
          row["send_status"] == "sent"
          and row["send_detail"] == "fake-message-id")

    def failing_sender(settings, professional, reset_url, reset_id):
        return "failed", None, "http_403"

    result = password_reset.request_reset(
        db(), EMAIL, now=2000040000, sender=failing_sender)
    check("a refused send says failed", result["status"] == "failed")
    row = db().execute(
        "SELECT * FROM password_resets ORDER BY id DESC LIMIT 1"
    ).fetchone()
    check("the refusal is recorded on its row",
          row["send_status"] == "failed"
          and row["send_detail"] == "http_403")
    log = db().execute(
        "SELECT * FROM admin_actions WHERE action = ?",
        ("password reset email not sent",)).fetchall()
    check("the refusal lands in the admin log",
          len(log) == 1 and "http_403" in log[0]["detail"])

    result = password_reset.request_reset(db(), EMAIL, now=2000050000,
                                          env={})
    check("no sender settings says not sent",
          result["status"] == "not_sent_disabled")
    row = db().execute(
        "SELECT * FROM password_resets ORDER BY id DESC LIMIT 1"
    ).fetchone()
    check("the not-configured reason is recorded on its row",
          row["send_status"] == "not_sent_disabled"
          and row["send_detail"] == "sender_not_configured")
    log = db().execute(
        "SELECT * FROM admin_actions WHERE action = ?",
        ("password reset email not sent",)).fetchall()
    check("the not-configured send lands in the admin log too",
          len(log) == 2
          and "sender_not_configured" in log[1]["detail"])

    # --- no account: module says so, page never does -------------------
    result = password_reset.request_reset(
        db(), "ghost@realagency.org", now=2000002000)
    check("module reports no account privately",
          result["status"] == "no_account")

    # --- a sender address missing its closing bracket is fixed --------
    # The live dashboard value lost its ">" on Dec 23, 2026 and
    # Resend refused every reset email (http 422). The site now
    # repairs the address in the shared settings, before any send.
    broken_env = {
        "VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED": "1",
        "RESEND_API_KEY": "fake-key",
        "VERIFIED_AID_EMAIL_FROM":
            "Verified Aid <hello@mail.verifiedaid.org",
        "VERIFIED_AID_EMAIL_REPLY_TO": "melanie@fake-inbox.org",
    }
    result = password_reset.request_reset(db(), EMAIL,
                                          now=2000060000,
                                          env=broken_env)
    check("a broken sender address still sends the reset",
          result["status"] == "sent")
    check("the sender handed to the send call is fixed",
          SENT[-1]["settings"]["from"]
          == "Verified Aid <hello@mail.verifiedaid.org>")

    reset_seen = {}

    class FakeResetResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b'{"id": "fake-reset-id"}'

    def fake_reset_opener(request, timeout=None):
        reset_seen["payload"] = json.loads(
            request.data.decode("utf-8"))
        return FakeResetResponse()

    fixed_settings = followup_email.settings_from_env(broken_env)
    result = real_reset_sender(
        fixed_settings,
        {"id": 5, "name": "Pat Worker", "work_email": EMAIL},
        "https://verifiedaid.org/reset-password/fake-token", 99,
        opener=fake_reset_opener)
    check("the real reset send goes out with the fixed sender",
          result == ("sent", "fake-reset-id", None)
          and reset_seen["payload"]["from"]
          == "Verified Aid <hello@mail.verifiedaid.org>")

print("\n%d checks passed." % PASSED)
