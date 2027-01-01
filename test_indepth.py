"""Tests for the NC + VA in-depth build. Run with:
python3 test_indepth.py

A throwaway database with hand-made fixtures — the real seed is
never loaded or touched, and nothing here reaches the internet.
Right Now centerpiece, conservative hours, barriers, referral,
winter shelters and warming stations, situations, print, honest
gaps, trust, cross-county ZIPs, saved lists, admin quality,
security, and the data-patch tool.
"""

import datetime
import json
import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_ncva_indepth_%d.db" % os.getpid()
for _suffix in ("", "-wal", "-shm"):
    if os.path.exists(TEST_DB + _suffix):
        os.remove(TEST_DB + _suffix)

import app as appmod  # noqa: E402
import help_types as htmod  # noqa: E402
import indepth as idmod  # noqa: E402
import seed as seedmod  # noqa: E402
import situations as sitmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
# Fixtures only: never load the 15,000-row seed in this suite.
REAL_LOAD_SEED = seedmod.load_seed
appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()
PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def add(**fields):
    base = {
        "name": "Test", "category": "food", "description": "Test.",
        "phone": "336-555-0100", "website": "", "address": "",
        "city": "Eden", "county": "Rockingham", "state": "NC",
        "zip": "27288", "hours": "", "verified_on": "2026-12-10",
        "last_checked": "2026-12-10", "status": "verified",
        "source": "test source", "is_national": 0, "hide_address": 0,
        "audience": "everyone", "help_types": "", "languages": "",
        "cost": "", "service_zips": "",
    }
    base.update(fields)
    for name in idmod.INDEPTH_FIELDS:
        base[name] = idmod.normalize_field(name, base.get(name, ""))
    with appmod.app.app_context():
        db = appmod.get_db()
        cols = list(base)
        cur = db.execute(
            "INSERT INTO resources (%s) VALUES (%s)"
            % (", ".join(cols), ", ".join("?" * len(cols))),
            [base[c] for c in cols])
        db.commit()
        return cur.lastrowid


SECRET = "999 Secret Shelter Road"
pantry = add(
    name="Eden Test Pantry", hours="Mon-Fri 9:00 AM-5:00 PM",
    help_types="food_pantry_groceries", languages="English and Spanish",
    cost="Free", address="100 Main St", check_method="phone",
    barriers={"no_id_needed": "yes", "referral_required": "no",
              "sobriety_required": "no", "pets": "no",
              "bogus": "yes", "walk_in": "maybe"},
    referral_accepts=["police", "school", "bogus"], drop_off="yes",
    referral_phone="336-555-0199", same_day="yes",
    last_intake="4:30 PM", after_hours_phone="336-555-0198")
add(name="Reidsville Test Pantry", city="Reidsville", zip="27320",
    help_types="food_pantry_groceries", phone="336-555-0101")
add(name="Reidsville Test Closet", city="Reidsville", zip="27320",
    category="clothing", help_types="clothing", phone="336-555-0102")
add(name="Regional Test Office", city="Walnut Cove", zip="27052",
    help_types="information_referral", phone="336-555-0103")
winter = add(
    name="Eden Winter Shelter", category="shelter",
    description="Winter shelter, cold-weather beds.",
    hours="Daily 6:00pm-7:00am", phone="336-555-0104",
    season_dates="Dec 1, 2026 - Mar 31, 2027",
    temp_threshold="Opens below 32F", check_in_time="6:00-8:00 PM",
    last_intake="9:00 PM", pickup_points="Library at 5:30 PM",
    season_status="2026-27 confirmed", check_method="website",
    barriers={"no_id_needed": "yes", "couples": "yes",
              "criminal_record_ok": "yes", "intoxicated_ok": "yes"})
warming = add(
    name="Eden Warming Station", category="other",
    description="Warming center during cold weather.",
    phone="336-555-0105", season_status="Last season - call to confirm",
    temp_threshold="Below 40F last season")
