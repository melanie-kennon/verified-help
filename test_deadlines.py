"""Tests for the deadline calendar (deadlines.py + /deadlines).

Run: python3 -m unittest test_deadlines -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import deadlines as dl


class Data(unittest.TestCase):
    def test_counts_and_order(self):
        self.assertEqual(dl.counts(), {"dated": 10, "rhythms": 4})
        sorts = [d["sort"] for d in dl.DATED]
        self.assertEqual(sorts, sorted(sorts))

    def test_dated_items_are_sourced(self):
        for d in dl.DATED:
            with self.subTest(item=d["title"]):
                for field in ("when", "title", "detail",
                              "source"):
                    self.assertTrue(d[field].strip(), field)

    def test_key_dates(self):
        by_title = {d["title"]: d for d in dl.DATED}
        self.assertIn("January 15, 2027", str(by_title[
            "HealthCare.gov open enrollment ends "
            "(North Carolina)"]["when"]))
        self.assertIn("January 29, 2027", str(by_title[
            "Virginia Marketplace open enrollment ends"
            ]["when"]))
        self.assertIn("March 19, 2027", str(by_title[
            "Federal funding date — a watch, not a cutoff"
            ]["when"]))
        self.assertIn("June 30, 2027", str(by_title[
            "Medicaid work-rule grace period ends (NC and VA)"
            ]["when"]))
        # Virginia delayed its work rule to March 1, 2027
        # (VDSS, Dec 21, 2026); NC still starts January 1.
        va = by_title["Medicaid work rule starts (Virginia)"]
        self.assertIn("March 1, 2027", str(va["when"]))
        self.assertIn("delayed", va["detail"])
        self.assertIn("January 1", va["detail"])
        self.assertIn("CommonHelp", va["detail"])
        jan = by_title["Medicaid changes start (NC and VA)"]
        self.assertNotIn("work rule and 6-month renewals "
                         "begin", jan["detail"])

    def test_rhythms_never_fake_a_universal_date(self):
        blob = " ".join(r["title"] + " " + r["detail"]
                        for r in dl.RHYTHMS)
        self.assertIn("no single due day", blob)
        self.assertIn("own schedule", blob)
        medicaid = [r for r in dl.RHYTHMS
                    if r["title"].startswith("Medicaid")][0]
        self.assertIn("every 6 months", medicaid["detail"])
        self.assertIn("notice", medicaid["detail"])


TEST_DB = "/tmp/test_deadlines.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def setUpModule():
    client.post("/signup", data={
        "name": "Deadlines Test Worker",
        "organization": "Test County DSS",
        "work_email": "dl@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'dl@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "dl@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/deadlines")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_page_shows_dates_and_rhythms(self):
        r = client.get("/deadlines")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"What's due", r.data)
        self.assertIn(b"January 15, 2027", r.data)
        self.assertIn(b"March 19, 2027", r.data)
        self.assertIn(b"Rhythms", r.data)
        self.assertIn(b"SNAP recertification", r.data)


if __name__ == "__main__":
    unittest.main()
