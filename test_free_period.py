"""Tests for the 7 free days a new approved account starts with
(Dec 30, 2026). Run with:
python3 test_free_period.py

Uses a throwaway database file. Never touches the live site.

The rule being tested: when Melanie approves a NEW account in
Admin, the account gets 7 free days of full access, starting
that day. When the free days run out, an unpaid account locks
again, the same as any unpaid account. Marking paid works
exactly as before, free days or not. Accounts that were
already here — approved by hand in the database, with no free
days on their row — are untouched: no free days appear for
them, and paid still means paid.
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import followup_email  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

PASSED = 0
TODAY = datetime.date.today()


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def pro_row(email):
    with appmod.app.app_context():
        db = appmod.get_db()
        return db.execute(
            "SELECT * FROM professionals WHERE work_email = ?",
            (email,)).fetchone()


def set_free_until(email, value):
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET free_until = ?"
                   " WHERE work_email = ?", (value, email))
        db.commit()


def admin_login():
    r = client.post("/admin/login",
                    data={"password": "owner-test-password"},
                    follow_redirects=True)
    assert b"Admin" in r.data, "admin login"
    return r


# --- public pages say the free days are real -------------------------------

r = client.get("/")
check("landing page offers the 7 free days", b"7 days free" in r.data)
r = client.get("/subscribe")
check("pricing page offers the 7 free days", b"7 days free" in r.data)
r = client.get("/signup")
check("sign-up page offers the first 7 days free",
      b"first 7 days free" in r.data)
r = client.get("/preview")
check("preview page offers the 7 free days", b"7 days free" in r.data)

# --- a new sign-up, approved in Admin, starts its free days ----------------

r = client.post("/signup", data={
    "name": "Free Week Worker", "organization": "Helping Hands Org",
    "work_email": "freeweek@helpinghands.org", "role": "Case manager",
    "password": "free-week-password"}, follow_redirects=True)
check("sign-up is accepted", b"Request sent" in r.data)
row = pro_row("freeweek@helpinghands.org")
check("a new account has no free days before approval",
      row["free_until"] is None)
free_id = row["id"]

admin_login()
r = client.post("/admin/professional/%d/approve" % free_id,
                follow_redirects=True)
row = pro_row("freeweek@helpinghands.org")
expected_last = (TODAY + datetime.timedelta(days=6)).isoformat()
check("approving in Admin starts the free days",
      row["free_until"] == expected_last)
check("the approved account is still not marked paid",
      row["paid"] == 0)
check("admin list shows the account on free days",
      b"On free days" in r.data and expected_last.encode() in r.data)

# Approving the same account again must not restart the free days.
r = client.post("/admin/professional/%d/approve" % free_id,
                follow_redirects=True)
row = pro_row("freeweek@helpinghands.org")
check("approving again does not restart the free days",
      row["free_until"] == expected_last)
client.get("/admin/logout")

# --- the free days open the whole directory --------------------------------

r = client.post("/login", data={
    "work_email": "freeweek@helpinghands.org",
    "password": "free-week-password"}, follow_redirects=True)
check("free-days login reaches the directory",
      b"Find help near you" in r.data)
check("the note says 7 free days left, counting today",
      b"You are on your free days" in r.data
      and b"7 free days left, counting today" in r.data)
check("the note names the price after the free days",
      b"$15.00/month for one person" in r.data)
r = client.get("/search")
check("free-days account can open search", r.status_code == 200)
r = client.get("/browse")
check("free-days account can open browse", r.status_code == 200)
client.get("/logout")

# --- the count goes down as the days pass ----------------------------------

set_free_until("freeweek@helpinghands.org",
               (TODAY + datetime.timedelta(days=2)).isoformat())
r = client.post("/login", data={
    "work_email": "freeweek@helpinghands.org",
    "password": "free-week-password"}, follow_redirects=True)
check("three days out, the note says 3 free days left",
      b"3 free days left, counting today" in r.data)
client.get("/logout")

# The last free day itself still counts.
set_free_until("freeweek@helpinghands.org", TODAY.isoformat())
r = client.post("/login", data={
    "work_email": "freeweek@helpinghands.org",
    "password": "free-week-password"}, follow_redirects=True)
check("the last free day still opens the directory",
      b"Find help near you" in r.data
      and b"1 free day left, counting today" in r.data)
client.get("/logout")

# --- marking paid during the free days just makes a paid account -----------

admin_login()
r = client.post("/admin/professional/%d/paid" % free_id,
                follow_redirects=True)
check("admin can mark a free-days account paid",
      b"<strong>Paid</strong>" in r.data)
client.get("/admin/logout")
r = client.post("/login", data={
    "work_email": "freeweek@helpinghands.org",
    "password": "free-week-password"}, follow_redirects=True)
check("paid account still reaches the directory",
      b"Find help near you" in r.data)
check("a paid account no longer sees the free-days note",
      b"You are on your free days" not in r.data)
client.get("/logout")

# --- when the free days end unpaid, the account locks ----------------------

admin_login()
client.post("/admin/professional/%d/unpaid" % free_id,
            follow_redirects=True)
client.get("/admin/logout")
set_free_until("freeweek@helpinghands.org",
               (TODAY - datetime.timedelta(days=1)).isoformat())
r = client.post("/login", data={
    "work_email": "freeweek@helpinghands.org",
    "password": "free-week-password"}, follow_redirects=True)
check("free days over and unpaid: back on the subscription page",
      b"subscription is not active" in r.data)
check("the locked page says the free days ended",
      b"Your 7 free days have ended." in r.data)
check("the locked page still shows the ways to pay",
      b"Subscribe as an individual" in r.data)
check("the locked account sees no resource names",
      b"988 Suicide" not in r.data)
r = client.get("/search")
check("locked account search goes to the subscription page",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/")
check("locked account home is the subscription page",
      b"Your 7 free days have ended." in r.data
      and b"Find help near you" not in r.data)
client.get("/logout")

# --- accounts with no free days on the row are untouched -------------------
# This is every account that was already live when free days
# shipped: approved (here, straight in the database, the way
# the older tests and the live rows look), no free_until.

r = client.post("/signup", data={
    "name": "Old Way Worker", "organization": "Helping Hands Org",
    "work_email": "oldway@helpinghands.org", "role": "Case manager",
    "password": "old-way-password"}, follow_redirects=True)
check("second sign-up is accepted", b"Request sent" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1"
               " WHERE work_email = 'oldway@helpinghands.org'")
    db.commit()
row = pro_row("oldway@helpinghands.org")
check("an account approved outside Admin has no free days",
      row["free_until"] is None)
r = client.post("/login", data={
    "work_email": "oldway@helpinghands.org",
    "password": "old-way-password"}, follow_redirects=True)
check("no free days and not paid: subscription page, as before",
      b"subscription is not active" in r.data)
check("no free-days-ended note for an account that never had any",
      b"Your 7 free days have ended." not in r.data)
client.get("/logout")

with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET paid = 1"
               " WHERE work_email = 'oldway@helpinghands.org'")
    db.commit()
r = client.post("/login", data={
    "work_email": "oldway@helpinghands.org",
    "password": "old-way-password"}, follow_redirects=True)
check("paid with no free days still opens the directory",
      b"Find help near you" in r.data)
client.get("/logout")

# --- the follow-up email goes out at approval ------------------------------
# The once-only log-in email claims when an account is newly
# approved — the same action that starts its 7 free days — so a
# free-days account hears from the site right away instead of
# waiting to be marked paid. Marking paid afterwards claims
# nothing: one account, one email. (Dec 30, 2026: Melanie closed
# the gap this section used to pin down the other way.)

with appmod.app.app_context():
    db = appmod.get_db()
    before = {"id": 424242, "approved": 0, "paid": 0,
              "name": "No Email Yet", "work_email": "none@example.org"}
    after = dict(before, approved=1)
    claim = followup_email.claim_transition(db, before, after)
check("approval alone (free days, not paid) claims the email",
      claim is not None and claim["status"] == "suppressed_test")
with appmod.app.app_context():
    db = appmod.get_db()
    paid_after = dict(after, paid=1)
    claim = followup_email.claim_transition(db, after, paid_after)
check("marking that account paid later claims no second email",
      claim is None)

print("All %d free-period checks passed." % PASSED)