dv = add(
    name="Rockingham DV Hotline", category="domestic_violence",
    description="Domestic violence hotline and shelter.",
    address=SECRET, hours="24-hour hotline", phone="336-555-0106",
    answers_24_7="yes", help_types="domestic_violence")
add(name="Rockingham Crisis Line", category="mental_health",
    hours="24/7", phone="336-555-0107",
    help_types="crisis_suicide_help,mental_health")
add(name="Caswell Link Pantry", county="Caswell", city="Reidsville",
    zip="27320", phone="336-555-0108",
    help_types="food_pantry_groceries")
caswell_shelter = add(
    name="Caswell General Shelter", county="Caswell",
    city="Yanceyville", zip="27379", category="shelter",
    description="Emergency shelter beds.", phone="336-555-0109",
    hours="Mon-Fri 8:00am-8:00pm")
add(name="Stokes Pantry One", county="Stokes", city="Walnut Cove",
    zip="27052", phone="336-555-0110", help_types="food_pantry_groceries")
add(name="Stokes Pantry Two", county="Stokes", city="Walnut Cove",
    zip="27052", phone="336-555-0111", help_types="food_pantry_groceries")
add(name="National Test Line", county="", city="", state="US", zip="",
    is_national=1, category="mental_health", hours="24/7",
    phone="988", help_types="crisis_suicide_help")
add(name="Unknown Hours Clinic", category="medical",
    hours="3rd Saturday of each month 7:00am-10:00am",
    phone="336-555-0112", help_types="medical_care",
    last_checked="2026-01-01")

# --- conservative hours parser -------------------------------------------
THU_10 = datetime.datetime(2026, 12, 10, 10, 0, tzinfo=idmod.EASTERN)
THU_2 = datetime.datetime(2026, 12, 10, 2, 0, tzinfo=idmod.EASTERN)
SAT_10 = datetime.datetime(2026, 12, 12, 10, 0, tzinfo=idmod.EASTERN)
check("Dec 10 2026 fixture is a Thursday", THU_10.weekday() == 3)
check("plain weekday hours open", idmod.open_status(
    "Mon-Fri 9:00 AM-5:00 PM", THU_10) == "open")
check("plain weekday hours closed at 2am", idmod.open_status(
    "Mon-Fri 9:00 AM-5:00 PM", THU_2) == "closed")
check("plain weekday hours closed Saturday", idmod.open_status(
    "Monday-Friday 8:30 a.m.-5:00 p.m.", SAT_10) == "closed")
check("day list with ampersand", idmod.open_status(
    "Tue & Thu 10:00am-2:00pm", THU_10) == "open")
check("split shift lunch is closed", idmod.open_status(
    "Monday-Thursday 8:30am-12:00pm and 1:00pm-3:30pm",
    THU_10.replace(hour=12, minute=30)) == "closed")
check("overnight shelter open at 2am", idmod.open_status(
    "Daily 6:00pm-7:00am, 365 days a year", THU_2) == "open")
check("shared meridiem", idmod.open_status(
    "Tuesdays 1:00-3:00 p.m.",
    datetime.datetime(2026, 12, 8, 14, tzinfo=idmod.EASTERN)) == "open")
check("24-hour hotline always", idmod.parse_hours("24-hour hotline")
      == "always")
check("24/7/365 always", idmod.parse_hours("24/7/365") == "always")
for text in ("Mon-Fri 9-5", "8:30 AM-5:00 PM", "By appointment",
             "3rd Saturday of each month 7:00am-10:00am",
             "Seasonal, 5:30pm-7:00am",
             "Mon-Fri 8:00am-5:00pm; on call 24/7",
             "Monday-Friday 9:00 AM-5:00 PM; closed holidays",
             "Call to ask", "", "School year",
             "October-March on nights 38 degrees or below"):
    check("unknown, never guessed: %r" % text,
          idmod.open_status(text, THU_10) == "unknown")
