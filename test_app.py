"""Tests for Verified Help. Run with:
python3 test_app.py

Uses a throwaway database file. Never touches the live site.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import db as dbmod  # noqa: E402
import seed as seedmod  # noqa: E402
import check_resources  # noqa: E402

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


def add_resource(**fields):
    with appmod.app.app_context():
        db = appmod.get_db()
        base = {
            "name": "Test Resource", "category": "food",
            "description": "Test description.", "phone": "336-555-0100",
            "website": "", "address": "", "city": "Eden",
            "county": "Rockingham", "state": "NC", "zip": "27288",
            "hours": "Mon-Fri 9-5", "verified_on": "2026-12-09",
            "last_checked": "2026-12-09", "status": "verified",
            "source": "test", "is_national": 0, "hide_address": 0,
        }
        base.update(fields)
        cur = db.execute(
            "INSERT INTO resources (name, category, description, phone,"
            " website, address, city, county, state, zip, hours,"
            " verified_on, last_checked, status, source, is_national,"
            " hide_address) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,"
            " ?, ?, ?, ?, ?)",
            [base[k] for k in [
                "name", "category", "description", "phone", "website",
                "address", "city", "county", "state", "zip", "hours",
                "verified_on", "last_checked", "status", "source",
                "is_national", "hide_address"]])
        db.commit()
        return cur.lastrowid


# --- logged-out visitors see only the landing page -------------------------
# No resources, no counts, no search results — the directory is for
# approved professionals only.

r = client.get("/")
check("home loads", r.status_code == 200)
check("home is the landing page", b"Request access" in r.data)
check("home says who the directory is for",
      b"social work professionals" in r.data)
check("landing page shows no resource names",
      b"988 Suicide" not in r.data
      and b"National Domestic Violence Hotline" not in r.data
      and b"SAMHSA" not in r.data)
check("landing page has crisis banner", b"In danger right now? Call" in r.data)
check("landing page has 911 in banner", b"911" in r.data)
check("landing page says Built by Melanie Kennon",
      b"Built by Melanie Kennon" in r.data)

r = client.get("/search")
check("search redirects logged-out visitors to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/browse")
check("browse redirects logged-out visitors to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/resource/1")
check("resource page redirects logged-out visitors to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/resource/1/report")
check("report page redirects logged-out visitors to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])

r = client.get("/sitemap.xml")
check("sitemap loads", r.status_code == 200)
check("sitemap never lists a resource page",
      b"/resource/" not in r.data)
check("sitemap never lists a browse page",
      b"/browse" not in r.data)

# --- professional sign-up: unapproved accounts see nothing -----------------

r = client.post("/signup", data={
    "name": "Test Social Worker", "organization": "Test County DSS",
    "work_email": "worker@testcounty.gov", "role": "Social worker",
    "password": "pro-test-password"}, follow_redirects=True)
check("sign-up says the request was sent", b"Request sent" in r.data)

r = client.post("/login", data={
    "work_email": "worker@testcounty.gov",
    "password": "pro-test-password"}, follow_redirects=True)
check("unapproved account cannot log in yet",
      b"still waiting for approval" in r.data)
r = client.get("/")
check("unapproved account still sees only the landing page",
      b"Request access" in r.data and b"988 Suicide" not in r.data)

r = client.post("/signup", data={
    "name": "Test Social Worker", "organization": "Test County DSS",
    "work_email": "worker@testcounty.gov", "role": "Social worker",
    "password": "pro-test-password"}, follow_redirects=True)
check("duplicate sign-up email is refused",
      b"already has a request" in r.data)

r = client.post("/login", data={
    "work_email": "worker@testcounty.gov",
    "password": "wrong-password"}, follow_redirects=True)
check("wrong professional password is rejected",
      b"Wrong email or password." in r.data)

# The owner approves the account; now it can log in and see the directory.
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1"
               " WHERE work_email = 'worker@testcounty.gov'")
    db.commit()


def login_as_pro():
    r = client.post("/login", data={
        "work_email": "worker@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login"
    return r


login_as_pro()
r = client.get("/")
check("approved professional sees the directory home",
      b"Find help near you" in r.data)
check("home shows 988 lifeline", b"988 Suicide" in r.data)
check("home shows SAMHSA", b"SAMHSA" in r.data)
check("home shows DV hotline", b"National Domestic Violence Hotline"
      in r.data)
check("home shows 211", b"211" in r.data)
check("home shows Crisis Text Line", b"Crisis Text Line" in r.data)

with appmod.app.app_context():
    db = appmod.get_db()
    count = db.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
    check("seed has 40 resources", count == 40)
    national = db.execute(
        "SELECT COUNT(*) FROM resources WHERE is_national = 1"
        ).fetchone()[0]
    check("seed has 6 national lifelines", national == 6)

# Seed loader is safe to re-run: nothing new is added.
with appmod.app.app_context():
    db = appmod.get_db()
    added, skipped = seedmod.load_seed(db)
    check("re-running seed adds nothing", added == 0 and skipped == 40)

# --- test resources: a normal one, a DV one with an address, and a
# hidden-address one -----------------------------------------------

normal_id = add_resource(
    name="Eden Food Pantry", address="100 Main St")
dv_id = add_resource(
    name="Safe Haven Shelter", category="domestic_violence",
    address="123 Secret St", city="Eden", phone="336-555-0199")
hidden_id = add_resource(
    name="Quiet Pantry", address="456 Hidden Ln", hide_address=1,
    phone="336-555-0188")

# --- search and filters ----------------------------------------------------

r = client.get("/search?category=mental_health")
check("category filter loads", r.status_code == 200)
check("mental health shows 988", b"988 Suicide" in r.data)
check("mental health shows Crisis Text Line", b"Crisis Text Line" in r.data)
check("mental health hides SAMHSA", b"SAMHSA" not in r.data)

r = client.get("/search?q=Domestic")
check("keyword search finds DV hotline",
      b"National Domestic Violence Hotline" in r.data)

r = client.get("/search?state=NC")
check("state search finds Eden pantry", b"Eden Food Pantry" in r.data)
check("state search keeps national lifelines", b"988 Suicide" in r.data)

r = client.get("/search?category=food&state=NC")
check("food in NC shows Eden pantry", b"Eden Food Pantry" in r.data)
check("food in NC hides DV shelter", b"Safe Haven Shelter" not in r.data)

# --- browse by state -> county -> city --------------------------------------

r = client.get("/browse")
check("browse page loads", r.status_code == 200)
check("browse lists North Carolina", b"North Carolina" in r.data)

r = client.get("/browse/NC")
check("state page loads", r.status_code == 200)
check("state page lists Rockingham county", b"Rockingham" in r.data)
check("state page shows Eden pantry", b"Eden Food Pantry" in r.data)

r = client.get("/browse/NC/Rockingham")
check("county page loads", r.status_code == 200)
check("county page lists Eden", b"Eden" in r.data)

r = client.get("/browse/NC/Rockingham/Eden")
check("city page loads", r.status_code == 200)
check("city page shows Eden pantry", b"Eden Food Pantry" in r.data)

r = client.get("/browse/XX")
check("bad state code is 404", r.status_code == 404)

# --- resource detail pages --------------------------------------------------

r = client.get("/resource/%d" % normal_id)
check("resource page loads", r.status_code == 200)
check("resource page shows Verified badge", b"Verified" in r.data)
check("resource page shows verified-on date", b"2026-12-09" in r.data)
check("resource page shows phone as tel link",
      b'tel:3365550100' in r.data)
check("resource page shows the street address", b"100 Main St" in r.data)

r = client.get("/resource/1")
check("988 page loads", r.status_code == 200)
check("988 page has tel:988 link", b"tel:988" in r.data)
check("988 page links to 988lifeline.org", b"988lifeline.org" in r.data)

# --- the safety rule: DV addresses are NEVER shown --------------------------

r = client.get("/resource/%d" % dv_id)
check("DV resource page loads", r.status_code == 200)
check("DV page never shows the street address",
      b"123 Secret St" not in r.data)
check("DV page explains why", b"No street address is shown" in r.data)

r = client.get("/search?category=domestic_violence")
check("DV list never shows the street address",
      b"123 Secret St" not in r.data)

r = client.get("/browse/NC/Rockingham/Eden")
check("city list never shows the DV street address",
      b"123 Secret St" not in r.data)

r = client.get("/resource/%d" % hidden_id)
check("hidden-address page never shows the street address",
      b"456 Hidden Ln" not in r.data)

r = client.get("/sitemap.xml")
check("sitemap loads", r.status_code == 200)
check("sitemap never lists a resource page",
      b"/resource/" not in r.data)
check("sitemap never contains a street address",
      b"123 Secret St" not in r.data and b"456 Hidden Ln" not in r.data)

r = client.get("/robots.txt")
check("robots.txt loads", r.status_code == 200)
check("robots.txt points at the sitemap", b"Sitemap:" in r.data)

r = client.get("/resource/99999")
check("missing resource is 404", r.status_code == 404)

# --- report a problem ---------------------------------------------------------

r = client.get("/resource/%d/report" % normal_id)
check("report form loads", r.status_code == 200)
check("report form asks what is wrong", b"What is wrong?" in r.data)

r = client.post("/resource/%d/report" % normal_id, data={
    "reason": "closed", "note": "Doors were locked on Tuesday."},
    follow_redirects=True)
check("report saves and shows thank-you", b"Thank you" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    report = db.execute("SELECT * FROM reports").fetchone()
    check("report is in the database", report is not None)
    check("report reason saved", report["reason"] == "closed")
    check("report note saved",
          report["note"] == "Doors were locked on Tuesday.")
    check("report is unhandled", report["handled"] == 0)

r = client.post("/resource/%d/report" % normal_id, data={
    "reason": "", "note": ""}, follow_redirects=True)
check("report without a reason is refused",
      b"Please pick what is wrong." in r.data)

# --- admin lockdown -----------------------------------------------------------

r = client.get("/admin")
check("admin without login redirects to login",
      r.status_code == 302 and "/admin/login" in r.headers["Location"])

r = client.post("/admin/login", data={"password": "wrong-password"},
                follow_redirects=True)
check("wrong admin password is rejected", b"Wrong password." in r.data)
r = client.get("/admin")
check("still locked out after wrong password", r.status_code == 302)

r = client.post("/admin/login", data={"password": "admin123"},
                follow_redirects=True)
check("demo login is rejected when ALLOW_DEMO_LOGINS is off",
      b"Wrong password." in r.data)

r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
check("owner password logs in", b"Admin" in r.data)
check("admin page shows the report",
      b"Doors were locked on Tuesday." in r.data)
check("admin page shows local SQLite",
      b"Local SQLite file" in r.data)

r = client.post("/admin/report/1/handled", follow_redirects=True)
check("report can be marked handled", b"Handled" in r.data)

# Demo login works only when explicitly turned on for local testing.
client.get("/admin/logout")
os.environ["ALLOW_DEMO_LOGINS"] = "1"
r = client.post("/admin/login", data={"password": "admin123"},
                follow_redirects=True)
check("demo login works with ALLOW_DEMO_LOGINS=1", b"Admin" in r.data)
client.get("/admin/logout")
os.environ.pop("ALLOW_DEMO_LOGINS", None)

# Run the daily check from the admin page (website check stubbed).
check_resources._default_fetch = lambda url: True
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/run-check", follow_redirects=True)
check("run daily check from admin works",
      b"Daily check done" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT * FROM resource_checks").fetchone()
    check("check run is recorded", row is not None)
    check("check counted the resources", row["total"] == 43)
    check("check flagged nothing", row["flagged"] == 0)

# The checker flags a site that does not answer.
result = check_resources.run_check(
    db_path=TEST_DB, fetch=lambda url: False)
check("checker flags dead websites", result["flagged"] == 36)
with appmod.app.app_context():
    db = appmod.get_db()
    flagged = db.execute(
        "SELECT COUNT(*) FROM resources WHERE status = 'flagged'"
        ).fetchone()[0]
    check("flagged resources are marked in the database",
          flagged == 36)

# The admin section logged the professional out (session.clear on
# admin logout), so log back in before the intake page checks.
login_as_pro()

# --- intake fields and the DV intake-contact rule -----------------------

# Every DV entry in the seed must give a real way to reach it for
# intake (hotline, text line, website) — and never show an address.
with appmod.app.app_context():
    db = appmod.get_db()
    dv_rows = db.execute(
        "SELECT * FROM resources WHERE category = 'domestic_violence'"
        ).fetchall()
    check("seed has DV entries", len(dv_rows) >= 4)
    check("every DV entry has an intake contact path",
          all(appmod.has_intake_contact(r) for r in dv_rows))
    check("no DV entry can ever show an address",
          all(not appmod.can_show_address(r) for r in dv_rows))
    row = db.execute(
        "SELECT * FROM resources WHERE name = '988 Suicide & Crisis Lifeline'"
        ).fetchone()
    check("988 intake fields stored from the seed",
          row["eligibility"] and "crisis" in row["eligibility"]
          and row["cost"] == "Free")

# A resource with intake details shows them; a blank one says
# "Call to ask" instead of guessing.
with appmod.app.app_context():
    db = appmod.get_db()
    cur = db.execute(
        "INSERT INTO resources (name, category, description, phone,"
        " website, address, city, county, state, zip, hours,"
        " verified_on, last_checked, status, source, is_national,"
        " hide_address, eligibility, what_to_bring, intake_how,"
        " intake_hours, cost, waitlist, languages, accessibility)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,"
        " ?, ?, ?, ?, ?, ?, ?, ?)",
        ["Intake Pantry", "food", "Test pantry.", "336-555-0111",
         "", "200 Oak St", "Eden", "Rockingham", "NC", "27288",
         "Mon-Fri 9-5", "2026-12-09", "2026-12-09", "verified",
         "test", 0, 0, "Rockingham County residents", "Photo ID",
         "Call first, then walk in", "Mon-Fri 9-5", "Free", "",
         "English and Spanish", "Wheelchair ramp at the front door"])
    db.commit()
    intake_id = cur.lastrowid

r = client.get("/resource/%d" % intake_id)
check("intake page loads", r.status_code == 200)
check("intake page shows eligibility",
      b"Rockingham County residents" in r.data)
check("intake page shows what to bring", b"Photo ID" in r.data)
check("intake page shows how intake works",
      b"Call first, then walk in" in r.data)
check("intake page shows cost", b"Free" in r.data)
check("intake page shows languages", b"English and Spanish" in r.data)
check("intake page shows accessibility",
      b"Wheelchair ramp" in r.data)
check("blank intake field says call to ask, never a guess",
      b"Call to ask" in r.data)

r = client.get("/resource/%d" % intake_id)
check("intake page shows the how-to-get-help section",
      b"How to get help" in r.data)
check("intake page shows intake cost", b"Cost: Free" in r.data)

# --- how it works page ---------------------------------------------------------

r = client.get("/how-it-works")
check("how it works loads", r.status_code == 200)
check("how it works states the DV rule",
      b"never show a street address" in r.data)

os.environ.pop("ADMIN_PASSWORD", None)
os.remove(TEST_DB)
check("test database cleaned up", not os.path.exists(TEST_DB))

print("\n%d checks passed." % PASSED)
