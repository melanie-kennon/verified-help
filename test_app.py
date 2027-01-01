"""Tests for Verified Aid. Run with:
python3 test_app.py

Uses a throwaway database file. Never touches the live site.
"""

import json
import os
import sqlite3
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import db as dbmod  # noqa: E402
import seed as seedmod  # noqa: E402
import check_resources  # noqa: E402
import help_types as htmod  # noqa: E402

# The seed file is the source of truth for how many resources the
# directory holds; counts below are computed from it so the suite
# stays green as the seed grows instead of hard-coding a number.
SEED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "seed_resources.json")
with open(SEED_PATH) as _seed_file:
    SEED_COUNT = len(json.load(_seed_file))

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
check("home is the landing page", b"Sign up" in r.data)
check("home says who the directory is for",
      b"social work professionals" in r.data)
check("landing page shows no resource names",
      b"988 Suicide" not in r.data
      and b"National Domestic Violence Hotline" not in r.data
      and b"SAMHSA National Helpline" not in r.data)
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
      b"Sign up" in r.data and b"988 Suicide" not in r.data)

r = client.post("/signup", data={
    "name": "Test Social Worker", "organization": "Test County DSS",
    "work_email": "worker@testcounty.gov", "role": "Social worker",
    "password": "pro-test-password"}, follow_redirects=True)
check("duplicate sign-up email is refused",
      b"already has an account" in r.data)

r = client.post("/login", data={
    "work_email": "worker@testcounty.gov",
    "password": "wrong-password"}, follow_redirects=True)
check("wrong professional password is rejected",
      b"Wrong email or password." in r.data)

# The owner approves the account and marks it paid (its
# organization subscribes); now it can log in and see the
# directory. Approval alone is not enough — see the paid-access
# tests at the end of this file.
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1, paid = 1"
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
    check("seed loaded every resource", count == SEED_COUNT)
    national = db.execute(
        "SELECT COUNT(*) FROM resources WHERE is_national = 1"
        ).fetchone()[0]
    # 6 national lifelines + 2 national Medicare home-health
    # patient resources (Care Compare and 1-800-MEDICARE).
    check("seed has national entries", national >= 8)
    nc_counties = db.execute(
        "SELECT COUNT(DISTINCT county) FROM resources"
        " WHERE state = 'NC' AND is_national = 0 AND county != ''"
        ).fetchone()[0]
    check("every NC county has a local resource", nc_counties == 100)
    no_audience = db.execute(
        "SELECT COUNT(*) FROM resources"
        " WHERE audience IS NULL OR audience = ''").fetchone()[0]
    check("every seed entry is tagged with who it serves",
          no_audience == 0)
    second_harvest = db.execute(
        "SELECT COUNT(DISTINCT county) FROM resources"
        " WHERE name = 'Second Harvest Food Bank of Northwest NC'"
        ).fetchone()[0]
    check("a regional food bank keeps one row per county it serves",
          second_harvest >= 3)
    vaya = db.execute(
        "SELECT COUNT(DISTINCT county) FROM resources"
        " WHERE name = 'Vaya Health - Behavioral Health Crisis Line'"
        ).fetchone()[0]
    check("a regional crisis line keeps one row per county it serves",
          vaya >= 3)

# Seed loader is safe to re-run: nothing new is added.
with appmod.app.app_context():
    db = appmod.get_db()
    added, skipped = seedmod.load_seed(db)
    check("re-running seed adds nothing",
          added == 0 and skipped == SEED_COUNT)

# Filtering by who a resource serves, alone and with a category.
r = client.get("/search?audience=children&county=Bladen&category=childcare")
check("audience filter loads", r.status_code == 200)
check("audience filter shows a children entry",
      b"Southeastern Community Action Partnership - Head Start" in r.data)
r = client.get("/search?audience=seniors&category=food&state=GA&county=Richmond")
check("audience plus category filter loads", r.status_code == 200)
check("audience plus category filter shows a senior food entry",
      b"Golden Harvest Food Bank" in r.data)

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
check("mental health hides SAMHSA", b"SAMHSA National Helpline" not in r.data)

r = client.get("/search?q=Domestic&state=US")
check("keyword search finds DV hotline",
      b"National Domestic Violence Hotline" in r.data)

r = client.get("/search?state=NC&county=Rockingham&city=Eden&category=food")
check("state search finds Eden pantry", b"Eden Food Pantry" in r.data)
r = client.get("/search?category=mental_health")
check("state search keeps national lifelines", b"988 Suicide" in r.data)

r = client.get("/search?category=food&state=NC&county=Rockingham")
check("food in NC shows Eden pantry", b"Eden Food Pantry" in r.data)
check("food in NC hides DV shelter", b"Safe Haven Shelter" not in r.data)

# --- home health: new category + home health patients audience --------------

check("home_health is a real category", "home_health" in appmod.CATEGORIES)
check("home health category has a display name",
      appmod.CATEGORIES["home_health"] == "Help at home")
check("home_health_patients is a real audience",
      "home_health_patients" in appmod.AUDIENCES)

r = client.get("/search?category=home_health&county=Rockingham")
check("home health category filter loads", r.status_code == 200)
check("home health shows a real agency",
      b"Adoration Home Health" in r.data)
check("home health hides food listings",
      b"Eden Food Pantry" not in r.data)

r = client.get("/search?category=home_health&state=NC&county=Rockingham")
check("home health in Rockingham County loads", r.status_code == 200)
check("home health in Rockingham shows the Reidsville agency",
      b"Adoration Home Health" in r.data and b"Reidsville" in r.data)

with appmod.app.app_context():
    db = appmod.get_db()
    hh_counties = db.execute(
        "SELECT COUNT(DISTINCT county) FROM resources"
        " WHERE category = 'home_health' AND state = 'NC'"
        ).fetchone()[0]
    check("home health covers all 100 NC counties", hh_counties == 100)
    pat_count = db.execute(
        "SELECT COUNT(*) FROM resources"
        " WHERE audience LIKE '%home_health_patients%'").fetchone()[0]
    check("home health patient resources are seeded", pat_count >= 12)

r = client.get("/search?q=DHSR&audience=home_health_patients")
check("home health patients audience filter loads",
      r.status_code == 200)
check("audience filter shows the NC complaint line",
      b"NC DHSR Complaint Intake" in r.data)
r = client.get("/search?q=Medicare+Care+Compare&audience=home_health_patients")
check("audience filter shows Medicare Care Compare",
      b"Medicare Care Compare" in r.data)
check("audience filter hides the agencies themselves",
      b"Adoration Home Health" not in r.data)

r = client.get("/search?q=Regulation&audience=home_health_patients&state=GA")
check("patient resources filter by state",
      b"Georgia Healthcare Facility Regulation" in r.data
      and b"NC DHSR Complaint Intake" not in r.data)

# --- ZIP-first search: word matching + ranked ZIP tiers ---------------------
# Melanie's own test (Dec 9, 2026) typed a whole sentence, a state,
# a High Point ZIP and an audience, and got "No listings matched"
# even though Guilford County has food and shelter listings. These
# checks pin the fixed behavior. Two test listings stand in for the
# High Point layer: one whose own ZIP is 27262, and a regional one
# that serves 27262/27263 from a different office ZIP.

with appmod.app.app_context():
    db = appmod.get_db()
    for name, zipc, szips, aud in (
            ("High Point Test Pantry", "27262", "", "women_children"),
            ("Regional Test Agency", "27401", "27262 27263", "everyone")):
        db.execute(
            "INSERT INTO resources (name, category, description, phone,"
            " website, address, city, county, state, zip, hours,"
            " verified_on, last_checked, status, source, is_national,"
            " hide_address, audience, service_zips) VALUES (?, 'food',"
            " 'Test listing for ZIP search.', '336-555-0111', '', '',"
            " 'High Point', 'Guilford', 'NC', ?, '', '2026-12-09',"
            " '2026-12-09', 'verified', 'test', 0, 0, ?, ?)",
            (name, zipc, aud, szips))
    db.commit()

check("query tokenizer drops filler words",
      appmod.query_tokens("food and shelter for women")
      == ["food", "shelter", "women"])
check("query tokenizer keeps a plain word",
      appmod.query_tokens("food") == ["food"])

r = client.get("/search", query_string={
    "q": "food and shelter for women", "state": "NC", "zip": "27262",
    "audience": "women_children"})