check("open label says Eastern", "Eastern" in idmod.open_label(
    {"hours": "Mon-Fri 9:00 AM-5:00 PM"}, THU_10))

# --- schema contract ------------------------------------------------------
check("barriers drop bogus keys and values",
      idmod.clean_barriers({"pets": "yes", "x": "yes",
                            "walk_in": "maybe"}) == {"pets": "yes"})
check("referral codes validated and ordered",
      idmod.clean_referral_accepts(["school", "police", "x"])
      == ["police", "school"])
check("barriers stored as JSON text",
      json.loads(idmod.normalize_field("barriers", {"pets": "yes"}))
      == {"pets": "yes"})
check("referral stored as JSON list",
      json.loads(idmod.normalize_field("referral_accepts", ["ems"]))
      == ["ems"])
check("yes/no validated", idmod.normalize_field("drop_off", "yep") == "")
check("check method validated",
      idmod.normalize_field("check_method", "PHONE") == "phone"
      and idmod.normalize_field("check_method", "guess") == "")
check("missing barrier is call to ask",
      dict((k, v) for k, _l, v in idmod.barrier_rows({}))["pets"]
      == "Call to ask")
check("explicit no filter semantics",
      idmod.matches_barriers(
          {"barriers": {"referral_required": "no"}},
          ["referral_required"])
      and not idmod.matches_barriers({}, ["referral_required"])
      and not idmod.matches_barriers(
          {"barriers": {"referral_required": "yes"}},
          ["referral_required"]))
check("season confirmed only when plain",
      idmod.season_confirmed({"season_status": "2026-27 confirmed"})
      and not idmod.season_confirmed(
          {"season_status": "Last season - call to confirm"})
      and not idmod.season_confirmed({}))
check("trust label never assumes method",
      idmod.trust_label({"last_checked": "2026-12-10"})
      == "last checked 2026-12-10")

# Old database gains every new column.
_old = TEST_DB + ".old"
_conn = sqlite3.connect(_old)
_conn.execute("CREATE TABLE resources (id INTEGER PRIMARY KEY,"
              " name TEXT, category TEXT)")
_conn.commit()
seedmod._ensure_schema(_conn)
_cols = {r[1] for r in _conn.execute("PRAGMA table_info(resources)")}
check("migration adds in-depth and winter columns",
      set(idmod.INDEPTH_FIELDS) <= _cols)
_conn.close()
os.remove(_old)

# Seed loader: new fields in, existing row refreshed, never blanked.
with tempfile.TemporaryDirectory() as tmp:
    seed_path = os.path.join(tmp, "seed.json")
    db_path = os.path.join(tmp, "x.db")
    row = {"name": "Seed Winter", "category": "shelter",
           "phone": "1", "county": "Rockingham", "state": "NC",
           "description": "Winter shelter.",
           "barriers": {"pets": "yes"}, "referral_accepts": ["ems"],
           "season_status": "2026-27 confirmed",
           "temp_threshold": "Below 32F"}
    json.dump([row], open(seed_path, "w"))
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    seedmod._ensure_schema(conn)
    check("seed inserts in-depth row",
          REAL_LOAD_SEED(conn, seed_path) == (1, 0))
    got = conn.execute("SELECT * FROM resources").fetchone()
    check("seed stored barriers and season",
          idmod.barriers_of(got) == {"pets": "yes"}
          and got["season_status"] == "2026-27 confirmed"
          and "winter_shelter" in got["help_types"])
    row["barriers"] = {}
    row["last_intake"] = "9 PM"
    json.dump([row], open(seed_path, "w"))
    REAL_LOAD_SEED(conn, seed_path)
    got = conn.execute("SELECT * FROM resources").fetchone()
    check("seed refresh adds, never blanks",
          got["last_intake"] == "9 PM"
          and idmod.barriers_of(got) == {"pets": "yes"})
    conn.close()

