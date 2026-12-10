"""End-to-end test of the Turso path. Run with:
python3 test_turso_path.py

Points TURSO_DATABASE_URL at a throwaway local file and runs the
app through the real libsql client: home page, resource page,
search, the admin page saying Turso, and the daily checker. It
never touches the live Turso database or the real internet (the
website check is stubbed).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Seed counts are computed from the seed file so this suite stays
# green as the seed grows instead of hard-coding a number.
SEED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "seed_resources.json")
with open(SEED_PATH) as _seed_file:
    SEED_ENTRIES = json.load(_seed_file)
SEED_COUNT = len(SEED_ENTRIES)
SEED_DV = sum(1 for r in SEED_ENTRIES
              if r.get("category") == "domestic_violence")

TURSO_FILE = "/tmp/test_turso_path_help.db"
if os.path.exists(TURSO_FILE):
    os.remove(TURSO_FILE)
os.environ["TURSO_DATABASE_URL"] = TURSO_FILE
os.environ["TURSO_AUTH_TOKEN"] = "test-token"
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
os.environ.pop("ALLOW_DEMO_LOGINS", None)

import db as dbmod  # noqa: E402
import app as appmod  # noqa: E402
import check_resources  # noqa: E402

appmod.app.config["TESTING"] = True

client = appmod.app.test_client()

with appmod.app.app_context():
    appmod.init_db()

PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


check("app knows it is on Turso", dbmod.using_turso() is True)

# Logged-out visitors see only the landing page, even on Turso.
r = client.get("/")
check("landing page loads on Turso", r.status_code == 200)
check("landing page shows no resources on Turso",
      b"988 Suicide" not in r.data)

# Sign up a professional, approve it, mark it paid, log in —
# then the directory is visible, same as on SQLite.
r = client.post("/signup", data={
    "name": "Turso Worker", "organization": "Test County DSS",
    "work_email": "turso@testcounty.gov", "role": "Social worker",
    "password": "pro-test-password"}, follow_redirects=True)
check("sign-up works on Turso", b"Request sent" in r.data)
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1, paid = 1"
               " WHERE work_email = 'turso@testcounty.gov'")
    db.commit()
r = client.post("/login", data={
    "work_email": "turso@testcounty.gov",
    "password": "pro-test-password"}, follow_redirects=True)
check("approved professional logs in on Turso",
      b"Find help near you" in r.data)

r = client.get("/")
check("home loads on Turso", r.status_code == 200)
check("home shows 988 on Turso", b"988 Suicide" in r.data)
check("home shows national lifelines on Turso",
      r.data.count(b"Verified") >= 5)

r = client.get("/resource/3")
check("DV resource page loads on Turso", r.status_code == 200)
check("DV page shows the hotline", b"1-800-799-7233" in r.data)

r = client.get("/search?category=addiction")
check("search works on Turso", r.status_code == 200)
check("search finds SAMHSA on Turso", b"SAMHSA" in r.data)

r = client.get("/sitemap.xml")
check("sitemap loads on Turso", r.status_code == 200)
check("sitemap never lists resource pages on Turso",
      b"/resource/" not in r.data)

# Admin login with the owner password, on Turso.
r = client.post("/admin/login",
                data={"password": "owner-test-password"},
                follow_redirects=True)
check("owner login works on Turso", b"Admin" in r.data)
r = client.get("/admin")
check("admin page loads on Turso", r.status_code == 200)
check("admin page says Turso (live database)",
      b"Turso (live database)" in r.data)

# The data the app wrote is really in the file, read back through
# a plain libsql connection — so the app truly talked to Turso's
# client, not a hidden SQLite file.
import libsql  # noqa: E402

raw = libsql.connect(TURSO_FILE)
check("raw libsql sees all seeded resources",
      raw.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
      == SEED_COUNT)
check("raw libsql sees the DV hotline",
      raw.execute(
          "SELECT COUNT(*) FROM resources WHERE category = ?",
          ("domestic_violence",)).fetchone()[0] == SEED_DV)
raw.close()

# Daily checker runs against the same Turso file.
result = check_resources.run_check(fetch=lambda url: True)
check("daily check runs on Turso", result["checked"] == SEED_COUNT)
check("daily check flags nothing", result["flagged"] == 0)
raw = libsql.connect(TURSO_FILE)
check("raw libsql sees the check run",
      raw.execute("SELECT COUNT(*) FROM resource_checks").fetchone()[0]
      == 1)
raw.close()

# Fallback: with the env vars gone, the app uses local SQLite again.
os.environ.pop("TURSO_DATABASE_URL", None)
os.environ.pop("TURSO_AUTH_TOKEN", None)
os.environ.pop("ADMIN_PASSWORD", None)
check("env vars cleaned up", dbmod.using_turso() is False)
os.remove(TURSO_FILE)

print("\n%d checks passed." % PASSED)
