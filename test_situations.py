"""Tests for the situations expansion and tonight's describe box.

Run with: python3 test_situations.py

Throwaway fixtures and a mocked weather feed — the real seed is
never loaded and nothing reaches the internet.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = "/tmp/test_va_situations_%d.db" % os.getpid()
for _s in ("", "-wal", "-shm"):
    if os.path.exists(DB + _s):
        os.remove(DB + _s)
import app as appmod  # noqa: E402
import config  # noqa: E402
import indepth as idmod  # noqa: E402
import situations as sitmod  # noqa: E402

appmod.DB_PATH = DB
appmod.app.config["TESTING"] = True
appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
client = appmod.app.test_client()
PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def add(**fields):
    base = {"name": "Test", "category": "food", "description": "Test.",
            "phone": "336-555-0100", "website": "", "address": "",
            "city": "Eden", "county": "Rockingham", "state": "NC",
            "zip": "27288", "hours": "", "verified_on": "2026-12-10",
            "last_checked": "2026-12-10", "status": "verified",
            "source": "test source", "is_national": 0,
            "hide_address": 0, "audience": "everyone", "help_types": "",
            "languages": "", "cost": "", "service_zips": ""}
    base.update(fields)
    for name in idmod.INDEPTH_FIELDS:
        base[name] = idmod.normalize_field(name, base.get(name, ""))
    with appmod.app.app_context():
        db = appmod.get_db()
        cols = list(base)
        cur = db.execute("INSERT INTO resources (%s) VALUES (%s)"
                         % (", ".join(cols), ", ".join("?" * len(cols))),
                         [base[c] for c in cols])
        db.commit()
        return cur.lastrowid


SECRET = "999 Hidden Shelter Road"
add(name="Eden Winter Shelter", category="shelter",
    help_types="winter_shelter,emergency_shelter",
    hours="Daily 6:00pm-7:00am", phone="336-555-0101",
    season_status="2026-27 confirmed", temp_threshold="Opens below 32F",
    what_to_bring="Photo ID if you have it")
add(name="Eden Hot Meal", help_types="hot_meals", phone="336-555-0102")
add(name="Rockingham DV Hotline", category="domestic_violence",
    help_types="domestic_violence", address=SECRET,
    phone="336-555-0103", answers_24_7="yes", hours="24-hour hotline")
add(name="Rockingham Crisis Line", category="mental_health",
    help_types="crisis_suicide_help,mental_health",
    phone="336-555-0104", answers_24_7="yes", hours="24/7")
add(name="Eden Pet Pantry", category="other", help_types="pet_help",
    phone="336-555-0105")
add(name="Eden Eviction Help", category="other",
    help_types="eviction_prevention", phone="336-555-0106")
add(name="Eden Family Case Workers", category="other",
    help_types="family_support_case_management", phone="336-555-0107")
add(name="Eden Ride Line", category="transport",
    help_types="transportation", phone="336-555-0108")


class Feed:
    def nws_alerts(self, area):
        return {"status": "ok", "area": area, "alerts": [], "message": "",
                "official_url": "https://www.weather.gov/",
                "updated_label": "Fetched now."}

    def nws_tonight_low(self, lat, lon):
        return {"status": "ok", "place": "Eden", "message": "",
                "updated_label": "Fetched now.",
                "tonight": {"name": "Tonight", "low_f": 28,
                            "short_forecast": "Clear and cold",
                            "detailed_forecast": "Clear."}}


appmod._onscene_client = Feed()

# --- the situation set ---------------------------------------------------
check("100 situations", len(sitmod.SITUATIONS) == 100)
check("every asked-for situation exists", all(slug in sitmod.SITUATIONS
      for slug in (
          "evicted-today", "house-fire", "dv-fleeing-tonight",
          "pregnant-nowhere", "teen-runaway", "older-person-no-heat",
          "veteran-homeless", "disabled-wheelchair", "no-medicine",
          "living-in-car", "family-with-kids", "person-with-dog",
          "criminal-record", "intoxicated-tonight", "suicidal-adult",
          "overdose-survivor", "jail-release-nothing",
          "hospital-discharge-no-home", "stranded-traveler",
          "no-id-documents", "no-food-today", "utility-cut-off",
          "deposit-and-fees", "behind-on-rent",
          "benefits-denied-appeal",
          "guardianship-and-decisions", "kinship-caregiver",
          "aging-out-foster-care", "caregiver-breaking-point",
          "child-with-disability", "supervised-visitation",
          "medical-respite", "naloxone-and-supplies",
          "sober-living-fees", "glasses-and-vision",
          "car-broke-job-at-risk", "starting-a-job",
          "pet-safekeeping", "veteran-benefits",
          "belongings-storage",
          "no-water", "sexual-assault", "human-trafficking",
          "child-left-at-scene", "suicidal-teen",
          "mental-health-crisis", "detox-wanted-now",
          "couple-together", "lgbtq-youth", "senior-alone",
          "baby-supplies", "no-ride", "benefits-cut-no-income",
          "immigrant-refugee-family", "reentry-housing-denied",
          "school-kid-homeless", "pet-in-crisis", "dental-pain",
          "no-phone")))
fields = {"group", "title", "who", "summary", "first_types",
          "backup_types", "tomorrow_types", "tonight", "tomorrow",
          "notes"}
check("same structure and a real group for all",
      all(set(s) == fields and s["group"] in sitmod.SITUATION_GROUPS
          and s["tonight"] and s["tomorrow"]
          for s in sitmod.SITUATIONS.values()))
check("only real help-type codes, situations and rules",
      all(code in config.HELP_TYPES
          for s in sitmod.SITUATIONS.values()
          for key in ("first_types", "backup_types", "tomorrow_types")
          for code in s[key])
      and all(code in config.HELP_TYPES
              for rule in sitmod.KEYWORD_RULES for code in rule["types"])
      and all(slug in sitmod.SITUATIONS
              for rule in sitmod.KEYWORD_RULES for slug in rule["slugs"]))
text = " ".join(str(v) for s in sitmod.SITUATIONS.values()
                for v in s.values())
check("no invented phone numbers",
      not re.search(r"\d{3}[-. ]\d{3}[-. ]\d{4}|1[- ]800", text))
check("grouped page order covers all",
      [g for g, _ in sitmod.grouped_situations()]
      == sitmod.SITUATION_GROUPS
      and sum(len(x) for _, x in sitmod.grouped_situations()) == 100)
check("DV plans never show an address",
      all("address" in (sitmod.SITUATIONS[s]["notes"]
                        + " ".join(sitmod.SITUATIONS[s]["tonight"])).lower()
          for s in ("dv-fleeing-tonight", "dv-wont-go-to-shelter")))

# --- keyword matching: a fixed word list, not AI -------------------------
match = sitmod.match_situation_text
r = match("mom with two kids and a dog, evicted today, no car")
check("example words: kids, dog, evicted, ride",
      r["chips"] == ["evicted", "kids", "dog or pet",
                     "no car or ride needed"]
      and "family-with-kids" in r["slugs"]
      and "living-in-car" not in r["slugs"])
check("no car is a ride need, in a car is a home",
      match("no car")["chips"] == ["no car or ride needed"]
      and "living in a car" in match("sleeping in her car")["chips"])
check("negation turns words off",
      match("no kids, no dog, homeless")["chips"] == ["nowhere to sleep"]
      and match("does not have kids, no food")["chips"] == ["food"]
      and match("mental health crisis, not suicidal")["chips"]
      == ["mental health crisis"]
      and "kids" in match("no car, two kids")["chips"])
check("a couple of kids is not a couple",
      "couple together" not in match("a couple of kids hungry")["chips"]
      and "couple together"
      in match("married couple together")["chips"])
check("suicidal teen gets the teen plan",
      match("suicidal teen ran away")["slugs"][0] == "suicidal-teen"
      and "suicidal-adult" not in match("suicidal teen")["slugs"])
check("DV words, dialysis is not detox",
      "dv-fleeing-tonight"
      in match("woman fleeing abuse with a baby")["slugs"]
      and match("dialysis, no ride")["chips"]
      == ["no car or ride needed"])
check("Dec 19 audit words find the new plans",
      "deposit-and-fees"
      in match("need the security deposit by friday")["slugs"]
      and "naloxone-and-supplies"
      in match("where can the family get narcan")["slugs"]
      and "kinship-caregiver"
      in match("she is raising her grandkids now")["slugs"]
      and "car-broke-job-at-risk"
      in match("his car broke down before dialysis")["slugs"]
      and "guardianship-and-decisions"
      in match("family asking about guardianship")["slugs"])
check("unknown words match nothing, text is not returned",
      match("zzzz qqqq") == {"needs": [], "chips": [], "slugs": []}
      and "zebraunicorn" not in str(match("kids zebraunicorn")))

# --- pages ----------------------------------------------------------------
r = client.post("/tonight", data={"zip": "27288",
                                  "situation_text": "kids and a dog"})
check("describe box is behind the paid gate",
      r.status_code == 302 and b"Eden Pet" not in r.data)
client.post("/signup", data={"name": "Pro", "organization": "County",
                             "work_email": "pro@test.gov", "role": "Deputy",
                             "password": "pro-test-password"})
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved=1, paid=1")
    db.commit()
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})

body = client.get("/situations?zip=27288").get_data(as_text=True)
check("situations grouped, filter, describe link",
      all(g in body for g in sitmod.SITUATION_GROUPS)
      and "100 situations" in body and "data-situation-filter" in body
      and "Describe the situation in plain words" in body
      and "not AI" in body
      and all(s["title"] in body for s in sitmod.SITUATIONS.values()))
body = client.get("/situations/evicted-today?zip=27288"
                  ).get_data(as_text=True)
check("new situation pulls real listings",
      "Eden Eviction Help" in body and "does not replace 911" in body
      and "Printable handout" in body)

body = client.get("/tonight?zip=27288").get_data(as_text=True)
check("standard tonight plan unchanged",
      "1. Warm place" in body and "2. Hot meal or food" in body
      and "3. Crisis help" in body and "Eden Winter Shelter" in body
      and "Eden Hot Meal" in body and "We heard:" not in body)
check("describe box says keyword, not AI, no names, POST",
      "simple keyword matching" in body and "not AI" in body
      and "Do not type names" in body
      and "Nothing you type is stored or logged" in body
      and 'method="post"' in body)

body = client.post("/tonight", data={
    "zip": "27288",
    "situation_text": "mom with two kids and a dog, evicted today, "
                      "no car, bad tooth zebraunicorn"}
).get_data(as_text=True)
check("described plan: chips and matching situations",
      "We heard:" in body
      and all(c in body for c in ("evicted", "kids", "dog or pet",
                                  "no car or ride needed"))
      and "Family with kids" in body and "Evicted today" in body)
check("described plan: real listings per need, shelter and meal",
      all(x in body for x in (
          "Warm place / shelter tonight", "Eden Winter Shelter",
          "Eden Hot Meal", "Eden Eviction Help", "Eden Pet Pantry",
          "Eden Family Case Workers", "Eden Ride Line",
          "911 — danger", "988 — crisis", "211 — live specialist")))
check("honest gap for a need with nothing verified",
      "Dental care" in body
      and "No other verified listing for this need" in body
      and "not a live bed" in body)
check("typed words are not stored",
      "zebraunicorn" not in client.get(
          "/tonight?zip=27288").get_data(as_text=True))
with appmod.app.app_context():
    db = appmod.get_db()
    stored = " ".join(str(tuple(row)) for table in
                      ("resources", "professionals")
                      for row in db.execute("SELECT * FROM " + table))
check("typed words are in no table", "zebraunicorn" not in stored)

body = client.post("/tonight", data={
    "zip": "27288", "situation_text": "woman fleeing abuse with a baby"}
).get_data(as_text=True)
check("DV described plan: hotline first, no address, paper warning",
      "Rockingham DV Hotline" in body and SECRET not in body
      and "safe to carry" in body
      and body.find("Rockingham DV Hotline")
      < body.find("Eden Winter Shelter"))

body = client.post("/tonight", data={
    "zip": "27288", "situation_text": "zzzz qqqq"}).get_data(as_text=True)
check("no matches: honest note plus standard plan",
      "did not recognize a need" in body and "1. Warm place" in body
      and "Eden Winter Shelter" in body and "pick a situation" in body)

body = client.post("/tonight", data={
    "situation_text": "veteran in a wheelchair"}).get_data(as_text=True)
check("no place yet: chips shown, place asked for",
      "We heard:" in body and "veteran" in body
      and "add a place to see the real listings" in body)

body = client.post("/tonight", data={
    "zip": "27288",
    "situation_text": "kids <script>alert(1)</script>"}
).get_data(as_text=True)
check("typed words are escaped", "<script>alert(1)" not in body)

print("\n%d checks passed." % PASSED)
