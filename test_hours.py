"""Tests for the Hours build (Dec 19, 2026): check-in deadlines
and after-hours rules on cards and the Tonight Packet.

Run: python3 test_hours.py
Fixtures only (the seed loader is stubbed, like test_indepth.py):
a shelter WITH a published check-in deadline and after-hours
rule, and a shelter with NO hours at all. The rule under test:
a listing shows exactly the hours its data holds -- a deadline
appears when the data has one, and a listing with no hours says
so plainly instead of inventing one.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_hours.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import indepth as idmod  # noqa: E402
import seed as seedmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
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
        "name": "Test", "category": "shelter",
        "description": "Test.", "phone": "336-555-0100",
        "website": "", "address": "100 Main St", "city": "Eden",
        "county": "Rockingham", "state": "NC", "zip": "27288",
        "hours": "", "verified_on": "2026-12-19",
        "last_checked": "2026-12-19", "status": "verified",
        "source": "test source", "is_national": 0,
        "hide_address": 0, "audience": "everyone",
        "help_types": "emergency_shelter", "languages": "",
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


with appmod.app.app_context():
    db = appmod.get_db()
    db.execute(
        "INSERT INTO professionals (name, organization, work_email,"
        " role, password_hash, approved, paid) VALUES"
        " ('Hours Tester', 'Test DSS', 'hrs@testcounty.gov',"
        " 'Social worker', 'x', 1, 1)")
    # Real password through the app's own hasher.
    from werkzeug.security import generate_password_hash
    db.execute("UPDATE professionals SET password_hash = ?"
               " WHERE work_email = 'hrs@testcounty.gov'",
               (generate_password_hash("pro-test-password"),))
    db.commit()

r = client.post("/login", data={
    "work_email": "hrs@testcounty.gov",
    "password": "pro-test-password"}, follow_redirects=True)
assert b"Find help near you" in r.data, "pro login failed"

deadline_id = add(
    name="Deadline Shelter Fixture",
    hours="Open nightly 6:00 PM - 7:00 AM",
    check_in_time="Be there by 7:00 PM",
    after_hours_access="After 7 PM, police escort required - call first",
    intake_hours="Intake 5:00 PM - 7:00 PM")
bare_id = add(name="No Hours Shelter Fixture")

results = client.get(
    "/search?location=27288&help_type=emergency_shelter"
).get_data(as_text=True)
check("card shows the check-in deadline as its own line",
      "Be in by:" in results and "Be there by 7:00 PM" in results)
check("card shows the after-hours rule",
      "police escort required - call first" in results)
check("card shows intake hours",
      "Intake hours:" in results
      and "Intake 5:00 PM - 7:00 PM" in results)
check("shelter with no hours says so, invents none",
      "Hours not published" in results
      and results.count("Be in by:") == 1)

packet = client.get("/packet?ids=%d" % deadline_id).get_data(
    as_text=True)
check("packet shows the deadline and the rule",
      "Be in by:" in packet and "Be there by 7:00 PM" in packet
      and "police escort required" in packet)
packet_bare = client.get("/packet?ids=%d" % bare_id).get_data(
    as_text=True)
check("packet for the no-hours shelter says call, no deadline",
      "Hours not published" in packet_bare
      and "Be in by:" not in packet_bare)

detail = client.get("/resource/%d" % deadline_id).get_data(
    as_text=True)
check("detail page carries the after-hours rule field",
      "police escort required - call first" in detail)

print()
print(PASSED, "checks passed")
