"""Tests for the Safe spaces page (safe_spaces.py + /safe-spaces).

Run: python3 -m unittest test_safe_spaces -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import safe_spaces as sp


class Data(unittest.TestCase):
    def test_txt_4_help_uses_the_current_number(self):
        # The program's current official short code is 44357
        # (4HELP).  698377 is retired and must never appear.
        self.assertIn("44357", sp.SAFE_PLACE["text"])
        blob = " ".join(str(v) for v in sp.SAFE_PLACE.values())
        blob += " ".join(str(v) for z in sp.EXCHANGE_ZONES
                         for v in z.values())
        self.assertNotIn("698377", blob)

    def test_safe_place_facts(self):
        self.assertIn("under 18", sp.SAFE_PLACE["who"])
        self.assertIn("nationalsafeplace.org",
                      sp.SAFE_PLACE["url"])
        self.assertIn("2Chat", sp.SAFE_PLACE["text"])

    def test_zones_are_official_and_complete(self):
        self.assertEqual(sp.counts(), {"exchange_zones": 6})
        states = set()
        for z in sp.EXCHANGE_ZONES:
            with self.subTest(agency=z["agency"]):
                self.assertTrue(z["url"].startswith("https://"))
                self.assertTrue(z["url"].split("/")[2]
                                .endswith(".gov"), z["url"])
                for field in ("agency", "area", "where",
                              "details", "source"):
                    self.assertTrue(z[field].strip(), field)
                states.add(z["area"].split(",")[1].strip()
                           .split(" ")[0])
        # NC first, but VA is covered too.
        self.assertEqual(states, {"NC", "VA"})

    def test_recorded_is_not_called_watched(self):
        # Zones whose cameras are not actively monitored must
        # say so, the way the agency itself does.
        by_agency = {z["agency"]: z for z in sp.EXCHANGE_ZONES}
        self.assertIn("NOT watched",
                      by_agency["Town of Cary Police Department"
                                " — Swap Spot"]["details"])
        self.assertIn("NOT actively monitored",
                      by_agency["Prince William County Police"
                                " Department"]["details"])


TEST_DB = "/tmp/test_safe_spaces.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def setUpModule():
    client.post("/signup", data={
        "name": "Safe Spaces Test Worker",
        "organization": "Test County DSS",
        "work_email": "sp@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'sp@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "sp@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/safe-spaces")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_page_shows_all_three_kinds(self):
        r = client.get("/safe-spaces")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"National Safe Place", r.data)
        self.assertIn(b"44357", r.data)
        self.assertIn(b"Safe exchange zones", r.data)
        self.assertIn(b"Butner Public Safety", r.data)
        self.assertIn(b"Richmond City Sheriff", r.data)
        self.assertIn(b"the honest gap", r.data)

    def test_situation_pages_link_when_relevant(self):
        r = client.get("/situations/teen-runaway")
        self.assertIn(b"/safe-spaces", r.data)
        r = client.get("/situations/dv-fleeing-tonight")
        self.assertIn(b"/safe-spaces", r.data)
        r = client.get("/situations/no-insurance")
        self.assertNotIn(b"/safe-spaces", r.data)


if __name__ == "__main__":
    unittest.main()