# --- winter types and synonyms -------------------------------------------
check("white flag is winter shelter", "winter_shelter" in
      htmod.derive_help_types({"name": "White Flag", "category":
                               "shelter", "description": "Beds."}))
check("warming center is not a bed",
      htmod.derive_help_types(
          {"name": "Library Warming Center", "category": "other",
           "description": "Warming station."}) == ["warming_station"])
check("stored row gains winter on read", "winter_shelter" in
      htmod.help_type_list({"name": "Code Blue", "category": "shelter",
                           "description": "Overflow shelter.",
                           "help_types": "emergency_shelter"}))
for query, code in (("warming station", "warming_station"),
                    ("white flag", "winter_shelter"),
                    ("code blue", "winter_shelter"),
                    ("cold weather", "winter_shelter"),
                    ("overflow", "winter_shelter"),
                    ("winter shelter", "winter_shelter")):
    check("search synonym %r" % query,
          code in htmod.search_help_types(query))

# --- gating ---------------------------------------------------------------
for path in ("/right-now?zip=27288", "/situations",
             "/situations/homeless-at-2am?zip=27288",
             "/situations/homeless-at-2am/handout?zip=27288",
             "/resource/%d/handout" % pantry,
             "/cheat-sheet/NC/Rockingham", "/saved",
             "/admin/data-quality", "/admin/export/NC/Rockingham.csv"):
    r = client.get(path)
    check("gated logged out: %s" % path,
          r.status_code == 302 and b"Eden Test Pantry" not in r.data)

r = client.get("/")
body = r.get_data(as_text=True)
check("landing names every profession",
      all(w in body for w in ("law enforcement", "dispatch", "EMS",
                              "hospital discharge", "clergy",
                              "victim advocates", "reentry",
                              "veterans", "aging")))
check("landing still professionals only, paid",
      "not open to the general public" in body
      and "approved by hand" in body and "paid" in body)
check("security headers",
      r.headers.get("X-Content-Type-Options") == "nosniff"
      and "frame-ancestors 'none'" in
      r.headers.get("Content-Security-Policy", ""))
r = client.post("/provider-correction", data={"organization": "X"},
                headers={"Origin": "https://evil.example"})
check("cross-site POST refused", r.status_code == 403)
r = client.get("/robots.txt")
check("robots keeps directory private",
      b"Disallow: /right-now" in r.data
      and b"Disallow: /situations" in r.data)

# Accounts: one paid professional, one approved unpaid.
for email in ("pro@test.gov", "unpaid@test.gov"):
    client.post("/signup", data={
        "name": "Test Pro", "organization": "County",
        "work_email": email, "role": "Deputy",
        "password": "pro-test-password"})
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved=1, paid=1"
               " WHERE work_email='pro@test.gov'")
    db.execute("UPDATE professionals SET approved=1"
               " WHERE work_email='unpaid@test.gov'")
    db.commit()
client.post("/login", data={"work_email": "unpaid@test.gov",
                            "password": "pro-test-password"})
r = client.get("/right-now?zip=27288")
check("unpaid account sees no right now",
      r.status_code == 302 and b"Eden" not in r.data)
client.get("/logout")
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})

# --- centerpiece ----------------------------------------------------------
r = client.get("/")
body = r.get_data(as_text=True)
check("search-first home after login",
      body.find("Real help right now") < body.find("Find help near you")
      and "What do I do right now?" in body)
check("centerpiece has one ZIP/city/county box, right-now button, winter",
      all(w in body for w in ("ZIP, city, or county",
                              "Show real help right now",
                              "Winter / Cold-Weather Shelter",
                              "Warming Station",
                              "hours not published — call")))
# Dec 31: the home page no longer carries the right-now form -- one
# button takes you to the right-now page, and the situations all
# live on the situations page now.
r = client.get("/situations")
sbody = r.get_data(as_text=True)
check("all situations prominent",
      all(s["title"] in sbody for s in sitmod.SITUATIONS.values()))