check("Melanie's sentence search loads", r.status_code == 200)
check("Melanie's sentence search is not empty",
      b"No listings matched" not in r.data)
check("sentence search finds the ZIP's own listing",
      b"High Point Test Pantry" in r.data)
check("sentence search labels the ZIP tier",
      b"Serves ZIP 27262" in r.data)
check("sentence search finds the county food listing",
      b"Greensboro Urban Ministry - Food Pantry" in r.data)
check("sentence search labels the county tier",
      b"Guilford County" in r.data)
check("ZIP tier ranks ahead of county tier",
      r.data.find(b"High Point Test Pantry")
      < r.data.find(b"Greensboro Urban Ministry - Food Pantry"))

r = client.get("/search", query_string={
    "q": "food", "state": "NC", "zip": "27288"})
check("one-word search with a ZIP loads", r.status_code == 200)
check("one-word ZIP search finds the Eden pantry",
      b"Eden Food Pantry" in r.data)
check("one-word ZIP search labels the served ZIP",
      b"Serves ZIP 27288" in r.data)

r = client.get("/search", query_string={"zip": "27263"})
check("a served ZIP finds the regional listing",
      b"Regional Test Agency" in r.data
      and b"Serves ZIP 27263" in r.data)

r = client.get("/search", query_string={
    "category": "home_health", "zip": "31705"})
check("seeded service_zips are searchable",
      b"Phoebe Home Health" in r.data
      and b"Serves ZIP 31705" in r.data)

r = client.get("/search", query_string={
    "q": "National Domestic Violence Hotline"})
check("exact-phrase search still finds the hotline",
      b"National Domestic Violence Hotline" in r.data)

r = client.get("/zip/27262")
check("browse-by-ZIP page loads", r.status_code == 200)
check("browse-by-ZIP shows the served-ZIP group",
      b"Serves ZIP 27262" in r.data
      and b"High Point Test Pantry" in r.data)
check("browse-by-ZIP shows the county group",
      b"Guilford County" in r.data
      and b"Greensboro Urban Ministry - Food Pantry" in r.data)
check("browse-by-ZIP shows the nationwide group",
      b"Nationwide" in r.data and b"988 Suicide" in r.data)

r = client.get("/zip", query_string={"zip": "27262"})
check("ZIP entry point redirects to the ZIP page",
      r.status_code == 302 and "/zip/27262" in r.headers["Location"])
r = client.get("/zip/123")
check("a malformed ZIP is 404", r.status_code == 404)

r = client.get("/zip/27299")
check("unknown ZIP falls back to the ZIP area",
      r.status_code == 200 and b"Same ZIP area (272xx)" in r.data
      and b"Eden Food Pantry" in r.data)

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
    # Since Dec 19, 2026 (one-tap flag build), a professional
    # report also marks the listing 'flagged' -- visible with
    # a re-check badge, never hidden.
    status = db.execute("SELECT status FROM resources"
                        " WHERE id = ?", (normal_id,)).fetchone()[0]
    check("report marks the listing for re-check",
          status == "flagged")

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

# Built-in local test client: absent without the flag, seeded
# approved + paid (idempotently) with it, never on Turso.
with appmod.app.app_context():
    db = appmod.get_db()
    check("demo client seeding does nothing without the flag",
          appmod.ensure_demo_client(db) is False
          and db.execute("SELECT id FROM professionals"
                         " WHERE work_email = 'test@test.com'"
                         ).fetchone() is None)
r = client.post("/login", data={"work_email": "test@test.com",
                                "password": "test123"},
                follow_redirects=True)
check("demo client cannot log in without the flag",
      b"Wrong email or password." in r.data)
os.environ["ALLOW_DEMO_LOGINS"] = "1"
with appmod.app.app_context():
    db = appmod.get_db()
    appmod.ensure_demo_client(db)
    appmod.ensure_demo_client(db)
    rows = db.execute("SELECT * FROM professionals"
                      " WHERE work_email = 'test@test.com'").fetchall()
    check("demo client seeded exactly once, approved and paid",
          len(rows) == 1 and rows[0]["approved"] == 1
          and rows[0]["paid"] == 1)
    # Even with the flag, Turso (live) refuses demo logins.
    os.environ["TURSO_DATABASE_URL"] = "libsql://example.invalid"
    os.environ["TURSO_AUTH_TOKEN"] = "not-a-real-token"
    try:
        check("demo logins are refused on Turso even with the flag",
              appmod.demo_logins_enabled() is False
              and appmod.ensure_demo_client(db) is False)
    finally:
        os.environ.pop("TURSO_DATABASE_URL", None)
        os.environ.pop("TURSO_AUTH_TOKEN", None)
r = client.post("/login", data={"work_email": "test@test.com",
                                "password": "test123"},
                follow_redirects=True)
check("demo client logs in and sees the directory",
      b"Find help near you" in r.data)
client.get("/logout")
os.environ.pop("ALLOW_DEMO_LOGINS", None)

# Run the daily check from the admin page (website check stubbed).
# The fake websites stay blocked until released below, proving the
# button returns and Admin renders without waiting for the check.
_check_entered = threading.Event()
_check_release = threading.Event()


def _blocked_fetch(url):
    _check_entered.set()
    _check_release.wait(timeout=120)
    return True


check_resources._default_fetch = _blocked_fetch
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/run-check", follow_redirects=True)
check("admin daily check returns while websites are still blocked",
      _check_entered.wait(timeout=5)
      and not _check_release.is_set()
      and b"Daily check started in the background" in r.data)
check("admin shows the running daily check and progress",
      b"A daily check is running now" in r.data
      and b"Daily check already running" in r.data)
r = client.post("/admin/run-check", follow_redirects=True)
check("a second admin click cannot start another daily check",
      b"A daily check is already running" in r.data)
_check_release.set()
for _ in range(1200):
    _state = check_resources.check_status(db_path=TEST_DB)
    if not _state["is_running"]:
        break
    time.sleep(0.1)
check("background daily check finishes and persists its outcome",
      _state["status"] == "finished"
      and _state["checked"] == _state["total"]
      and _state["finished_at"])
check_resources._default_fetch = lambda url: True
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT * FROM resource_checks").fetchone()
    check("check run is recorded", row is not None)
    # At this point the database holds the seed plus the three test
    # resources added above; the check counts all of them.
    expected_total = db.execute(
        "SELECT COUNT(*) FROM resources").fetchone()[0]
    check("check counted the resources", row["total"] == expected_total)
    check("check flagged nothing", row["flagged"] == 0)
    # A dead-site run flags every resource that has a website.
    expected_flagged = db.execute(
        "SELECT COUNT(*) FROM resources"
        " WHERE website IS NOT NULL AND website != ''").fetchone()[0]

# The checker flags a site that does not answer.
# One listing (the Eden Food Pantry above) is already flagged
# by a professional's report and has no website; it stays
# flagged and is not part of the checker's own count.
with appmod.app.app_context():
    db = appmod.get_db()
    pre_flagged_no_site = db.execute(
        "SELECT COUNT(*) FROM resources WHERE status = 'flagged'"
        " AND (website IS NULL OR website = '')").fetchone()[0]
# Since Dec 24, 2026 a run checks the flagged listings, the
# new ones, and one slice of the directory - the whole
# directory takes a week of daily runs. A week of dead-site
# runs must still flag every resource that has a website:
# nothing escapes the sweep, it just is not all on one day.
flagged_over_week = 0
for _day in range(1, 8):
    result = check_resources.run_check(
        db_path=TEST_DB, fetch=lambda url: False,
        check_date="2026-12-%02d" % _day)
    flagged_over_week += result["flagged"]
check("checker flags dead websites within the week",
      flagged_over_week == expected_flagged)
with appmod.app.app_context():
    db = appmod.get_db()
    flagged = db.execute(
        "SELECT COUNT(*) FROM resources WHERE status = 'flagged'"
        ).fetchone()[0]
    check("flagged resources are marked in the database",
          flagged == expected_flagged + pre_flagged_no_site)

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

# --- audience filter: type of help AND who it is for --------------------
# The checker tests above flagged the website listings; clear the
# flags first so the searches below see the whole directory.
check_resources.run_check(db_path=TEST_DB, fetch=lambda url: True)

r = client.get("/search?audience=seniors&county=Rockingham&city=Reidsville&q=Aging")
check("seniors filter finds the senior transit service",
      b"Aging, Disability" in r.data)
