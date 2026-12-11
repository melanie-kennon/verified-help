"""Tests for visible dropdowns on every list box (Melanie, Dec 10).

Run with: python3 test_dropdowns.py

Throwaway fixtures. The rule: where a real list exists, a person
sees an obvious dropdown with a down arrow and can pick from the
full list without knowing to click inside a typing box -- and
typing a ZIP, city, or county still works exactly as before.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = "/tmp/test_va_dropdowns_%d.db" % os.getpid()
for _s in ("", "-wal", "-shm"):
    if os.path.exists(DB + _s):
        os.remove(DB + _s)
import app as appmod  # noqa: E402
import indepth as idmod  # noqa: E402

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
        db.execute("INSERT INTO resources (%s) VALUES (%s)"
                   % (", ".join(cols), ", ".join("?" * len(cols))),
                   [base[c] for c in cols])
        db.commit()


add(name="Eden Food Pantry", help_types="food_pantry_groceries")
add(name="Danville Shelter", category="shelter", city="Danville",
    county="Danville", state="VA", zip="24540",
    help_types="emergency_shelter")
add(name="Reidsville DV Hotline", category="domestic_violence",
    city="Secretville", phone="336-555-0103", hide_address=1,
    help_types="domestic_violence")
add(name="Rockingham VA Pantry", city="Harrisonburg",
    county="Rockingham", state="VA", zip="22801")

# Public pages get no directory place lists.
body = client.get("/provider-correction").get_data(as_text=True)
check("public correction: state dropdown, no place list",
      "Choose a state" in body and "Rockingham" not in body
      and "Eden" not in body)
body = client.get("/signup").get_data(as_text=True)
check("signup role dropdown plus typing",
      "Choose your role" in body and "Dispatcher" in body
      and 'name="role"' in body)
client.post("/signup", data={"name": "Pro", "organization": "County",
                             "work_email": "pro@test.gov",
                             "role": "", "role_choice": "Dispatcher",
                             "password": "pro-test-password"})
with appmod.app.app_context():
    db = appmod.get_db()
    role = db.execute("SELECT role FROM professionals").fetchone()[0]
    db.execute("UPDATE professionals SET approved=1, paid=1")
    db.commit()
check("picked role saved with no typing", role == "Dispatcher")
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})

home = client.get("/").get_data(as_text=True)
check("home: visible county dropdowns, full covered list",
      home.count("Choose a county") >= 3
      and 'value="Rockingham, NC"' in home
      and 'value="Rockingham, VA"' in home
      and 'value="Danville, VA"' in home
      and "<optgroup" in home)
check("home: city dropdown and typing lists",
      "Choose a city" in home and 'id="place-list"' in home
      and 'value="Eden, NC"' in home and 'list="place-list"' in home
      and 'list="help-list"' in home)
check("DV city never in a picker", "Secretville" not in home)
check("place list printed once", home.count('id="place-list"') == 1)
check("big tap targets, no iPhone zoom",
      "min-height: 48px" in home and "font-size: 16px" in home)

for path in ("/tonight", "/right-now", "/situations",
             "/situations/person-with-dog", "/on-scene", "/modes/patrol"):
    r = client.get(path)
    if r.status_code == 404:
        continue
    body = r.get_data(as_text=True)
    check("county dropdown on %s" % path,
          "Choose a county" in body and "Type a ZIP" in body)
body = client.get("/situations").get_data(as_text=True)
check("situation dropdown grouped, filter kept",
      "Choose a situation" in body and "data-situation-filter" in body)
r = client.get("/situations?go=person-with-dog&county=Rockingham&state=NC")
check("picked situation opens with the place",
      r.status_code == 302 and "person-with-dog" in r.headers["Location"])

for path, needle in (("/season-calendar", "Choose a county"),
                     ("/benefits", "Choose a county"),
                     ("/changes", "How far back"),
                     ("/border", "Choose a county"),
                     ("/questions", "Choose a kind of help")):
    check("dropdown on %s" % path,
          needle in client.get(path).get_data(as_text=True))
check("changes days is a dropdown",
      'value="365"' in client.get("/changes").get_data(as_text=True))

# Typing still works, ZIP first.
for path in ("/search?location=27288", "/search?location=Eden",
             "/search?location=Rockingham",
             "/search?location_choice=Rockingham,%20NC",
             "/search?county=Rockingham&state=NC",
             "/search?city=Eden&state=NC"):
    check("search still works %s" % path,
          "Eden Food Pantry" in client.get(path).get_data(as_text=True))
check("picked place wins over an old typed box",
      "Danville Shelter" in client.get(
          "/search?location=27288&location_choice=Danville,%20VA"
          ).get_data(as_text=True))
check("tonight by picked county",
      "Rockingham" in client.get(
          "/tonight?location_choice=Rockingham,%20NC"
          ).get_data(as_text=True))
check("border by picked county, no ZIP needed",
      "Eden Food Pantry" in client.get(
          "/border?location_choice=Rockingham,%20NC"
          ).get_data(as_text=True))
check("border ZIP still works",
      client.get("/border?zip=27288").status_code == 200)

admin = appmod.app.test_client()
admin.post("/admin/login", data={"password": "owner-test-password"})
check("admin phone queue dropdowns",
      "Choose a county" in admin.get(
          "/admin/phone-checks").get_data(as_text=True))
check("admin candidate category and state dropdowns",
      "candidate-category" in admin.get("/admin").get_data(as_text=True))

print("\n%d checks passed" % PASSED)