check("full directory still accessible", "Browse by State" in body
      and "Type of help" in body)

r = client.get("/right-now?zip=27288&at=2026-12-10T10:00")
body = r.get_data(as_text=True)
check("right now loads by ZIP", r.status_code == 200)
check("winter first, with rules",
      body.find("Winter shelters and warming stations")
      < body.find("Open or answering 24/7")
      and "Opens below 32F" in body and "Library at 5:30 PM" in body
      and "This season confirmed" in body)
check("last season never current",
      "Not confirmed for this season" in body
      and "call to confirm before sending anyone" in body)
check("open now group has pantry",
      "Open now, from published hours" in body
      and "Eden Test Pantry" in body)
check("unknown hours shown, not hidden",
      "Hours not published or not plain enough to read" in body
      and "Unknown Hours Clinic" in body)
check("24/7 and after-hours and last intake",
      "Rockingham Crisis Line" in body and "336-555-0198" in body
      and "Last intake: 4:30 PM" in body)
check("cross-county Caswell in Eden right now",
      "Caswell General Shelter" in body and "Nearby" in body)
check("DV address never in right now", SECRET not in body)
check("Eastern stated", "Eastern time" in body)

r = client.get("/right-now", query_string={
    "state": "NC", "county": "Rockingham", "situation": "homeless-at-2am"})
check("centerpiece situation redirects with place",
      r.status_code == 302
      and "/situations/homeless-at-2am" in r.headers["Location"])
r = client.get("/right-now?zip=99999")
check("unknown ZIP honest", b"cannot be read from the data" in r.data)

# --- search filters -------------------------------------------------------
def search(**args):
    return client.get("/search", query_string=args).get_data(as_text=True)


body = search(zip="27288", at="2026-12-10T10:00")
check("Eden ZIP surfaces Caswell, labeled nearby",
      "Caswell General Shelter" in body and "Nearby — Caswell" in body
      and body.find("Eden Test Pantry")
      < body.find("Caswell General Shelter"))
body = search(county="Rockingham", open_now="1",
              at="2026-12-10T10:00")
check("open-now filter keeps open, counts unknown",
      "Eden Test Pantry" in body
      and "Unknown Hours Clinic" not in body
      and "set aside" in body and "Unknown is not closed" in body)
body = client.get(
    "/search?county=Rockingham&barrier=no_id_needed"
    "&barrier=referral_required").get_data(as_text=True)
check("barrier filters explicit only",
      "Eden Test Pantry" in body and "Eden Winter Shelter" not in body)
body = search(county="Rockingham", barrier="pets")
check("unknown barrier never matches", "Eden Test Pantry" not in body)
check("referral filter", "Eden Test Pantry" in
      search(county="Rockingham", referral="police"))
check("drop-off filter", "Eden Test Pantry" in
      search(county="Rockingham", drop_off="1"))
check("same-day filter", "Eden Test Pantry" in
      search(county="Rockingham", same_day="1"))
check("24/7 filter", "Rockingham DV Hotline" in
      search(county="Rockingham", answers_24_7="1"))
check("Spanish filter", "Eden Test Pantry" in
      search(county="Rockingham", language="spanish"))
check("free filter", "Eden Test Pantry" in
      search(county="Rockingham", free="1"))
check("winter help type filter", "Eden Winter Shelter" in
      search(county="Rockingham", help_type="winter_shelter"))
check("warming search words", "Eden Warming Station" in
      search(county="Rockingham", q="warming station"))
body = search(county="Rockingham", sort="open_now",
              at="2026-12-10T10:00")
check("open-now sort puts 24/7 before unknown",
      body.find("Rockingham Crisis Line")
      < body.find("Unknown Hours Clinic"))
check("stale badge", "older than 90 days" in
      search(county="Rockingham", q="clinic"))

