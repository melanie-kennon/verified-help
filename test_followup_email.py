"""Fake-data tests for the once-only Verified Aid log-in email.

Run with: python3 test_followup_email.py

Uses a throwaway SQLite file and fake senders/openers only. It never
touches Turso, Render, Resend, or a real professional.
"""

import io
import json
import os
import sqlite3
import sys
import tempfile
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for _key in ("TURSO_DATABASE_URL", "TURSO_AUTH_TOKEN",
             "ALLOW_DEMO_LOGINS"):
    os.environ.pop(_key, None)

import app as appmod  # noqa: E402
import followup_email  # noqa: E402

PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


# --- wording and sender settings -------------------------------------------

text = followup_email.message_text("Dr. Jane Smith")
check("title is skipped for first name", text.startswith("Hi Jane,\n"))
check("approved subject is exact",
      followup_email.SUBJECT
      == "You're in — you can now log in to Verified Aid")
check("login link is in approved wording",
      "https://verifiedaid.org/login" in text)
check("wording has Melanie's sign-off and slogan",
      "— Melanie Kennon" in text and "Real help, right now" in text)
check("no password value can be in wording",
      "password_hash" not in text and "secret-password" not in text)

complete = {
    "VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED": "1",
    "RESEND_API_KEY": "fake-key",
    "VERIFIED_AID_EMAIL_FROM": "Verified Aid <hello@mail.verifiedaid.org>",
    "VERIFIED_AID_EMAIL_REPLY_TO": "melanie@fake-inbox.org",
}
check("complete explicit settings enable",
      followup_email.settings_from_env(complete) is not None)
for missing in complete:
    partial = dict(complete)
    partial.pop(missing)
    check("missing %s stays disabled" % missing,
          followup_email.settings_from_env(partial) is None)
check("enabled flag must be exactly 1",
      followup_email.settings_from_env(
          dict(complete, VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED="yes"))
      is None)
check("known and reserved test addresses are suppressed",
      followup_email.is_test_account("test@test.com")
      and followup_email.is_test_account("a@example.org")
      and followup_email.is_test_account("a@agency.test"))

# --- Resend HTTPS request, with a fake opener ------------------------------

settings = followup_email.settings_from_env(complete)
seen = {}


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b'{"id": "fake-message-id"}'


def fake_opener(request, timeout=None):
    seen["url"] = request.full_url
    seen["timeout"] = timeout
    seen["payload"] = json.loads(request.data.decode("utf-8"))
    seen["idempotency"] = request.get_header("Idempotency-key")
    seen["auth_present"] = bool(request.get_header("Authorization"))
    return FakeResponse()


result = followup_email.send_via_resend(
    settings,
    {"id": 42, "name": "Jane Smith",
     "work_email": "jane@fake-county-agency.org"},
    opener=fake_opener)
check("fake Resend success is sent",
      result == ("sent", "fake-message-id", None))
check("HTTPS endpoint and timeout",
      seen["url"] == "https://api.resend.com/emails"
      and seen["timeout"] == 10)
check("payload has from/to/reply/subject/text only",
      set(seen["payload"])
      == {"from", "to", "reply_to", "subject", "text"})
check("per-account idempotency key",
      seen["idempotency"] == "verified-aid-followup/42"
      and seen["auth_present"])

# --- a sender address missing its closing bracket is fixed ---------------

broken = dict(complete)
broken["VERIFIED_AID_EMAIL_FROM"] = "Verified Aid <hello@mail.verifiedaid.org"
fixed_settings = followup_email.settings_from_env(broken)
check("sender missing its closing bracket still enables",
      fixed_settings is not None)
check("the missing closing bracket is put back",
      fixed_settings["from"] == "Verified Aid <hello@mail.verifiedaid.org>")
check("a good sender address is left alone",
      followup_email.settings_from_env(complete)["from"]
      == "Verified Aid <hello@mail.verifiedaid.org>")
plain = dict(complete)
plain["VERIFIED_AID_EMAIL_FROM"] = "hello@mail.verifiedaid.org"
check("a plain address with no bracket is left alone",
      followup_email.settings_from_env(plain)["from"]
      == "hello@mail.verifiedaid.org")
seen.clear()
result = followup_email.send_via_resend(
    fixed_settings,
    {"id": 44, "name": "Jane Smith",
     "work_email": "jane@fake-county-agency.org"},
    opener=fake_opener)
check("the fixed sender is what the send call carries",
      result == ("sent", "fake-message-id", None)
      and seen["payload"]["from"]
      == "Verified Aid <hello@mail.verifiedaid.org>")


def raising_opener(exc):
    def opener(request, timeout=None):
        raise exc
    return opener


pro = {"id": 43, "name": "Jane Smith",
       "work_email": "jane@fake-county-agency.org"}
check("403 is a definite failure",
      followup_email.send_via_resend(
          settings, pro, opener=raising_opener(urllib.error.HTTPError(
              "https://api.resend.com/emails", 403, "no", {}, io.BytesIO())))
      == ("failed", None, "http_403"))
check("500 is uncertain",
      followup_email.send_via_resend(
          settings, pro, opener=raising_opener(urllib.error.HTTPError(
              "https://api.resend.com/emails", 500, "?", {}, io.BytesIO())))
      == ("uncertain", None, "http_500"))
check("network error is uncertain",
      followup_email.send_via_resend(
          settings, pro,
          opener=raising_opener(urllib.error.URLError("timeout")))
      == ("uncertain", None, "network_error"))

# --- Admin transitions on a throwaway database -----------------------------

