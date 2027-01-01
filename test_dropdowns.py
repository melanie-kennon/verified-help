"""Tests for place boxes and dropdowns (Melanie, Dec 10 + Dec 19).

Run with: python3 test_dropdowns.py

Throwaway fixtures. Dec 10 rule: where a real list exists, a
person sees an obvious dropdown. Dec 19, 2026 rule (Melanie's own
live review): the same place was asked three times on the home
page and twice on On Scene -- now each page asks for a place ONCE,
in one typed box with suggestions (the datalist), shared by every
tool on the page, and the county dropdown is gone as a duplicate
control. Single-purpose county filters that were never a second
place ask (benefits door, season calendar, admin phone checks)
keep their dropdowns. Old links with location_choice / county /
state parameters must keep working exactly as before.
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
check("home: ONE place ask -- the hero box, with the full "
      "suggestion list",
      'id="smart-location"' in home
      and 'value="Rockingham, NC"' in home
      and 'value="Rockingham, VA"' in home
      and 'value="Danville, VA"' in home
      and "Or choose a county" not in home
      and 'name="location_choice"' not in home
      and 'name="county"' not in home and 'name="city"' not in home)
check("home: every other tool shares the one place",
      # Dec 31, 2026: exactly 2 -- the visible box itself plus
      # the hidden field in the what-they-need grid form. It was
      # 4 once: the quick help form and the job picker form each
      # carried a hidden copy too, until quick help folded into
      # the grid and the job picker came off the home page. The
      # rule itself stands: one visible place box, every other
      # tool carries only the hidden shared copy.
      home.count("shared-place") == 2
      and "Uses the place in the box at the top of this page."
      in home)
check("home: typing lists for need and place",
      'id="place-list"' in home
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
    check("one typed place box, no duplicate dropdown on %s" % path,
          "Type a ZIP" in body and "Or choose a county" not in body
          and 'id="loc-state"' not in body)
body = client.get("/situations").get_data(as_text=True)
check("situation dropdown grouped, filter kept",
      "Choose a situation" in body and "data-situation-filter" in body)
r = client.get("/situations?go=person-with-dog&county=Rockingham&state=NC")
check("picked situation opens with the place",
      r.status_code == 302 and "person-with-dog" in r.headers["Location"])

for path, needle in (("/season-calendar", "Choose a county"),
                     ("/benefits", "Choose a county"),
                     ("/changes", "How far back"),
                     ("/border", "Type a ZIP"),
                     ("/questions", "Choose a kind of help")):
    check("dropdown on %s" % path,
          needle in client.get(path).get_data(as_text=True))
check("border: one typed place box, no county dropdown",
      "Or choose a county" not in client.get(
          "/border").get_data(as_text=True))
check("border by typed place, no ZIP needed",
      "Eden Food Pantry" in client.get(
          "/border?location=Rockingham,%20NC").get_data(as_text=True))
check("border by typed ZIP in the one box",
      "Eden Food Pantry" in client.get(
          "/border?location=27288").get_data(as_text=True))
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