# --- detail, trust, handout ----------------------------------------------
r = client.get("/resource/%d" % pantry)
body = r.get_data(as_text=True)
check("detail barriers yes no call",
      "No ID needed: <strong>Yes</strong>" in body
      and "Pets allowed: <strong>No</strong>" in body
      and "Couples can stay together: <strong>Call to ask</strong>"
      in body)
check("detail referral only where present",
      "Police / sheriff" in body and "336-555-0199" in body)
check("detail trust record", "Phone-checked" in body
      and "test source" in body)
check("copy, mailto, sms, directions, print",
      all(w in body for w in ("Copy referral summary", "mailto:?",
                              "sms:?", "Directions",
                              "Printable handout", "Large print")))
r = client.get("/resource/%d" % dv)
body = r.get_data(as_text=True)
check("DV detail no address, no directions",
      SECRET not in body and "external map" not in body)
with appmod.app.app_context():
    row = appmod.get_db().execute(
        "SELECT * FROM resources WHERE id=?", (dv,)).fetchone()
    check("DV summary no address",
          SECRET not in appmod.referral_summary(row)
          and appmod.directions_url(row) is None)
r = client.get("/resource/%d/handout?large=1" % winter)
body = r.get_data(as_text=True)
check("winter handout dated, large, honest",
      "Printed" in body and "1.35rem" in body
      and "Opens below 32F" in body and "call to confirm tonight"
      in body)

# --- situations -----------------------------------------------------------
check("99 situations", len(sitmod.SITUATIONS) == 99)
for slug in sitmod.SITUATIONS:
    r = client.get("/situations/%s?zip=27288&at=2026-12-10T02:00" % slug)
    body = r.get_data(as_text=True)
    check("situation %s" % slug,
          r.status_code == 200 and "does not replace 911" in body
          and "mandated reporting" in body and "Tonight" in body
          and "Tomorrow" in body and "Printable handout" in body
          and SECRET not in body)
body = client.get(
    "/situations/homeless-at-2am?zip=27288&at=2026-12-10T02:00"
).get_data(as_text=True)
check("2am pulls real winter shelter first",
      "Eden Winter Shelter" in body and "First call" in body)
body = client.get(
    "/situations/older-person-no-heat?zip=27288").get_data(as_text=True)
check("no-heat includes warming backup", "Eden Warming Station" in body)
body = client.get(
    "/situations/dv-wont-go-to-shelter?zip=27288").get_data(as_text=True)
check("DV situation hotline, no address, paper warning",
      "Rockingham DV Hotline" in body and SECRET not in body
      and "safe to carry" in body)
body = client.get(
    "/situations/homeless-at-2am/handout?zip=27288").get_data(as_text=True)
check("situation handout dated and disclaimed",
      "Printed" in body and "does not replace 911" in body)

# --- gaps and cheat sheet -------------------------------------------------
body = client.get("/browse/NC/Stokes").get_data(as_text=True)
check("honest county gap derived from data",
      "No verified general emergency shelter" in body
      and "in this county in Verified Aid" in body)
check("gap shows nearest real option",
      "Eden Winter Shelter" in body or "Caswell" in body)
body = client.get("/cheat-sheet/NC/Rockingham").get_data(as_text=True)
check("cheat sheet winter, 24/7, date, no DV address",
      "Winter shelters and warming stations" in body
      and "Printed" in body and SECRET not in body
      and "not a live board" in body)

# --- saved, correction, Spanish ------------------------------------------
client.post("/resource/%d/favorite" % pantry, data={"next": "/saved"})
client.post("/saved-searches", data={
    "name": "Eden no ID",
    "query_string": "zip=27288&barrier=no_id_needed&client_name=NOPE"})
body = client.get("/saved").get_data(as_text=True)
check("saved listing, search, recent",
      "Eden Test Pantry" in body and "Eden no ID" in body
      and "Recently viewed" in body and "NOPE" not in body)
