"""Tests for the Tonight Packet (/packet + result-page picks).

Run: python3 -m unittest test_tonight_packet -v
Uses a throwaway database seeded the same way test_app.py
seeds.  Never touches the live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_tonight_packet.db"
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
        "name": "Packet Test Worker",
        "organization": "Test County DSS",
        "work_email": "pk@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'pk@testcounty.gov'")
        db.commit()
        pub = appmod.public_where()
        FIX["plain"] = db.execute(
            "SELECT * FROM resources WHERE " + pub +
            " AND category != 'domestic_violence' AND phone != ''"
            " AND address != '' LIMIT 1").fetchone()
        FIX["dv"] = db.execute(
            "SELECT * FROM resources WHERE " + pub +
            " AND category = 'domestic_violence'"
            " AND address != '' LIMIT 1").fetchone()
        # A far-away ZIP is a true gap for this NC/VA
        # directory: confirm the recomputed line is non-empty
        # so the gap test below exercises the real thing.
        line = appmod._packet_gap_line(
            db, "emergency_shelter", "10001")
        FIX["gap"] = (("emergency_shelter", "10001", line)
                       if line else None)
    r = client.post("/login", data={
        "work_email": "pk@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Packet(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/packet?ids=%d" % FIX["plain"]["id"])
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_empty_packet_redirects_to_search(self):
        r = client.get("/packet")
        self.assertEqual(r.status_code, 302)
        self.assertIn("#smart", r.headers["Location"])

    def test_packet_prints_the_picked_listing(self):
        r = client.get("/packet?ids=%d" % FIX["plain"]["id"])
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Tonight packet", r.data)
        self.assertIn(FIX["plain"]["name"].encode(), r.data)
        self.assertIn(FIX["plain"]["phone"].encode(), r.data)
        self.assertIn(b"What to say when you call", r.data)
        self.assertIn(b"window.print()", r.data)
        # The notes box is browser-only.
        self.assertIn(b"never saved, never sent", r.data)

    def test_dv_address_never_prints(self):
        dv = FIX["dv"]
        self.assertTrue(dv["address"].strip())
        r = client.get("/packet?ids=%d" % dv["id"])
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(dv["address"].encode(), r.data)
        self.assertIn(b"No street address is printed", r.data)

    def test_gap_line_is_honest(self):
        # The (need, ZIP) pair found in setUpModule is a true
        # gap: the printed line must say there is no verified
        # option near the ZIP and either name the nearest
        # verified one or point to 211.
        self.assertIsNotNone(FIX["gap"])
        code, zc, line = FIX["gap"]
        r = client.get("/packet?gaps=%s:%s" % (code, zc))
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Needs with no verified option nearby",
                      r.data)
        self.assertTrue(b"Nearest verified" in r.data
                        or b"Call 211" in r.data)

    def test_bad_ids_are_ignored_not_errors(self):
        r = client.get("/packet?ids=abc,999999999")
        self.assertEqual(r.status_code, 302)

    def test_picks_offered_on_results_pages(self):
        r = client.get("/search?zip=27288")
        self.assertIn(b"packet-pick", r.data)
        self.assertIn(b"packetBar", r.data)
        r = client.get(
            "/smart?need=food+and+shelter+in+Eden+NC")
        self.assertIn(b"packet-pick", r.data)


if __name__ == "__main__":
    unittest.main()