check("seniors filter hides the adults-only shelter",
      b"Weaver House" not in r.data)
r = client.get("/search?audience=seniors&category=mental_health")
check("seniors filter keeps the everyone lifelines",
      b"988 Suicide" in r.data)

r = client.get("/search?audience=children&county=Rockingham&city=Reidsville")
check("children filter hides the seniors-only transit service",
      b"Aging, Disability" not in r.data)
r = client.get("/search?audience=children&category=mental_health")
check("children filter keeps the everyone lifelines",
      b"988 Suicide" in r.data)

r = client.get("/search?category=transport&audience=seniors&county=Rockingham")
check("transport for seniors finds ADTS",
      b"Aging, Disability" in r.data)

r = client.get("/search?category=food&audience=children&county=Guilford&q=Greensboro+Urban+Ministry")
check("food for children finds the everyone pantry",
      b"Greensboro Urban Ministry" in r.data)
check("food for children hides the families-only pantry",
      b"Rockingham HOPE" not in r.data)

with appmod.app.app_context():
    db = appmod.get_db()
    adts = db.execute(
        "SELECT id FROM resources WHERE name LIKE 'Aging, Disability%'"
        ).fetchone()
r = client.get("/resource/%d" % adts["id"])
check("resource page shows who it serves",
      b"Who it serves" in r.data and b"Seniors" in r.data)

# --- daily update: flag, remove after two failed days, restore --------

stale_id = add_resource(
    name="Stale Pantry", website="https://stale-pantry.example",
    address="1 Old Rd")
blip_id = add_resource(
    name="Blip Pantry", website="https://blip-pantry.example",
    address="2 New Rd")


def stale_only(url):
    return "stale-pantry.example" not in url


def blip_only(url):
    return "blip-pantry.example" not in url


# Day one: stale site dead once — flagged, still on the public list.
result = check_resources.run_check(db_path=TEST_DB, fetch=stale_only,
                                   check_date="2026-12-11")
check("first failed day flags but does not remove",
      result["flagged"] >= 1 and result["removed"] == 0)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status FROM resources WHERE id = ?",
                     (stale_id,)).fetchone()
    check("stale listing is flagged after day one",
          row["status"] == "flagged")
r = client.get("/resource/%d" % stale_id)
check("flagged listing is still visible after day one",
      r.status_code == 200)

# Day two: still dead - STILL flagged and on the public list.
# The check never removes a listing; only the owner does, by hand.
result = check_resources.run_check(db_path=TEST_DB, fetch=stale_only,
                                   check_date="2026-12-12")
check("second failed day does not remove the listing",
      result["removed"] == 0)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status, consecutive_failures"
                     " FROM resources WHERE id = ?",
                     (stale_id,)).fetchone()
    check("stale listing is still flagged after day two",
          row["status"] == "flagged"
          and row["consecutive_failures"] == 2)
    check("the checker logs no removal",
          db.execute("SELECT COUNT(*) FROM removed_log WHERE"
                     " resource_id = ?",
                     (stale_id,)).fetchone()[0] == 0)
r = client.get("/resource/%d" % stale_id)
check("still-flagged listing is still visible after day two",
      r.status_code == 200)
r = client.get("/search?q=Stale")
check("still-flagged listing is still in search results",
      b"Stale Pantry" in r.data)

# The place's site answers again: the flag clears on its own.
result = check_resources.run_check(db_path=TEST_DB,
                                   fetch=lambda url: True,
                                   check_date="2026-12-13")
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status FROM resources WHERE id = ?",
                     (stale_id,)).fetchone()
    check("listing is verified again once its site loads",
          row["status"] == "verified")
r = client.get("/resource/%d" % stale_id)
check("listing is visible again after its site recovers",
      r.status_code == 200)

# A one-day network blip never hides a good listing. Since
# Dec 24, 2026 a plain listing is fetched on its sweep day,
# not every day - so the blip's bad day lands on whichever
# day of the week its slice comes up, inside the week.
blip_flag_day = None
for _day in range(14, 22):
    check_resources.run_check(db_path=TEST_DB, fetch=blip_only,
                              check_date="2026-12-%02d" % _day)
    with appmod.app.app_context():
        db = appmod.get_db()
        row = db.execute("SELECT status FROM resources WHERE id = ?",
                         (blip_id,)).fetchone()
    if row["status"] == "flagged":
        blip_flag_day = _day
        break
check("one failed day only flags the blip listing, within the week",
      blip_flag_day is not None)
result = check_resources.run_check(
    db_path=TEST_DB, fetch=lambda url: True,
    check_date="2026-12-%02d" % (blip_flag_day + 1))
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status FROM resources WHERE id = ?",
                     (blip_id,)).fetchone()
    check("blip listing is verified again the next day",
          row["status"] == "verified")
    check("blip listing was never removed",
          db.execute("SELECT COUNT(*) FROM removed_log WHERE"
                     " resource_id = ?", (blip_id,)).fetchone()[0] == 0)

# The check itself failing (network trouble) changes nothing.
def _raise(url):
    raise RuntimeError("no network")


with appmod.app.app_context():
    db = appmod.get_db()
    before = db.execute("SELECT status, consecutive_failures"
                        " FROM resources WHERE id = ?",
                        (blip_id,)).fetchone()
check_resources.run_check(
    db_path=TEST_DB, fetch=_raise,
    check_date="2026-12-%02d" % (blip_flag_day + 2))
with appmod.app.app_context():
    db = appmod.get_db()
    after = db.execute("SELECT status, consecutive_failures"
                       " FROM resources WHERE id = ?",
                       (blip_id,)).fetchone()
    check("network trouble changes nothing",
          after["status"] == before["status"]
          and after["consecutive_failures"]
          == before["consecutive_failures"])

# A site that refuses the check (403), asks it to slow down (429),
# or errors (5xx) is "could not tell", never a failure. Only a
# 404/410 or a domain that no longer resolves counts as gone.
class _FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


class _FakeRequests:
    def __init__(self, status_code=None, exc=None):
        self.status_code = status_code
        self.exc = exc

    def head(self, url, **kwargs):
        if self.exc is not None:
            raise self.exc
        return _FakeResponse(self.status_code)

    def get(self, url, **kwargs):
        return _FakeResponse(self.status_code)


import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("check_resources_real",
                                     check_resources.__file__)
_real_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_real_mod)
_real_fetch = _real_mod._default_fetch

_real_requests = sys.modules.get("requests")
try:
    sys.modules["requests"] = _FakeRequests(200)
    check("a site that answers is ok",
          _real_fetch("https://x.example") is True)
    sys.modules["requests"] = _FakeRequests(404)
    check("a 404 site is really gone",
          _real_fetch("https://x.example") is False)
    sys.modules["requests"] = _FakeRequests(410)
    check("a 410 site is really gone",
          _real_fetch("https://x.example") is False)
    sys.modules["requests"] = _FakeRequests(403)
    check("a 403 site is could-not-tell, not gone",
          _real_fetch("https://x.example") is None)
    sys.modules["requests"] = _FakeRequests(429)
    check("a 429 site is could-not-tell, not gone",
          _real_fetch("https://x.example") is None)
    sys.modules["requests"] = _FakeRequests(500)
    check("a 500 site is could-not-tell, not gone",
          _real_fetch("https://x.example") is None)
    sys.modules["requests"] = _FakeRequests(
        exc=RuntimeError("Failed to resolve 'gone.example'"))
    check("a domain that no longer resolves is really gone",
          _real_fetch("https://gone.example")
          is False)
    sys.modules["requests"] = _FakeRequests(
        exc=RuntimeError("Connection reset by peer"))
    check("a connection error is could-not-tell, not gone",
          _real_fetch("https://x.example") is None)
finally:
    if _real_requests is not None:
        sys.modules["requests"] = _real_requests
    else:
        sys.modules.pop("requests", None)

# ensure_daily_check starts a run only when today has none and
# none is running.
import datetime as _ensure_dt

_ensure_calls = []
_real_start_check = check_resources.start_check
_real_check_status = check_resources.check_status
check_resources.start_check = (
    lambda db_path=None, **kw: _ensure_calls.append(1)
    or {"started": True})