r = client.post("/provider-correction", data={
    "organization": "Eden Test Pantry", "county": "Rockingham",
    "state": "NC", "correction": "Hours changed.",
    "source_url": "https://example.org/hours"})
check("provider correction accepted for review",
      b"reviews it by hand" in r.data)
client.get("/language/es?next=/")
body = client.get("/").get_data(as_text=True)
check("Spanish chrome, English data honest",
      "Ahora mismo" in body and "stays exactly as published" in body)
client.get("/language/en?next=/")

# --- admin quality, CSV, audit -------------------------------------------
client.get("/logout")
client.post("/admin/login", data={"password": "owner-test-password"})
body = client.get("/admin/data-quality?state=NC").get_data(as_text=True)
check("data quality by county",
      "Rockingham County, NC" in body and "Winter unconfirmed" in body
      and "Eden Test Pantry" in body)
r = client.get("/admin/export/NC/Rockingham.csv")
check("admin CSV, DV address blank",
      r.status_code == 200 and b"Eden Winter Shelter" in r.data
      and SECRET.encode() not in r.data)
body = client.get("/admin/data-quality").get_data(as_text=True)
check("admin action log", "county CSV export" in body)
client.get("/admin/logout")

# Login throttle on a throwaway account name.
for _ in range(10):
    client.post("/login", data={"work_email": "guess@test.gov",
                                "password": "wrong-password"})
r = client.post("/login", data={"work_email": "guess@test.gov",
                                "password": "wrong-password"})
check("login guessing paused", b"Too many failed" in r.data)

# --- data patch tool ------------------------------------------------------
sys.path.insert(0, os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "tools"))
import apply_data_patch as patchmod  # noqa: E402

seed = [{"name": "A", "phone": "1", "county": "Rockingham",
         "state": "NC", "category": "shelter",
         "barriers": {"pets": "yes"}},
        {"name": "DV", "phone": "2", "county": "Rockingham",
         "state": "NC", "category": "domestic_violence"}]
lines, problems = patchmod.apply_patch(seed, {
    "updates": [
        {"match": {"name": "A", "phone": "1", "county": "Rockingham",
                   "state": "NC"},
         "fields": {"hours": "Daily 6:00pm-7:00am",
                    "barriers": {"no_id_needed": "yes"},
                    "season_status": "2026-27 confirmed"},
         "source_url": "https://example.org"},
        {"match": {"name": "Missing", "phone": "9",
                   "county": "Rockingham", "state": "NC"},
         "fields": {"hours": "x"}},
        {"match": {"name": "DV", "phone": "2", "county": "Rockingham",
                   "state": "NC"},
         "fields": {"address": SECRET}}],
    "new_listings": [
        {"name": "New Warming", "category": "other", "phone": "3",
         "county": "Caswell", "state": "NC"},
        {"name": "A", "category": "shelter", "phone": "1",
         "county": "Rockingham", "state": "NC"}]})
check("patch exact match, barrier merge, source",
      seed[0]["barriers"] == {"pets": "yes", "no_id_needed": "yes"}
      and "example.org" in seed[0]["source"]
      and seed[0]["season_status"] == "2026-27 confirmed")
check("patch reports unmatched, DV, duplicate",
      problems == 3 and any("UNMATCHED" in x for x in lines)
      and any("REFUSED domestic" in x for x in lines)
      and any("DUPLICATE" in x for x in lines)
      and "address" not in seed[1])
check("patch new listing added", seed[-1]["name"] == "New Warming")
with tempfile.TemporaryDirectory() as tmp:
    seed_path = os.path.join(tmp, "seed.json")
    patch_path = os.path.join(tmp, "patch.json")
    json.dump(seed, open(seed_path, "w"))
    json.dump({"updates": []}, open(patch_path, "w"))
    before = open(seed_path).read()
    check("patch dry run by default",
          patchmod.main(["--seed", seed_path, patch_path]) == 0
          and open(seed_path).read() == before)

print("\n%d checks passed." % PASSED)
