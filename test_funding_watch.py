"""Tests for the Funding watch page (funding_watch.py).

Run: python3 -m unittest test_funding_watch -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import funding_watch as fw


class Data(unittest.TestCase):
    def test_facts(self):
        self.assertEqual(fw.DATE, "March 19, 2027")
        self.assertEqual(len(fw.PROGRAMS), 5)
        blob = " ".join(p["text"] for p in fw.POINTS)
        for fact in ("H.R.1520", "December 12, 2026",
                     "March 19, 2027", "September 30, 2027"):
            self.assertIn(fact, blob)
        self.assertTrue(fw.URL.startswith("https://"))
        self.assertIn("whitehouse.gov", fw.URL)

    def test_it_is_a_watch_not_a_closure_notice(self):
        blob = " ".join(p["text"] for p in fw.POINTS)
        self.assertIn("do NOT end automatically", blob)
        self.assertIn("not a closure", fw.__doc__.lower())
        # Nothing may tell a client benefits are cut off.
        for scare in ("benefits end on", "will be cut off",
                      "programs close on March 19",
                      "last day of benefits"):
            self.assertNotIn(scare, blob)


TEST_DB = "/tmp/test_funding_watch.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def setUpModule():
    client.post("/signup", data={
        "name": "Funding Watch Test Worker",
        "organization": "Test County DSS",
        "work_email": "fw@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'fw@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "fw@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/funding-watch")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_page_is_dated_and_clear(self):
        r = client.get("/funding-watch")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Funding watch", r.data)
        self.assertIn(b"March 19, 2027", r.data)
        self.assertIn(b"not a closure notice", r.data)
        self.assertIn(b"SNAP", r.data)
        self.assertIn(b"LIHEAP", r.data)


if __name__ == "__main__":
    unittest.main()
