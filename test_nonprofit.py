"""Tests for nonprofit free membership requests (Jan 1, 2027).
Run with:
python3 test_nonprofit.py

Uses a throwaway database file. Never touches the live site.

The rule being tested: a nonprofit that helps its community
can ask for a free membership right on the sign-up form —
Melanie's give-back. The ask rides on the account itself:
the nonprofit's name, a link to its site or Facebook page,
and their own words about what they do, which Melanie reads
in admin next to the sign up. Asking turns nothing on. The
account still waits for her hand approval, and it only gets
in when she marks it paid, the same as every account — a
granted nonprofit is simply one she marked paid by hand.
The words box is her screening tool, so it cannot be empty
when the box is checked.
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


def sign_up(email, name="Pat Worker", password="long-enough-1",
            **extra):
    data = {"name": name, "organization": "Helping Hands Org",
            "work_email": email, "role": "Case manager",
            "password": password}
    data.update(extra)
    return client.post("/signup", data=data, follow_redirects=True)


def log_in(email, password):
    return client.post("/login", data={
        "work_email": email, "password": password},
        follow_redirects=True)


def admin_log_in():
    r = client.post("/admin/login",
                    data={"password": "owner-test-password"},
                    follow_redirects=True)
    assert b"Admin" in r.data, "admin login"


WORDS = ("We run a food pantry and a clothes closet in our "
         "county, open to anyone who walks in.")


# --- the door is on the sign-up and pricing pages ---------------------------

r = client.get("/signup")
check("signup page shows the nonprofit door",
      b"Are you a nonprofit that helps your community?" in r.data
      and b"Request a free membership" in r.data)
check("signup form has the nonprofit fields",
      b'name="nonprofit_request"' in r.data
      and b'name="nonprofit_name"' in r.data
      and b'name="nonprofit_link"' in r.data
      and b'name="nonprofit_about"' in r.data)
check("the words box carries Melanie's exact label",
      b"Tell me about your nonprofit and what you do" in r.data)

r = client.get("/subscribe")
check("pricing page shows the nonprofit door",
      b"Are you a nonprofit that helps your community?" in r.data)
check("pricing page carries the give-back line",
      b"Nonprofits that serve their community can request a "
      b"free membership" in r.data and b"give-back" in r.data)

# --- a plain sign up asks for nothing ---------------------------------------

r = sign_up("plain@helpinghands.org")
check("plain sign up lands on the thanks page",
      b"Request sent" in r.data)
row = pro_row("plain@helpinghands.org")
check("plain sign up has no nonprofit request",
      row is not None and not row["nonprofit_requested"]
      and row["nonprofit_about"] is None)

# --- the words box cannot be empty when the box is checked ------------------

r = sign_up("silent@pantry.org", nonprofit_request="1",
            nonprofit_name="Silent Pantry",
            nonprofit_link="https://example.org/silent")
check("request with no words is turned back",
      b"that box can" in r.data
      and pro_row("silent@pantry.org") is None)

# --- a real request rides on the account ------------------------------------

r = sign_up("director@pantry.org", name="Dana Director",
            organization="Community Pantry",
            nonprofit_request="1",
            nonprofit_name="Community Pantry",
            nonprofit_link="https://facebook.com/communitypantry",
            nonprofit_about=WORDS)
check("nonprofit sign up lands on the thanks page",
      b"Request sent" in r.data)
check("thanks page names the nonprofit ask",
      b"You also asked for a free nonprofit membership" in r.data)
row = pro_row("director@pantry.org")
check("request is stored on the account",
      row is not None and row["nonprofit_requested"] == 1
      and row["nonprofit_name"] == "Community Pantry"
      and row["nonprofit_link"]
      == "https://facebook.com/communitypantry"
      and row["nonprofit_about"] == WORDS)
check("the request alone approves and pays nothing",
      row["approved"] == 0 and row["paid"] == 0)

# --- name falls back to the organization ------------------------------------

r = sign_up("crew@soupkitchen.org", organization="Downtown Soup Kitchen",
            nonprofit_request="1", nonprofit_about=WORDS)
row = pro_row("crew@soupkitchen.org")
check("nonprofit name falls back to the organization",
      row is not None
      and row["nonprofit_name"] == "Downtown Soup Kitchen")

# --- a requested-but-unapproved nonprofit has no access ---------------------

r = log_in("director@pantry.org", "long-enough-1")
check("unapproved nonprofit is told it is waiting",
      b"still waiting for approval" in r.data)
r = client.get("/suggest", follow_redirects=True)
check("unapproved nonprofit never reaches the directory doors",
      b"Send the suggestion" not in r.data)
client.get("/logout")

# --- Melanie sees the whole request in admin --------------------------------

admin_log_in()
r = client.get("/admin")
check("admin waiting list flags the nonprofit request",
      b"Nonprofit \xe2\x80\x94 free membership requested" in r.data)
check("admin shows the nonprofit name, link, and words",
      b"Community Pantry" in r.data
      and b"https://facebook.com/communitypantry" in r.data
      and WORDS.encode() in r.data)
client.get("/admin/logout")

# --- granting works the same as any account: approve, then mark paid --------

row = pro_row("director@pantry.org")
admin_log_in()
client.post("/admin/professional/%d/approve" % row["id"])
row = pro_row("director@pantry.org")
check("approval alone still gives no paid access",
      row["approved"] == 1 and row["paid"] == 0)
client.post("/admin/professional/%d/paid" % row["id"])
r = client.get("/admin")
check("approved list marks the granted nonprofit free",
      b"Nonprofit free" in r.data)
client.get("/admin/logout")

r = log_in("director@pantry.org", "long-enough-1")
r = client.get("/suggest")
check("granted nonprofit can use the directory",
      r.status_code == 200 and b"Send the suggestion" in r.data)
client.get("/logout")

# --- an existing account asking again just hears it already exists ----------

r = sign_up("director@pantry.org", nonprofit_request="1",
            nonprofit_about=WORDS)
check("second sign up with the same email is turned back",
      b"That email already has an account" in r.data)
rows = pro_row("director@pantry.org")
check("the account is untouched by the second ask",
      rows["approved"] == 1 and rows["paid"] == 1)

# --- the new strings are on the Spanish site too ----------------------------

client.get("/language/es")
r = client.get("/signup")
check("Spanish signup shows the nonprofit door",
      "¿Es usted una organización sin fines de lucro que "
      "ayuda a su comunidad?".encode() in r.data
      or b"sin fines de lucro" in r.data)
check("Spanish signup carries the words-box label",
      b"Cu\xc3\xa9nteme sobre su organizaci\xc3\xb3n" in r.data)
r = client.get("/subscribe")
check("Spanish pricing page carries the give-back line",
      b"pueden pedir una membres\xc3\xada gratis" in r.data)
client.get("/language/en")

print("PASSED", PASSED)