try:
    check_resources.check_status = lambda db_path=None, db=None: {
        "is_running": False, "check_date": "2000-01-01"}
    check_resources.ensure_daily_check(db_path=TEST_DB)
    check("ensure_daily_check starts a run when today has none",
          _ensure_calls == [1])
    _ensure_calls.clear()
    check_resources.check_status = lambda db_path=None, db=None: {
        "is_running": False,
        "check_date": _ensure_dt.date.today().isoformat()}
    check_resources.ensure_daily_check(db_path=TEST_DB)
    check("ensure_daily_check skips when today already ran",
          _ensure_calls == [])
    check_resources.check_status = lambda db_path=None, db=None: {
        "is_running": True, "check_date": "2000-01-01"}
    check_resources.ensure_daily_check(db_path=TEST_DB)
    check("ensure_daily_check skips while a run is going",
          _ensure_calls == [])
    _ensure_calls.clear()
    check_resources.check_status = lambda db_path=None, db=None: {
        "is_running": False, "is_stale": True,
        "check_date": _ensure_dt.date.today().isoformat()}
    check_resources.ensure_daily_check(db_path=TEST_DB)
    check("ensure_daily_check restarts a stalled run from today",
          _ensure_calls == [1])
finally:
    check_resources.start_check = _real_start_check
    check_resources.check_status = _real_check_status

# --- new candidates and owner remove / restore ---------------------------

with appmod.app.app_context():
    db = appmod.get_db()
    check_resources.add_candidate(
        db, name="Tiny Church Pantry", category="food",
        city="Eden", county="Rockingham", state="NC",
        source_url="https://example.org/tiny-pantry",
        notes="Found in a community guide; check before listing.")

