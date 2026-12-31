"""Tests for the Tell us what we missed page (Dec 30, 2026).
Run with:
python3 test_suggest.py

Uses a throwaway database file. Never touches the live site.

The rule being tested: a signed-in professional who can use
the directory — marked paid, or still in the free days every
new approved account starts with — sees a Tell us what we
missed link and a short form for naming a place the directory
does not have. The suggestion is stored with who sent it and
lands in Melanie's admin queue, where she can mark it handled.
A suggestion is not a listing: nothing from the form ever
shows in the directory. Nobody else can use the form:
signed-out visitors go to log in, unapproved accounts are
turned away, and approved accounts with no access land on the
subscription page, the same as every other door.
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


def suggestion_rows():
    with appmod.app.app_context():
        db = appmod.get_db()
        return db.execute(
            "SELECT * FROM place_suggestions ORDER BY id").fetchall()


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


def admin_log_in():
    r = client.post("/admin/login",
                    data={"password": "owner-test-password"},
                    follow_redirects=True)
    assert b"Admin" in r.data, "admin login"


# --- signed-out visitors never see the form ---------------------------------

r = client.get("/")
check("signed-out home has no suggest link",
      b'href="/suggest"' not in r.data)
r = client.get("/suggest")
check("signed-out suggest page goes to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/suggest", follow_redirects=True)
check("signed-out suggest page shows no form",
      b"Tell us what we missed" not in r.data
      and b"Send the suggestion" not in r.data)
r = client.post("/suggest", data={
    "place_name": "Sneaky Diner", "help_kind": "Hot meals"},
    follow_redirects=True)
check("signed-out post saves nothing", suggestion_rows() == [])

# --- an unapproved account is turned away -----------------------------------

sign_up("waiting@helpinghands.org", "Waiting Worker",
        "waiting-password")
r = log_in("waiting@helpinghands.org", "waiting-password")
r = client.get("/suggest", follow_redirects=True)
check("unapproved account never sees the form",
      b"Send the suggestion" not in r.data)
client.get("/logout")

# --- approved, but no paid mark and no free days: subscription page ---------

sign_up("oldway@helpinghands.org", "Old Way Worker",
        "old-way-password")
set_flags("oldway@helpinghands.org", approved=1)
r = log_in("oldway@helpinghands.org", "old-way-password")
r = client.get("/suggest")
check("approved with no access: suggest goes to subscription",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/")
check("no-access home has no suggest link",
      b'href="/suggest"' not in r.data)
client.get("/logout")

# --- a paid account gets the form, and the form saves ------------------------

set_flags("oldway@helpinghands.org", paid=1)
r = log_in("oldway@helpinghands.org", "old-way-password")
r = client.get("/")
check("paid account home shows the suggest link",
      b'href="/suggest"' in r.data)
r = client.get("/suggest")
check("paid account opens the suggest page", r.status_code == 200)
check("the page is the suggest page",
      b"Tell us what we missed" in r.data
      and b"Send the suggestion" in r.data)
check("the page says a suggestion is checked before it is added",
      b"checked by hand before anything is added" in r.data)
check("the form asks for the place and the kind of help",
      b'name="place_name"' in r.data and b'name="help_kind"' in r.data)
check("the form has room for town, county, state, phone, website, notes",
      all(b'name="%s"' % f in r.data for f in
          (b"city", b"county", b"state", b"phone", b"website",
           b"notes")))

r = client.post("/suggest", data={"place_name": "  ",
                                  "help_kind": ""},
                follow_redirects=True)
check("a blank suggestion is not saved", suggestion_rows() == [])
check("a blank suggestion lands back on the form",
      b"Please name the place and the kind of help it offers."
      in r.data)

r = client.post("/suggest", data={
    "place_name": "Grace Kitchen", "help_kind": "Hot meals",
    "city": "Eden", "county": "Rockingham", "state": "NC",
    "phone": "336-555-0100", "website": "https://gracekitchen.example",
    "notes": "Serves lunch on weekdays."}, follow_redirects=True)
check("a sent suggestion gets the thank-you",
      b"Thanks \xe2\x80\x94 we will check it out." in r.data)
rows = suggestion_rows()
check("the suggestion was saved", len(rows) == 1)
row = rows[0]
check("the saved suggestion keeps every field",
      row["place_name"] == "Grace Kitchen"
      and row["help_kind"] == "Hot meals"
      and row["city"] == "Eden" and row["county"] == "Rockingham"
      and row["state"] == "NC" and row["phone"] == "336-555-0100"
      and row["website"] == "https://gracekitchen.example"
      and row["notes"] == "Serves lunch on weekdays.")
check("the saved suggestion names who sent it",
      row["suggested_by_name"] == "Old Way Worker"
      and row["suggested_by_email"] == "oldway@helpinghands.org")
check("a new suggestion waits unhandled", row["handled"] == 0)

r = client.post("/suggest", data={
    "place_name": "Ride Angels", "help_kind": "Rides to appointments"},
    follow_redirects=True)
rows = suggestion_rows()
check("name and kind alone are enough to send", len(rows) == 2)
check("the optional fields stay blank, not faked",
      rows[1]["city"] in (None, "") and rows[1]["phone"] in (None, ""))

# --- the suggestion never becomes a listing ----------------------------------

with appmod.app.app_context():
    db = appmod.get_db()
    n = db.execute("SELECT COUNT(*) FROM resources"
                   " WHERE name IN ('Grace Kitchen', 'Ride Angels')"
                   ).fetchone()[0]
check("a suggestion never shows in the directory", n == 0)

# --- the same page in Spanish ------------------------------------------------

client.get("/language/es")
r = client.get("/suggest")
check("Spanish suggest page opens", r.status_code == 200)
check("Spanish suggest page is translated",
      "Díganos qué nos faltó".encode() in r.data
      and "Enviar la sugerencia".encode() in r.data)
r = client.get("/")
check("Spanish home shows the suggest link, translated",
      b'href="/suggest"' in r.data
      and "Díganos qué nos faltó".encode() in r.data)
client.get("/language/en")
client.get("/logout")

# --- Melanie's queue: she sees it, and marking handled works -----------------

r = client.get("/admin/suggestions")
check("the queue is admin-only",
      r.status_code == 302 and "/admin" in r.headers["Location"])
admin_log_in()
r = client.get("/admin")
check("the admin home counts the waiting suggestions",
      b"Places people suggested" in r.data
      and b"&mdash; 2 waiting for you" in r.data)
r = client.get("/admin/suggestions")
check("the queue opens for Melanie", r.status_code == 200)
check("the queue shows the place and its kind of help",
      b"Grace Kitchen" in r.data and b"Hot meals" in r.data)
check("the queue shows who suggested it and when",
      b"Old Way Worker" in r.data
      and b"oldway@helpinghands.org" in r.data)
check("the queue shows the notes too",
      b"Serves lunch on weekdays." in r.data)
first_id = rows[0]["id"]
r = client.post("/admin/suggestions/%d/handled" % first_id,
                follow_redirects=True)
check("marking handled answers", r.status_code == 200)
rows = suggestion_rows()
check("the row is marked handled in the database",
      rows[0]["handled"] == 1 and rows[1]["handled"] == 0)
r = client.get("/admin/suggestions")
check("the handled one moved below, the waiting one stayed up top",
      r.data.index(b"Ride Angels") < r.data.index(b"Grace Kitchen"))
client.get("/admin/logout")

# --- an account on its free days gets the form too ---------------------------

admin_log_in()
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
r = client.get("/suggest")
check("free-days account opens the suggest page",
      r.status_code == 200 and b"Send the suggestion" in r.data)
r = client.get("/")
check("free-days home shows the suggest link",
      b'href="/suggest"' in r.data)
client.get("/logout")

print("All %d suggest checks passed." % PASSED)
