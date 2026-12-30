"""Tests for the Invite a coworker page (Dec 30, 2026).
Run with:
python3 test_invite.py

Uses a throwaway database file. Never touches the live site.

The rule being tested: a signed-in professional who can use
the directory — marked paid, or still in the free days every
new approved account starts with — sees an Invite a coworker
link and a page with a ready-made invite to copy and send
with their own email or text. The site sends nothing, and
nobody else can see the page: signed-out visitors go to log
in, unapproved accounts are turned away, and approved
accounts with no access land on the subscription page, the
same as every other door in the directory.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

PASSED = 0

INVITE_LINE = b"One site. One search. Help tonight."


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


def sign_up(email, name, password):
    r = client.post("/signup", data={
        "name": name, "organization": "Helping Hands Org",
        "work_email": email, "role": "Case manager",
        "password": password}, follow_redirects=True)
    assert b"Request sent" in r.data, "sign-up for " + email


def log_in(email, password):
    return client.post("/login", data={
        "work_email": email, "password": password},
        follow_redirects=True)


def set_flags(email, **flags):
    assignments = ", ".join("%s = ?" % k for k in flags)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET %s"
                   " WHERE work_email = ?" % assignments,
                   tuple(flags.values()) + (email,))
        db.commit()


# --- signed-out visitors never see the invite -------------------------------

r = client.get("/")
check("signed-out home has no invite link",
      b'href="/invite"' not in r.data)
r = client.get("/invite")
check("signed-out invite page goes to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/invite", follow_redirects=True)
check("signed-out invite page shows no invite words",
      INVITE_LINE not in r.data
      and b"Your invite, ready to copy" not in r.data)

# --- an unapproved account is turned away -----------------------------------

sign_up("waiting@helpinghands.org", "Waiting Worker",
        "waiting-password")
r = log_in("waiting@helpinghands.org", "waiting-password")
r = client.get("/invite", follow_redirects=True)
check("unapproved account never sees the invite",
      INVITE_LINE not in r.data
      and b"Your invite, ready to copy" not in r.data)
client.get("/logout")

# --- approved, but no paid mark and no free days: subscription page ---------

sign_up("oldway@helpinghands.org", "Old Way Worker",
        "old-way-password")
set_flags("oldway@helpinghands.org", approved=1)
r = log_in("oldway@helpinghands.org", "old-way-password")
r = client.get("/invite")
check("approved with no access: invite goes to subscription",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/invite", follow_redirects=True)
check("approved with no access never sees the invite",
      INVITE_LINE not in r.data
      and b"Your invite, ready to copy" not in r.data)
r = client.get("/")
check("no-access home has no invite link",
      b'href="/invite"' not in r.data)
client.get("/logout")

# --- a paid account gets the page, the words, and the link ------------------

set_flags("oldway@helpinghands.org", paid=1)
r = log_in("oldway@helpinghands.org", "old-way-password")
r = client.get("/")
check("paid account home shows the invite link",
      b'href="/invite"' in r.data)
r = client.get("/invite")
check("paid account opens the invite page", r.status_code == 200)
check("the page is the invite page",
      b"Invite a coworker" in r.data
      and b"Your invite, ready to copy" in r.data)
check("the invite says what Verified Aid is",
      b"one place to find every kind of help" in r.data)
check("the invite carries the line", INVITE_LINE in r.data)
check("the invite says accounts are approved by hand",
      b"Melanie approves every account by hand" in r.data)
check("the invite offers the 7 free days",
      b"start with 7 days free" in r.data)
check("the invite links to the real sign-up page",
      b"http://localhost/signup" in r.data)
check("the page has the copy button",
      b'data-copy-target="invite-text"' in r.data
      and b"Copy invite" in r.data)
check("the page says the site sends nothing",
      b"Verified Aid sends nothing" in r.data)

# --- the same page in Spanish -----------------------------------------------

client.get("/language/es")
r = client.get("/invite")
check("Spanish invite page opens", r.status_code == 200)
check("Spanish invite carries the line, translated",
      "Un solo sitio. Una sola búsqueda. Ayuda esta noche."
      .encode() in r.data)
check("Spanish invite still links to the sign-up page",
      b"http://localhost/signup" in r.data)
client.get("/language/en")
client.get("/logout")

# --- an account on its free days gets the page too --------------------------

r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
assert b"Admin" in r.data, "admin login"
sign_up("freeweek@helpinghands.org", "Free Week Worker",
        "free-week-password")
free_id = pro_row("freeweek@helpinghands.org")["id"]
client.post("/admin/professional/%d/approve" % free_id,
            follow_redirects=True)
client.get("/admin/logout")
row = pro_row("freeweek@helpinghands.org")
check("the free-days account really is on free days",
      row["free_until"] is not None and row["paid"] == 0)
r = log_in("freeweek@helpinghands.org", "free-week-password")
r = client.get("/invite")
check("free-days account opens the invite page",
      r.status_code == 200 and INVITE_LINE in r.data)
r = client.get("/")
check("free-days home shows the invite link",
      b'href="/invite"' in r.data)
client.get("/logout")

print("All %d invite checks passed." % PASSED)
