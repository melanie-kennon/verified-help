"""Tests for Rides pairing (rides.py + Getting there blocks).

Run: python3 -m unittest test_rides -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rides


class Data(unittest.TestCase):
    def test_blocks_complete(self):
        self.assertEqual(rides.STATES, ("NC", "VA"))
        for st in rides.STATES:
            b = rides.BLOCKS[st]
            self.assertTrue(b["title"].strip())
            self.assertTrue(b["lines"])
            self.assertTrue(b["url"].startswith("https://"))
            self.assertIn(".gov", b["url"])

    def test_nc_numbers_exact(self):
        blob = " ".join(rides.BLOCKS["NC"]["lines"])
        for num in ("833-498-2262", "855-397-3601",
                    "855-397-3602", "800-349-1855",
                    "855-759-9600", "855-397-3611",
                    "877-685-2415", "1-833-870-5500",
                    "1-877-201-3750"):
            self.assertIn(num, blob)
        self.assertIn("local Department of Social Services",
                      blob)
        self.assertIn("2 days", blob)
        # Vaya's number is NOT printed: state pages disagree.
        self.assertIn("state pages list more than one", blob)

    def test_va_numbers_exact(self):
        blob = " ".join(rides.BLOCKS["VA"]["lines"])
        self.assertIn("866-386-8331", blob)
        self.assertIn("1-800-643-2273", blob)
        self.assertIn("1-804-786-6145", blob)
        self.assertIn("five business days", blob)
        # No broker brand name: it changed in Oct 2026 and
        # state pages still disagree.
        self.assertNotIn("Modivcare", blob)
        self.assertNotIn("ModivCare", blob)
        self.assertNotIn("MTM", blob)


TEST_DB = "/tmp/test_rides.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()

FIX = {}


def setUpModule():
    client.post("/signup", data={
        "name": "Rides Test Worker",
        "organization": "Test County DSS",
        "work_email": "rd@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'rd@testcounty.gov'")
        db.commit()
        pub = appmod.public_where()
        FIX["nc"] = db.execute(
            "SELECT * FROM resources WHERE " + pub +
            " AND state = 'NC' LIMIT 1").fetchone()
        FIX["va"] = db.execute(
            "SELECT * FROM resources WHERE " + pub +
            " AND state = 'VA' LIMIT 1").fetchone()
    r = client.post("/login", data={
        "work_email": "rd@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_getting_there_on_search_results(self):
        r = client.get("/search?zip=27288")
        self.assertIn(b"Getting there", r.data)
        self.assertIn(b"833-498-2262", r.data)
        self.assertIn(b"Transportation listings near ZIP 27288",
                      r.data)

    def test_getting_there_on_smart_results(self):
        r = client.get("/smart?need=food+in+Eden+NC")
        self.assertIn(b"Getting there", r.data)

    def test_packet_prints_rides_for_picked_states(self):
        r = client.get("/packet?ids=%d" % FIX["nc"]["id"])
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Getting there", r.data)
        self.assertIn(b"833-498-2262", r.data)
        self.assertNotIn(b"866-386-8331", r.data)
        r = client.get("/packet?ids=%d" % FIX["va"]["id"])
        self.assertIn(b"866-386-8331", r.data)
        self.assertNotIn(b"833-498-2262", r.data)


if __name__ == "__main__":
    unittest.main()