r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
check("owner logs in for candidate review", b"Admin" in r.data)
check("admin page shows the new candidate",
      b"Tiny Church Pantry" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    cand = db.execute(
        "SELECT id FROM new_candidates WHERE name = ?",
        ("Tiny Church Pantry",)).fetchone()
r = client.post("/admin/candidate/%d/reviewed" % cand["id"],
                follow_redirects=True)
check("candidate can be marked reviewed",
      b"Tiny Church Pantry" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    cand = db.execute(
        "SELECT reviewed FROM new_candidates WHERE name = ?",
        ("Tiny Church Pantry",)).fetchone()
    check("candidate is marked reviewed in the database",
          cand["reviewed"] == 1)

# Owner removes a listing by hand (disconnected phone, place closed)
# and can put it back.
r = client.post("/admin/resource/%d/remove" % blip_id,
                data={"reason": "Phone disconnected"},
                follow_redirects=True)
check("owner can remove a listing", b"Blip Pantry" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status FROM resources WHERE id = ?",
                     (blip_id,)).fetchone()
    check("hand-removed listing is removed", row["status"] == "removed")
    log = db.execute(
        "SELECT * FROM removed_log WHERE resource_id = ?"
        " AND reason = 'Phone disconnected'",
        (blip_id,)).fetchone()
    check("hand removal is logged with the owner's reason",
          log is not None)
r = client.post("/admin/resource/%d/restore" % blip_id,
                follow_redirects=True)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT status FROM resources WHERE id = ?",
                     (blip_id,)).fetchone()
    check("owner can restore a removed listing",
          row["status"] == "verified")
client.get("/admin/logout")

# --- how it works page ---------------------------------------------------------

r = client.get("/how-it-works")
check("how it works loads", r.status_code == 200)
check("how it works states the DV rule",
      b"never show a street address" in r.data)

# --- paid access: approved is not enough, the account must be paid ----
# Verified Aid is a paid product. An account sees the directory
# only when it is logged in AND approved AND marked paid.
#
# Melanie's prices: $15.00/month for one approved professional
# (set Dec 10, 2026), and — since Dec 26, 2026 — one flat
# package price a month for a whole company, tiered by how many
# people are in the group. The old $12.00 per person/month
# organization price came off the site that day by Melanie's
# call, and so did the organization Stripe link and QR code.
# On Dec 27, 2026 the three package tiers got their own Stripe
# payment links, so a whole company pays its tier online with
# the button by that tier; over 50 people there is no button,
# because Melanie prices the group herself. Paying never turns
# an account on by itself: each person still signs up, Melanie
# approves every account by hand and marks the group paid.
# The individual Stripe link was verified live Dec 10, 2026.
OLD_STRIPE_LINK = b"https://buy.stripe.com/8x200idtx25Q3H0dwl4Ni01"
OLD_QR = b"/static/qr-subscribe.png"
INDIVIDUAL_LINK = b"https://buy.stripe.com/00w14m0GL7qaa5ofEt4Ni02"
ORGANIZATION_LINK = b"https://buy.stripe.com/fZucN42OT5i24L44ZP4Ni03"
PACKAGE_LINK_99 = b"https://buy.stripe.com/4gMbJ06154dYfpIeAp4Ni05"
PACKAGE_LINK_199 = b"https://buy.stripe.com/5kQ5kC7596m6gtMdwl4Ni06"
PACKAGE_LINK_349 = b"https://buy.stripe.com/bJe8wO0GL11M7Xg63T4Ni07"


def has_individual_checkout(data):
    return (b'href="' + INDIVIDUAL_LINK + b'"' in data
            and b"Subscribe as an individual" in data
            and b"Individual QR code" in data
            and b"qr-subscribe-individual.png" in data
            and ORGANIZATION_LINK not in data
            and b"Subscribe as an organization" not in data
            and b"Organization QR code" not in data
            and b"qr-subscribe-organization.png" not in data
            and b"Online subscription setup is being updated" not in data)


def has_new_pricing(data):
    return (b"$15.00/month for one person" in data
            and b"$12.00" not in data
            and b"per person/month" not in data)


def has_package_pricing(data):
    return (b"One flat price a month for your whole company" in data
            and b"Up to 10 people" in data and b"$99/month" in data
            and b"11 to 25 people" in data and b"$199/month" in data
            and b"26 to 50 people" in data and b"$349/month" in data
            and b"Over 50 people" in data
            and b"ask Melanie for a group price" in data)


def has_package_checkout(data):
    # One pay button for each priced tier, and no button at all
    # on the over-50 line — Melanie prices those groups herself.
    return (b'href="' + PACKAGE_LINK_99 + b'"' in data
            and b"Pay $99/month" in data
            and b'href="' + PACKAGE_LINK_199 + b'"' in data
            and b"Pay $199/month" in data
            and b'href="' + PACKAGE_LINK_349 + b'"' in data
            and b"Pay $349/month" in data
            and data.count(b'href="https://buy.stripe.com/') == 4)


def has_no_old_checkout(data):
    return (b"$29" not in data and OLD_STRIPE_LINK not in data
            and OLD_QR not in data)


r = client.get("/")
check("landing page has a professionals and organizations section",
      b"For professionals and organizations" in r.data)
check("landing page shows both new prices",
      has_new_pricing(r.data) and has_package_pricing(r.data))
check("landing page has no old price, checkout, or QR",
      has_no_old_checkout(r.data))
check("landing page shows the individual button and QR code only",
      has_individual_checkout(r.data))
check("landing page shows the three package pay buttons",
      has_package_checkout(r.data))
check("landing page says access is a paid professional product",
      b"paid professional product" in r.data)
r = client.get("/signup")
check("signup shows both new prices",
      has_new_pricing(r.data) and b"one flat package price" in r.data)
check("signup has no old price, checkout, or QR",
      has_no_old_checkout(r.data))
r = client.get("/subscribe")
check("subscribe page loads for the public", r.status_code == 200)
check("subscribe page says what a subscription gets",
      b"Intake details where published" in r.data)
check("subscribe page shows both prices Melanie set",
      has_new_pricing(r.data) and has_package_pricing(r.data))
check("subscribe page explains package pricing and accounts",
      b"one flat package price" in r.data
      and b"the price is based on how many people are in your group" in r.data
      and b"Every person needs their own approved account" in r.data)
check("subscribe page says Melanie activates paid accounts by hand",
      b"marks paid accounts active by hand" in r.data
      and b"does not turn an account on by itself" in r.data)
check("subscribe page offers the whole-company package",
      b"Whole company" in r.data and has_package_pricing(r.data))
check("subscribe page shows the individual button and QR code only",
      has_individual_checkout(r.data))
check("subscribe page shows the three package pay buttons",
      has_package_checkout(r.data))
check("both QR image files exist in static",
      all(os.path.isfile(os.path.join(
              os.path.dirname(os.path.abspath(__file__)),
              "static", name))
          for name in ("qr-subscribe-individual.png",
                       "qr-subscribe-organization.png")))
check("subscribe page has no old price, checkout, or QR",
      has_no_old_checkout(r.data))
check("new prices and the individual Stripe link are set in config",
      appmod.config.INDIVIDUAL_PRICE_LABEL
      == "$15.00/month for one person"
      and appmod.config.PACKAGE_PRICE_LABEL
      == "One flat price a month for your whole company"
      and appmod.config.PACKAGE_PRICE_LINES
      == ("Up to 10 people — $99/month",
          "11 to 25 people — $199/month",
          "26 to 50 people — $349/month",
          "Over 50 people — ask Melanie for a group price")
      and appmod.config.STRIPE_INDIVIDUAL_PAYMENT_LINK
      == INDIVIDUAL_LINK.decode()
      and appmod.config.STRIPE_ORGANIZATION_PAYMENT_LINK == ""
      and appmod.config.STRIPE_INDIVIDUAL_QR_IMAGE
      == "qr-subscribe-individual.png"
      and appmod.config.STRIPE_ORGANIZATION_QR_IMAGE == ""
      and appmod.config.PACKAGE_PAY_BUTTON_LABELS
      == ("Pay $99/month", "Pay $199/month", "Pay $349/month", "")
      and appmod.config.STRIPE_PACKAGE_PAYMENT_LINKS
      == (PACKAGE_LINK_99.decode(), PACKAGE_LINK_199.decode(),
          PACKAGE_LINK_349.decode(), ""))

# If the links are ever emptied, the pages must fall back to the
# honest setup message with no checkout buttons or QR codes.
# Restore the real settings after.
_real_links = (appmod.config.STRIPE_INDIVIDUAL_PAYMENT_LINK,
               appmod.config.STRIPE_ORGANIZATION_PAYMENT_LINK,
               appmod.config.STRIPE_PACKAGE_PAYMENT_LINKS)
appmod.config.STRIPE_INDIVIDUAL_PAYMENT_LINK = ""
appmod.config.STRIPE_ORGANIZATION_PAYMENT_LINK = ""
appmod.config.STRIPE_PACKAGE_PAYMENT_LINKS = ("", "", "", "")
r = client.get("/subscribe")
check("empty Stripe links show no checkout buttons or QR codes",
      b"buy.stripe.com" not in r.data
      and b"Subscribe as an individual" not in r.data
      and b"Subscribe as an organization" not in r.data
      and b"Pay $99/month" not in r.data
      and b"Pay $199/month" not in r.data
      and b"Pay $349/month" not in r.data
      and b"QR code" not in r.data
      and b"Online subscription setup is being updated" in r.data)
(appmod.config.STRIPE_INDIVIDUAL_PAYMENT_LINK,
 appmod.config.STRIPE_ORGANIZATION_PAYMENT_LINK,
 appmod.config.STRIPE_PACKAGE_PAYMENT_LINKS) = _real_links

# A second professional signs up and is approved — but not paid.
r = client.post("/signup", data={
    "name": "Unpaid Worker", "organization": "Helping Hands Org",
    "work_email": "staff@helpinghands.org", "role": "Case manager",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("second sign-up is accepted", b"Request sent" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1"
               " WHERE work_email = 'staff@helpinghands.org'")
    db.commit()
    unpaid_id = db.execute(
        "SELECT id FROM professionals"
        " WHERE work_email = 'staff@helpinghands.org'"
        ).fetchone()["id"]
    row = db.execute("SELECT paid FROM professionals WHERE id = ?",
                     (unpaid_id,)).fetchone()
    check("a new account starts unpaid", row["paid"] == 0)

# The unpaid account can log in (it is approved) but sees only the
# subscription page — never a resource.
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("approved unpaid account lands on the subscription page",
      b"subscription is not active" in r.data)
check("unpaid account sees both new prices and no old checkout",
      has_new_pricing(r.data) and has_package_pricing(r.data)
      and has_no_old_checkout(r.data))
check("unpaid account sees the individual button and QR code only",
      has_individual_checkout(r.data))
check("unpaid account sees the three package pay buttons",
      has_package_checkout(r.data))
check("unpaid account sees no resource names",
      b"988 Suicide" not in r.data
      and b"Eden Food Pantry" not in r.data)
r = client.get("/")
check("unpaid home is the subscription page, not the directory",
      b"subscription is not active" in r.data
      and b"Find help near you" not in r.data)
r = client.get("/search")
check("unpaid search redirects to the subscription page",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/browse")
check("unpaid browse redirects to the subscription page",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/resource/%d" % normal_id)
check("unpaid resource page redirects to the subscription page",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/resource/%d/report" % normal_id)
check("unpaid report page redirects to the subscription page",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
r = client.get("/subscription")
check("subscription page loads for the unpaid account",
      r.status_code == 200
      and b"subscription is not active" in r.data)
client.get("/logout")

# The owner sees the account as Not paid and marks it paid.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
check("owner logs in for the paid toggle", b"Admin" in r.data)
check("admin list shows the approved account as Not paid",
      b"Helping Hands Org" in r.data and b"Not paid" in r.data)
check("admin shows new pricing and no old price, checkout, or QR",
      has_new_pricing(r.data) and has_no_old_checkout(r.data))
r = client.post("/admin/professional/%d/paid" % unpaid_id,
                follow_redirects=True)
check("admin list shows Paid after the toggle",
      b"<strong>Paid</strong>" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT paid FROM professionals WHERE id = ?",
                     (unpaid_id,)).fetchone()
    check("paid flag is saved in the database", row["paid"] == 1)
client.get("/admin/logout")

# Now the same login opens the whole directory.
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("paid account login reaches the directory",
      b"Find help near you" in r.data)
r = client.get("/search?category=food&county=Rockingham")
check("paid account can search", r.status_code == 200
      and b"Eden Food Pantry" in r.data)
r = client.get("/resource/%d" % normal_id)
check("paid account can open a resource page",
      r.status_code == 200)
client.get("/logout")

# If the subscription lapses, the owner marks the account unpaid
# and the directory closes again — approval alone is not enough.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/professional/%d/unpaid" % unpaid_id,
                follow_redirects=True)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT paid FROM professionals WHERE id = ?",
                     (unpaid_id,)).fetchone()
    check("unpaid flag is saved in the database", row["paid"] == 0)
client.get("/admin/logout")
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("lapsed account is back on the subscription page",
      b"subscription is not active" in r.data)
r = client.get("/search")
check("lapsed account cannot search",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
client.get("/logout")

# --- subscription end dates: the owner can set the date an
# account is paid through. Past that date the account turns off
# by itself, the same as unpaid. No date means no end — the
# account stays on while it is marked paid.
import datetime as _dt  # noqa: E402

_today = _dt.date.today()
_yesterday = (_today - _dt.timedelta(days=1)).isoformat()
_today_s = _today.isoformat()
_next_month = (_today + _dt.timedelta(days=30)).isoformat()

# The owner marks the lapsed account paid again, then gives it
# an end date that has already passed.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid" % unpaid_id,
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid-through" % unpaid_id,
                data={"paid_through": _yesterday},
                follow_redirects=True)
check("admin list shows the paid-through date on the account",
      ("Paid through " + _yesterday).encode() in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT paid, paid_through FROM professionals"
                     " WHERE id = ?", (unpaid_id,)).fetchone()
    check("end date is saved and the account stays marked paid",
          row["paid"] == 1 and row["paid_through"] == _yesterday)
client.get("/admin/logout")

# Even though it is still marked paid, the account is past its
# end date, so it gets exactly what an unpaid account gets.
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("account past its end date lands on the subscription page",
      b"subscription is not active" in r.data)
r = client.get("/search")
check("account past its end date cannot search",
      r.status_code == 302
      and "/subscription" in r.headers["Location"])
client.get("/logout")

# An end date in the future keeps the account on, and the
# paid-through day itself still counts.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid-through" % unpaid_id,
                data={"paid_through": _next_month},
                follow_redirects=True)
client.get("/admin/logout")
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("account before its end date reaches the directory",
      b"Find help near you" in r.data)
client.get("/logout")
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid-through" % unpaid_id,
                data={"paid_through": _today_s},
                follow_redirects=True)
client.get("/admin/logout")
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("account on its paid-through day still gets in",
      b"Find help near you" in r.data)
client.get("/logout")

# Clearing the date takes the end date off for good: even after
# a past date was set once, a cleared account gets in.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid-through" % unpaid_id,
                data={"paid_through": _yesterday},
                follow_redirects=True)
r = client.post("/admin/professional/%d/paid-through" % unpaid_id,
                data={"paid_through": ""},
                follow_redirects=True)
with appmod.app.app_context():
    db = appmod.get_db()
    row = db.execute("SELECT paid_through FROM professionals"
                     " WHERE id = ?", (unpaid_id,)).fetchone()
    check("clearing the date empties it in the database",
          row["paid_through"] is None)
client.get("/admin/logout")
r = client.post("/login", data={
    "work_email": "staff@helpinghands.org",
    "password": "unpaid-test-password"}, follow_redirects=True)
check("account with no end date gets in like always",
      b"Find help near you" in r.data)
client.get("/logout")

# Logged-out visitors still see nothing but the landing page.
r = client.get("/search")
check("logged-out search still redirects to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = client.get("/resource/%d" % normal_id)
check("logged-out resource page still redirects to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])

# --- Regression: overlapping SQLite connections must not fail with
# "database is locked" (the admin Approve click hit exactly that).
# db.connect() sets WAL mode and a 30s busy timeout, so a second
# writer waits for the first one's transaction instead of raising.
import tempfile  # noqa: E402

_lock_dir = tempfile.mkdtemp(prefix="verifiedhelp-lock-test-")
_lock_db = os.path.join(_lock_dir, "lock.db")
# connect() would reroute to Turso if these were set; make sure this
# test always exercises the local SQLite path.
_saved_turso_env = {}
for _var in ("TURSO_DATABASE_URL", "TURSO_AUTH_TOKEN"):
    if _var in os.environ:
        _saved_turso_env[_var] = os.environ.pop(_var)
try:
    _c1 = dbmod.connect(_lock_db)
    _c1.execute("CREATE TABLE t (x INTEGER)")
    _c1.commit()
    _mode = _c1.execute("PRAGMA journal_mode").fetchone()[0]
    check("local SQLite connections use WAL journal mode",
          str(_mode).lower() == "wal")
    _c1.execute("BEGIN IMMEDIATE")
    _c1.execute("INSERT INTO t VALUES (1)")
    _lock_errors = []

    def _second_write():
        try:
            _c2 = dbmod.connect(_lock_db)
            _c2.execute("INSERT INTO t VALUES (2)")
            _c2.commit()
            _c2.close()
        except Exception as exc:  # noqa: BLE001 - recorded, asserted below
            _lock_errors.append(exc)

    _worker = threading.Thread(target=_second_write)
    _worker.start()
    _worker.join(timeout=2)
    check("second writer waits while the first holds the lock",
          _worker.is_alive() and not _lock_errors)
    _c1.commit()
    _worker.join(timeout=35)
    check("second writer succeeds after the first commits",
          not _worker.is_alive() and not _lock_errors)
    _row_count = _c1.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    check("both overlapping writes landed", _row_count == 2)
    _c1.close()
finally:
    os.environ.update(_saved_turso_env)
    for _suffix in ("", "-wal", "-shm"):
        if os.path.exists(_lock_db + _suffix):
            os.remove(_lock_db + _suffix)
    os.rmdir(_lock_dir)

# --- Forsyth County deep pass ---------------------------------------------
login_as_pro()
r = client.get("/search?county=Forsyth&state=NC")
body = "".join(client.get("/search?county=Forsyth&state=NC&page=%d" % n).get_data(as_text=True) for n in (1,2,3))
check(r.status_code == 200 and "The Dwelling" in body,
      "Forsyth search finds The Dwelling winter shelter")
check("City with Dwellings" in body and "Crisis Control Ministry" in body
      and "Sunnyside Ministry" in body,
      "Forsyth search finds the small local layer, not just big names")
r = client.get("/search?category=shelter&county=Forsyth&state=NC")
body = r.get_data(as_text=True)
check("Coordinated Intake Center" in body and "Center of Hope" in body,
      "Forsyth shelter search finds coordinated intake and the family shelter")
r = client.get("/search?category=domestic_violence&county=Forsyth&state=NC")
body = r.get_data(as_text=True)
check("336-723-8125" in body,
      "Forsyth DV search finds the Family Services crisis line")

# --- Guilford County deep pass --------------------------------------------
login_as_pro()
r = client.get("/search?county=Guilford&state=NC")
body = "".join(client.get("/search?county=Guilford&state=NC&page=%d" % n).get_data(as_text=True) for n in (1,2,3))
check(r.status_code == 200 and "Interactive Resource Center" in body,
      "Guilford search finds the Interactive Resource Center")
check("Open Door Ministries" in body and "Leslie's House" in body
      and "Trillium Health Resources" in body,
      "Guilford search finds the High Point layer and the county MCO")
r = client.get("/search?zip=27262")
body = r.get_data(as_text=True)
check("Open Door Ministries" in body and "Serves ZIP 27262" in body,
      "ZIP 27262 now finds real High Point listings at the top tier")
r = client.get("/zip/27262")
body = r.get_data(as_text=True)
check("Open Door Ministries" in body and "High Point Transit" in body,
      "browse-by-ZIP page for 27262 lists the High Point layer")

# --- every type of help: multi-tag help types -------------------------
# Melanie, Dec 10, 2026: veterans services in the type of help,
# and all help listed — rental assistance, power bill help, any
# and everything. One listing can carry many types at once.

check("taxonomy covers every kind of help",
      len(appmod.HELP_TYPES) >= 55
      and appmod.HELP_TYPES["veterans_services"] == "Veterans Services"
      and appmod.HELP_TYPES["rental_assistance"] == "Rental Assistance"
      and appmod.HELP_TYPES["power_bill_help"] == "Power Bill Help"
      and all(code in appmod.HELP_TYPES for code in (
          "food_pantry_groceries", "hot_meals", "food_benefits",
          "emergency_shelter", "mortgage_assistance",
          "eviction_prevention", "water_sewer_bill_help",
          "phone_internet_help", "dental_care", "detox",
          "sexual_assault", "human_trafficking",
          "diapers_baby_supplies", "education_ged",
          "furniture_household_goods", "hygiene_showers_laundry",
          "home_repair_weatherization", "car_repair",
          "id_documents", "tax_help", "reentry", "disaster_relief",
          "pet_help", "burial_funeral_help", "support_groups",
          "other_help")))
_multi = htmod.derive_help_types({
    "name": "Test Community Action", "category": "financial_help",
    "description": "Emergency rental assistance and help with"
                   " electric bills and a food pantry.",
    "audience": "everyone"})
check("a multi-service agency gets every tag it really offers",
      {"rental_assistance", "power_bill_help",
       "food_pantry_groceries"} <= set(_multi))
check("a veterans office is tagged veterans services",
      "veterans_services" in htmod.derive_help_types({
          "name": "Test Veterans Office", "category": "other",
          "description": "Free help for veterans with VA claims.",
          "audience": "veterans"}))
check("an explicit no is never tagged as that help",
      "rental_assistance" not in htmod.derive_help_types({
          "name": "Utility Help Only", "category": "utility_help",
          "description": "Utilities only, no rental assistance.",
          "audience": "everyone"}))
check("211 is a referral line, not every service it names",
      htmod.derive_help_types({
          "name": "211", "category": "other",
          "description": "Dial 2-1-1 to connect to food, housing,"
                         " utility help and health care.",
          "audience": "everyone"}) == ["information_referral"])
check("stored verified codes win and bad codes are dropped",
      htmod.help_type_list({
          "name": "X", "category": "food", "description": "pantry",
          "help_types": "veterans_services,not_a_code"})
      == ["veterans_services"])
check("plain search words map to help types",
      htmod.search_help_types("lights") == {"power_bill_help"}
      and htmod.search_help_types("veterans") == {"veterans_services"}
      and "rental_assistance" in htmod.search_help_types("rent help"))

# Existing-database migration + backfill: an old table with no
# help_types column gains it, blank rows fill in, re-running
# changes nothing, and stored tags are kept.
_old_db = "/tmp/test_verifiedhelp_help_types.db"
if os.path.exists(_old_db):
    os.remove(_old_db)
_conn = sqlite3.connect(_old_db)
_conn.row_factory = sqlite3.Row
_conn.execute("CREATE TABLE resources (id INTEGER PRIMARY KEY,"
              " name TEXT, category TEXT, description TEXT,"
              " audience TEXT, eligibility TEXT)")
_conn.execute("INSERT INTO resources VALUES (1, 'County Veterans"
              " Office', 'other', 'Help for veterans with VA"
              " claims.', 'veterans', '')")
_conn.execute("INSERT INTO resources VALUES (2, 'Community"
              " Action', 'utility_help', 'Rental assistance and"
              " electric bill help.', 'everyone', '')")
_conn.commit()
seedmod._ensure_schema(_conn)
check("migration adds the help_types column",
      "help_types" in {r[1] for r in _conn.execute(
          "PRAGMA table_info(resources)")})
check("backfill fills existing listings",
      htmod.backfill_help_types(_conn, batch_size=1) == 2
      and "veterans_services" in _conn.execute(
          "SELECT help_types FROM resources WHERE id = 1"
          ).fetchone()[0]
      and "power_bill_help" in _conn.execute(
          "SELECT help_types FROM resources WHERE id = 2"
          ).fetchone()[0])
check("backfill is idempotent", htmod.backfill_help_types(_conn) == 0)
_conn.close()
os.remove(_old_db)

# The filters themselves, on test listings whose column is blank
# (so this also proves older listings work before backfill).
login_as_pro()
add_resource(name="ZZ Test Veterans Service Office", category="other",
             description="Free help for veterans with VA claims.",
             city="Eden", county="Rockingham", state="NC",
             phone="336-555-0101")
add_resource(name="ZZ Test Community Action", category="financial_help",
             description="Emergency rental assistance and help with"
                         " electric bills and a food pantry.",
             city="Eden", county="Rockingham", state="NC",
             phone="336-555-0102")
r = client.get("/search?help_type=veterans_services&county=Rockingham")
check("veterans services filter finds the veterans office",
      b"ZZ Test Veterans Service Office" in r.data
      and b"ZZ Test Community Action" not in r.data)
r = client.get("/search?help_type=rental_assistance&county=Rockingham")
check("rental assistance filter finds the multi-service agency",
      b"ZZ Test Community Action" in r.data)
r = client.get("/search?help_type=power_bill_help&county=Rockingham")
check("power bill filter finds the same multi-service agency",
      b"ZZ Test Community Action" in r.data
      and b"Help offered:" in r.data
      and b"Power Bill Help" in r.data)
r = client.get("/search?q=lights&county=Rockingham")
check("searching lights finds power bill help",
      b"ZZ Test Community Action" in r.data)
r = client.get("/browse/NC/Rockingham?help_type=veterans_services")
check("browse pages filter by type of help too",
      b"ZZ Test Veterans Service Office" in r.data
      and b"ZZ Test Community Action" not in r.data)
r = client.get("/")
check("search form offers every type of help",
      b"Type of help" in r.data and b"Veterans Services" in r.data
      and b"Power Bill Help" in r.data)

# --- Regression: batched daily check, shared lock, same-day safety -----
# A tiny separate database makes the batch boundaries exact. The
# website check is fake, so this never touches the internet.
_daily_db = "/tmp/test_verifiedhelp_daily_check.db"
for _suffix in ("", "-wal", "-shm"):
    if os.path.exists(_daily_db + _suffix):
        os.remove(_daily_db + _suffix)
_daily = sqlite3.connect(_daily_db)
_daily.executescript("""
    CREATE TABLE resources (
        id INTEGER PRIMARY KEY, name TEXT, website TEXT, status TEXT,
        last_checked TEXT, consecutive_failures INTEGER DEFAULT 0
    );
    CREATE TABLE probe (x INTEGER);
    INSERT INTO resources VALUES
        (1, 'A', 'https://a.example', 'verified', '2026-12-09', 0),
        (2, 'B', 'https://a.example', 'verified', '2026-12-09', 0),
        (3, 'C', 'https://c.example', 'verified', '2026-12-09', 0),
        (4, 'D', '', 'verified', '2026-12-09', 0);
""")
_daily.commit()
_daily.close()

_daily_calls = []
_daily_seen = {}


def _daily_fetch(url):
    _daily_calls.append(url)
    if "c.example" in url:
        # This is the second batch's network work. The first batch
        # and its progress must already be committed, and another
        # connection must be able to write right now (a tenth of a
        # second is not enough to wait out a held write lock).
        other = sqlite3.connect(_daily_db, timeout=0.1)
        other.row_factory = sqlite3.Row
        _daily_seen["state"] = dict(other.execute(
            "SELECT status, checked, total FROM resource_check_state"
        ).fetchone())
        _daily_seen["checked_dates"] = [row[0] for row in other.execute(
            "SELECT last_checked FROM resources ORDER BY id")]
        other.execute("INSERT INTO probe VALUES (1)")
        other.commit()
        other.close()
        return False
    return True


result = check_resources.run_check(
    db_path=_daily_db, fetch=_daily_fetch, check_date="2026-12-10",
    batch_size=2, max_workers=1)
check("daily check commits progress before the next batch is fetched",
      _daily_seen["state"] == {"status": "running", "checked": 2,
                               "total": 4}
      and _daily_seen["checked_dates"][:2] == ["2026-12-10"] * 2
      and _daily_seen["checked_dates"][2:] == ["2026-12-09"] * 2)
_daily = sqlite3.connect(_daily_db)
check("another connection could write between daily-check batches",
      _daily.execute("SELECT COUNT(*) FROM probe").fetchone()[0] == 1)
_daily.close()
check("daily check fetches an exact URL only once per run",
      _daily_calls.count("https://a.example") == 1)
check("batched daily check persists the finished outcome",
      result["status"] == "finished" and result["checked"] == 4
      and result["flagged"] == 1
      and check_resources.check_status(db_path=_daily_db)["checked"] == 4)

# Clicking again today is not a second failed day.
result = check_resources.run_check(
    db_path=_daily_db, fetch=lambda url: "c.example" not in url,
    check_date="2026-12-10", batch_size=2, max_workers=1)
_daily = sqlite3.connect(_daily_db)
_daily_row = _daily.execute(
    "SELECT status, consecutive_failures FROM resources WHERE id = 3"
).fetchone()
_daily.close()
check("same-day daily-check rerun cannot remove a listing",
      result["removed"] == 0 and _daily_row == ("flagged", 1))

# An internal failure is recorded and releases the shared run.
_real_read_batch = check_resources._read_batch


def _broken_read_batch(*args):
    raise RuntimeError("simulated checker failure")


check_resources._read_batch = _broken_read_batch
try:
    result = check_resources.run_check(
        db_path=_daily_db, fetch=lambda url: True,
        check_date="2026-12-11")
finally:
    check_resources._read_batch = _real_read_batch
check("daily-check failure is recorded instead of leaving a lock",
      result["status"] == "failed"
      and "simulated checker failure" in result["error"]
      and not check_resources.check_status(
          db_path=_daily_db)["is_running"])
result = check_resources.run_check(
    db_path=_daily_db, fetch=lambda url: True, check_date="2026-12-11")
check("daily check can run again after a failure",
      result["started"] and result["status"] == "finished")

# A fresh heartbeat is a real shared lock; an old one is an
# interrupted run that may be claimed again.
_daily = sqlite3.connect(_daily_db)
_daily.execute(
    "UPDATE resource_check_state SET status = 'running',"
    " heartbeat_at = ?", (check_resources._stamp(),))
_daily.commit()
_daily.close()
result = check_resources.run_check(
    db_path=_daily_db, fetch=lambda url: True, check_date="2026-12-12")
check("shared daily-check lock refuses a duplicate run",
      not result["started"] and result["status"] == "running")
_daily = sqlite3.connect(_daily_db)
_daily.execute(
    "UPDATE resource_check_state SET heartbeat_at = ?",
    ("2026-01-01T00:00:00+00:00",))
_daily.commit()
_daily.close()
result = check_resources.run_check(
    db_path=_daily_db, fetch=lambda url: True, check_date="2026-12-12")
check("stale daily-check run can be recovered",
      result["started"] and result["status"] == "finished")
for _suffix in ("", "-wal", "-shm"):
    if os.path.exists(_daily_db + _suffix):
        os.remove(_daily_db + _suffix)

# --- the slice-a-day sweep -------------------------------------------
# Dec 24, 2026: one run no longer reads the whole directory.
# Flagged listings are still checked every day, new listings
# on the next run, and the rest in a daily slice, so every
# listing is checked at least once a week. A tiny database
# with fourteen plain listings and one flagged one proves
# the turns: day one checks everything (all of it is new),
# later days check only the flagged one plus the slice.
_sweep_db = "/tmp/test_verifiedhelp_sweep.db"
for _suffix in ("", "-wal", "-shm"):
    if os.path.exists(_sweep_db + _suffix):
        os.remove(_sweep_db + _suffix)
_sweep = sqlite3.connect(_sweep_db)
_sweep.executescript("""
    CREATE TABLE resources (
        id INTEGER PRIMARY KEY, name TEXT, website TEXT, status TEXT,
        last_checked TEXT, consecutive_failures INTEGER DEFAULT 0
    );
""")
for _i in range(1, 15):
    _sweep.execute(
        "INSERT INTO resources VALUES (?, ?, ?, 'verified',"
        " '2026-12-01', 0)",
        (_i, "Sweep %d" % _i, "https://sweep-%d.example" % _i))
_sweep.execute(
    "INSERT INTO resources VALUES (15, 'Sweep Flagged',"
    " 'https://sweep-flagged.example', 'flagged', '2026-12-01', 1)")
_sweep.commit()
_sweep.close()

_sweep_calls = []


def _sweep_fetch(url):
    _sweep_calls.append(url)
    # The flagged listing's site stays down, so it stays
    # flagged - and must be checked again every day.
    return "sweep-flagged" not in url


result = check_resources.run_check(
    db_path=_sweep_db, fetch=_sweep_fetch, check_date="2026-12-10")
check("first sweep run checks everything once",
      result["checked"] == 15)
_sweep_calls.clear()
result = check_resources.run_check(
    db_path=_sweep_db, fetch=_sweep_fetch, check_date="2026-12-11")
check("a daily run checks the flagged listing plus one slice",
      result["checked"] == 4
      and "https://sweep-flagged.example" in _sweep_calls)
_sweep = sqlite3.connect(_sweep_db)
_sweep_dates = [row[0] for row in _sweep.execute(
    "SELECT last_checked FROM resources WHERE id <= 14 ORDER BY id")]
_sweep.close()
check("the slice starts at the top of the directory",
      _sweep_dates[:3] == ["2026-12-11"] * 3
      and _sweep_dates[3] == "2026-12-10")
for _day in range(12, 16):
    _sweep_calls.clear()
    check_resources.run_check(
        db_path=_sweep_db, fetch=_sweep_fetch,
        check_date="2026-12-%02d" % _day)
    check("flagged listing is checked again on Dec %d" % _day,
          "https://sweep-flagged.example" in _sweep_calls)
_sweep = sqlite3.connect(_sweep_db)
_sweep_dates = [row[0] for row in _sweep.execute(
    "SELECT last_checked FROM resources WHERE id <= 14 ORDER BY id")]
_sweep.close()
check("the whole directory is swept within the week",
      all(date >= "2026-12-11" for date in _sweep_dates))
for _suffix in ("", "-wal", "-shm"):
    if os.path.exists(_sweep_db + _suffix):
        os.remove(_sweep_db + _suffix)

# --- printable meetings handout -------------------------------------------
# Dec 11, 2026: official finders only, no copied schedule, no
# open-now claim, no DV listing or address ever, 30-day expiry.

local_group_id = add_resource(
    name="Eden AA Support Group", category="addiction",
    description="Weekly peer support group.",
    phone="336-555-0142", website="https://example.org/aa-eden",
    address="10 Group Ln", city="Eden", county="Rockingham",
    state="NC", zip="27288")
statewide_group_id = add_resource(
    name="North Carolina AA Support Group Finder", category="addiction",
    description="Statewide official AA meeting finder.",
    website="https://example.org/aa-nc",
    city="", county="", state="NC", zip="")
flagged_group_id = add_resource(
    name="Flagged AA Support Group", category="addiction",
    description="Weekly peer support group.",
    phone="336-555-0143", website="https://example.org/aa-flagged",
    city="Eden", county="Rockingham", state="NC", zip="27288",
    status="flagged")
removed_group_id = add_resource(
    name="Closed AA Support Group", category="addiction",
    description="Weekly peer support group.",
    city="Eden", county="Rockingham", state="NC", zip="27288",
    status="removed")
dv_group_id = add_resource(
    name="Safe Haven Support Group", category="domestic_violence",
    description="Support group for survivors.",
    phone="336-555-0199", address="123 Secret St", city="Eden",
    county="Rockingham", state="NC", zip="27288")
# A VA listing sharing Eden's ZIP makes 27288 a border ZIP.
va_group_id = add_resource(
    name="Martinsville AA Support Group", category="addiction",
    description="Weekly peer support group.",
    city="Martinsville", county="Henry", state="VA", zip="27288")

anon = appmod.app.test_client()
r = anon.get("/meetings/handout?zip=27288")
check("meetings handout requires login",
      r.status_code in (301, 302, 303, 308))

r = client.get("/meetings/handout?state=NC&county=Rockingham")
check("meetings handout loads for a county", r.status_code == 200)
check("meetings handout shows the local group",
      b"Eden AA Support Group" in r.data)
check("meetings handout shows the NC statewide finder",
      b"North Carolina AA Support Group Finder" in r.data)
check("meetings handout shows the national AA finder",
      b"Alcoholics Anonymous (AA) - Find A.A. Near You" in r.data)
check("meetings handout hides the VA statewide finder for NC",
      b"Virginia Alcoholics Anonymous - Area 71" not in r.data)
check("meetings handout shows the full finder URL as text",
      b"https://example.org/aa-eden" in r.data)
check("meetings handout shows the phone in bold",
      b"336-555-0142" in r.data)
check("meetings handout flags a flagged listing",
      b"Re-check pending" in r.data)
check("meetings handout excludes a removed listing",
      b"Closed AA Support Group" not in r.data)
check("meetings handout never shows a DV group",
      b"Safe Haven Support Group" not in r.data)
check("meetings handout never shows a DV address",
      b"123 Secret St" not in r.data)
check("meetings handout never claims a meeting is open now",
      b"open now" not in
      r.data.split(b"<body", 1)[1].lower())
# (The site-wide meta description in <head> says "open now" about
# the directory as a whole; the sheet itself must never say it.)
check("meetings handout says check today, finders not a schedule",
      b"not a schedule" in r.data)
check("meetings handout shows the DV hotline, not an address",
      b"1-800-799-7233" in r.data)
check("meetings handout shows 988 and 911",
      b"988" in r.data and b"911" in r.data)
check("meetings handout lists each group once",
      r.data.count(b"Eden AA Support Group") == 1)

import datetime as _dt
_expected_expiry = (_dt.date.today()
                    + _dt.timedelta(days=30)).strftime("%Y-%m-%d")
check("meetings handout expires 30 days after printing",
      ("Do not use after %s." % _expected_expiry).encode() in r.data)

r = client.get("/meetings/handout?zip=27288")
check("meetings handout resolves a ZIP to its county",
      r.status_code == 200 and b"Eden AA Support Group" in r.data)
check("border ZIP handout shows both states' finders",
      b"North Carolina AA Support Group Finder" in r.data
      and b"Virginia Alcoholics Anonymous - Area 71" in r.data)
check("border ZIP handout shows the VA local group",
      b"Martinsville AA Support Group" in r.data)

r = client.get("/meetings/handout?zip=27288&large=1")
check("meetings large print uses the large style",
      b"font-size: 1.35rem" in r.data)
check("meetings large print keeps the location",
      b"Eden AA Support Group" in r.data)

r = client.get("/meetings/handout?zip=99999")
check("unknown ZIP handout is honest about the gap",
      r.status_code == 200
      and b"cannot be read from the data" in r.data)
check("unknown ZIP handout still shows national finders",
      b"Alcoholics Anonymous (AA) - Find A.A. Near You" in r.data)

r = client.get("/meetings/handout?state=NC&county=Anson")
check("county with no local group is honest about the gap",
      r.status_code == 200
      and b"gap in our data" in r.data)
check("county gap handout still shows state finders",
      b"North Carolina AA Support Group Finder" in r.data)

r = client.get("/robots.txt")
check("robots.txt disallows the meetings handout",
      b"Disallow: /meetings" in r.data)

os.environ.pop("ADMIN_PASSWORD", None)
os.remove(TEST_DB)
check("test database cleaned up", not os.path.exists(TEST_DB))

print("\n%d checks passed." % PASSED)
