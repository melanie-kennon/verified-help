"""Route tests for 'Tell us what you need' (/smart).

Run: python3 -m unittest test_smart_search_routes -v
Uses a throwaway database file, seeded the same way test_app.py
seeds, plus a handful of listings in a made-up city so nothing
depends on real seed rows.  Never touches the live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_smart_search.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()


def add_resource(**fields):
    with appmod.app.app_context():
        db = appmod.get_db()
        base = {
            "name": "Test Resource", "category": "food",
            "description": "Test description.", "phone": "336-555-0100",
            "website": "", "address": "", "city": "Smartville",
            "county": "Smart", "state": "NC", "zip": "27999",
            "hours": "Mon-Fri 9-5", "verified_on": "2026-12-09",
            "last_checked": "2026-12-09", "status": "verified",
            "source": "test", "is_national": 0, "hide_address": 0,
            "help_types": "",
        }
        base.update(fields)
        cols = ["name", "category", "description", "phone", "website",
                "address", "city", "county", "state", "zip", "hours",
                "verified_on", "last_checked", "status", "source",
                "is_national", "hide_address", "help_types"]
        cur = db.execute(
            "INSERT INTO resources (%s) VALUES (%s)" % (
                ", ".join(cols), ", ".join("?" * len(cols))),
            [base[k] for k in cols])
        db.commit()
        return cur.lastrowid


def setUpModule():
    add_resource(name="Smartville Community Pantry",
                 category="food",
                 help_types="food_pantry_groceries")
    add_resource(name="Smartville Night Shelter",
                 category="shelter",
                 help_types="emergency_shelter")
    add_resource(name="Smartville Safe House",
                 category="domestic_violence",
                 help_types="domestic_violence",
                 address="123 Secret Lane", hide_address=1,
                 phone="800-555-0119")
    # A second made-up place in West Virginia, whose seed has
    # only two listings and no diapers help at all: the one
    # place a group can be honestly empty even after widening.
    add_resource(name="Smart Falls Food Bank", category="food",
                 help_types="food_pantry_groceries",
                 city="Smart Falls", county="Smart", state="WV",
                 zip="25999")
    client.post("/signup", data={
        "name": "Smart Test Worker", "organization": "Smart County DSS",
        "work_email": "smart@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'smart@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "smart@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Gate(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/smart?need=food+in+Smartville")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_home_shows_the_smart_hero(self):
        r = client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Tell us what you need", r.data)
        self.assertIn(b"Shelter for a family in Rockingham County",
                      r.data)


class GroupedResults(unittest.TestCase):
    def test_one_need_grouped_and_labelled(self):
        r = client.get("/smart?need=Food+tonight+in+Smartville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"You said", r.data)
        self.assertIn(b"Food Pantry / Groceries", r.data)
        self.assertIn(b"Smartville Community Pantry", r.data)
        self.assertIn(b"Tonight / urgent first", r.data)

    def test_urgent_group_comes_first(self):
        r = client.get(
            "/smart?need=food+and+shelter+tonight+in+Smartville")
        self.assertEqual(r.status_code, 200)
        shelter = r.data.find(b"Smartville Night Shelter")
        pantry = r.data.find(b"Smartville Community Pantry")
        self.assertTrue(0 <= shelter < pantry,
                        "shelter group must render before food")

    def test_zip_in_sentence(self):
        r = client.get("/smart?need=food+near+27999")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"ZIP 27999", r.data)
        self.assertIn(b"Smartville Community Pantry", r.data)

    def test_group_widens_to_state_before_giving_up(self):
        # Smartville itself has no diapers listing, but North
        # Carolina does: the group must say so plainly and show
        # the state listings instead of pretending there are none.
        r = client.get("/smart?need=diapers+in+Smartville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"yet \xe2\x80\x94 showing North Carolina "
                      b"listings", r.data)

    def test_empty_group_is_honest(self):
        # No diapers help in Smart Falls, and none in West
        # Virginia's seed either: an honest empty group.
        r = client.get("/smart?need=diapers+in+Smart+Falls")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"No verified Diapers / Baby Supplies found",
                      r.data)
        self.assertIn(b"Call 211", r.data)
        self.assertIn(b"does not mean no help exists", r.data)

    def test_dv_address_never_shown(self):
        r = client.get(
            "/smart?need=domestic+violence+help+in+Smartville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Smartville Safe House", r.data)
        self.assertNotIn(b"123 Secret Lane", r.data)

    def test_unparsable_sentence_falls_back_to_search(self):
        r = client.get("/smart?need=asdf+qwer")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/search", r.headers["Location"])

    def test_no_input_goes_home_to_the_hero(self):
        r = client.get("/smart")
        self.assertEqual(r.status_code, 302)
        self.assertIn("#smart", r.headers["Location"])


if __name__ == "__main__":
    unittest.main()