tmp = tempfile.mkdtemp(prefix="verified-aid-email-test-")
db_path = os.path.join(tmp, "test.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
conn.executescript("""
CREATE TABLE professionals (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    organization TEXT NOT NULL, work_email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL, password_hash TEXT NOT NULL,
    approved INTEGER DEFAULT 0, paid INTEGER DEFAULT 0,
    free_until TEXT,
    created_at TEXT);
CREATE TABLE admin_actions (
    id INTEGER PRIMARY KEY, action TEXT NOT NULL, detail TEXT,
    created_at TEXT);
""")

people = [
    # id, name, email, approved, paid
    (1, "Existing Person", "existing@fake-agency.org", 1, 1),
    (2, "Disabled Person", "disabled@fake-agency.org", 1, 0),
    (3, "Dr. Jane Smith", "jane@fake-county-agency.org", 0, 0),
    (4, "Approve Person", "approve@fake-agency.org", 0, 1),
    (5, "Test Client", "test@test.com", 0, 0),
    (6, "Uncertain Person", "uncertain@fake-agency.org", 0, 0),
    (7, "Failed Person", "failed@fake-agency.org", 0, 0),
    (8, "Waiting Person", "waiting@fake-agency.org", 0, 0),
]
conn.executemany(
    "INSERT INTO professionals (id, name, organization, work_email,"
    " role, password_hash, approved, paid, created_at)"
    " VALUES (?, ?, 'Fake Agency', ?, 'Social worker',"
    " 'fake-hash-never-emailed', ?, ?, datetime('now'))", people)
conn.commit()
followup_email.ensure_schema_and_baseline(conn)
followup_email.ensure_schema_and_baseline(conn)  # restart-safe
markers = {r["professional_id"]: r["status"] for r in conn.execute(
    "SELECT * FROM professional_followup_emails")}
check("baseline marks only existing access",
      markers == {1: "existing", 2: "existing"})
conn.close()

appmod.DB_PATH = db_path
appmod._db_ready = True  # minimal fake DB; do not seed the directory
appmod.app.config["TESTING"] = True
client = appmod.app.test_client()
with client.session_transaction() as session:
    session["is_admin"] = True

calls = []
behaviour = {"result": ("sent", "fake-id", None)}


def fake_sender(sender_settings, professional):
    calls.append(dict(professional))
    return behaviour["result"]


followup_email.send_via_resend = fake_sender


def marker(pro_id):
    c = sqlite3.connect(db_path)
    c.row_factory = sqlite3.Row
    row = c.execute(
        "SELECT * FROM professional_followup_emails"
        " WHERE professional_id = ?", (pro_id,)).fetchone()
    c.close()
    return row


def set_sender_enabled(enabled):
    for key, value in complete.items():
        if enabled:
            os.environ[key] = value
        else:
            os.environ.pop(key, None)


# Disabled at approval: no call, and no stale queue when enabled later.
set_sender_enabled(False)
r = client.post("/admin/professional/8/approve")
check("disabled approve action still activates", r.status_code == 302)
check("disabled transition makes no network call", calls == [])
check("disabled transition is durably recorded",
      marker(8)["status"] == "not_sent_disabled")
r = client.post("/admin/professional/2/paid")
check("disabled paid action changes nothing for an old account",
      calls == [] and marker(2)["status"] == "existing")

set_sender_enabled(True)
client.post("/admin/professional/8/paid")
check("account approved while disabled is not emailed later",
      calls == [])
client.post("/admin/professional/2/unpaid")
client.post("/admin/professional/2/paid")
check("account approved before this feature is never backfilled",
      calls == [] and marker(2)["status"] == "existing")

# Existing account: toggle cannot turn it into a backfill.
client.post("/admin/professional/1/unpaid")
client.post("/admin/professional/1/paid")
check("existing account is never backfilled",
      calls == [] and marker(1)["status"] == "existing")

# A new approval sends exactly once — on free days, before any payment.
client.post("/admin/professional/3/approve")
check("new approval sends once",
      len(calls) == 1 and calls[0]["id"] == 3
      and "password_hash" not in calls[0])
check("sent marker is durable", marker(3)["status"] == "sent")
client.post("/admin/professional/3/paid")
check("marking paid later sends no second email", len(calls) == 1)
client.post("/admin/professional/3/unpaid")
client.post("/admin/professional/3/paid")       # toggle
check("repeats and toggles do not resend", len(calls) == 1)

# Approval can be the action that completes access (paid first).
client.post("/admin/professional/4/approve")
check("approve-after-paid sends once",
      len(calls) == 2 and marker(4)["status"] == "sent")

# Test account is suppressed at approval, like it was at paid.
client.post("/admin/professional/5/approve")
check("test account is suppressed",
      len(calls) == 2 and marker(5)["status"] == "suppressed_test")

# Uncertain and failed outcomes block automatic duplicates.
behaviour["result"] = ("uncertain", None, "network_error")
client.post("/admin/professional/6/approve")
client.post("/admin/professional/6/paid")
client.post("/admin/professional/6/unpaid")
client.post("/admin/professional/6/paid")
check("uncertain outcome is recorded and never auto-retried",
      len(calls) == 3 and marker(6)["status"] == "uncertain")

behaviour["result"] = ("failed", None, "http_403")
client.post("/admin/professional/7/approve")
client.post("/admin/professional/7/paid")
client.post("/admin/professional/7/unpaid")
client.post("/admin/professional/7/paid")
check("failed outcome is recorded and never auto-retried",
      len(calls) == 4 and marker(7)["status"] == "failed")

# A restart sweep cannot create mail for any of these accounts.
c = sqlite3.connect(db_path)
c.row_factory = sqlite3.Row
followup_email.ensure_schema_and_baseline(c)
c.close()
check("restart sweep sends nothing", len(calls) == 4)

set_sender_enabled(False)
print("\n%d checks passed" % PASSED)
