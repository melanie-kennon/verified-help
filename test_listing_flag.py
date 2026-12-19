"""Tests for one-tap listing flags (Part 9).

Run: python3 -m unittest test_listing_flag -v
Uses a throwaway database seeded the same way test_app.py
seeds.  Never touches the live site.

The rules under test, from the Dec 13, 2026 lesson: flagging
marks a listing 'flagged' (visible, with a re-check badge)
and stores a report for the owner -- it never hides the
listing, and only the owner can remove or un-flag it.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_listing_flag.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)
os.environ["ADMIN_PASSWORD"] = "owner-test-password"

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()
admin = appmod.app.test_client()

FIX = {}


def _status(db, rid):
    return db.execute("SELECT status FROM resources WHERE id = ?",
                      (rid,)).fetchone()[0]


def setUpModule():
    client.post("/signup", data={
        "name": "Flag Test Worker",
        "organization": "Test County DSS",
        "work_email": "fl@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'fl@testcounty.gov'")
        db.commit()
        FIX["r"] = db.execute(
            "SELECT * FROM resources WHERE "
            + appmod.public_where()
            + " AND status = 'verified' AND phone != ''"
            " LIMIT 1").fetchone()
    r = client.post("/login", data={
        "work_email": "fl@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"
    r = admin.post("/admin/login",
                   data={"password": "owner-test-password"},
                   follow_redirects=True)
    assert r.status_code == 200, "admin login failed"


class Flag(unittest.TestCase):
    def test_card_offers_one_tap_flag(self):
        r = client.get("/search?zip=27288")
        self.assertIn(b"Flag a problem", r.data)
        self.assertIn(b"Dead or wrong number", r.data)

    def test_flag_marks_flagged_but_stays_listed(self):
        rid = FIX["r"]["id"]
        r = client.post("/resource/%d/flag" % rid,
                        data={"reason": "wrong_phone"},
                        follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        with appmod.app.app_context():
            db = appmod.get_db()
            self.assertEqual(_status(db, rid), "flagged")
            rep = db.execute(
                "SELECT * FROM reports WHERE resource_id = ?"
                " ORDER BY id DESC", (rid,)).fetchone()
            self.assertIsNotNone(rep)
            self.assertEqual(rep["reason"], "wrong_phone")
            self.assertEqual(rep["handled"], 0)
        # Still public, now carrying the re-check badge.
        r = client.get("/resource/%d" % rid)
        self.assertEqual(r.status_code, 200)
        r = client.get("/search?q=" + FIX["r"]["name"].split()[0])
        self.assertIn(FIX["r"]["name"].encode(), r.data)

    def test_flag_needs_a_reason_and_login(self):
        rid = FIX["r"]["id"]
        r = client.post("/resource/%d/flag" % rid, data={},
                        follow_redirects=True)
        self.assertIn(b"Pick what is wrong", r.data)
        anon = appmod.app.test_client()
        r = anon.post("/resource/%d/flag" % rid,
                      data={"reason": "closed"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_full_report_also_flags(self):
        with appmod.app.app_context():
            db = appmod.get_db()
            row = db.execute(
                "SELECT * FROM resources WHERE status = 'verified'"
                " AND id != ? LIMIT 1", (FIX["r"]["id"],)).fetchone()
        rid = row["id"]
        r = client.post("/resource/%d/report" % rid,
                        data={"reason": "closed", "note": ""},
                        follow_redirects=True)
        self.assertIn(b"Re-check pending", r.data)
        with appmod.app.app_context():
            self.assertEqual(_status(appmod.get_db(), rid),
                             "flagged")

    def test_admin_sees_flag_and_can_clear_it(self):
        rid = FIX["r"]["id"]
        client.post("/resource/%d/flag" % rid,
                    data={"reason": "closed"})
        r = admin.get("/admin")
        self.assertIn(b"Flagged", r.data)
        self.assertIn(b"Checked", r.data)
        r = admin.post("/admin/resource/%d/unflag" % rid,
                       follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        with appmod.app.app_context():
            self.assertEqual(_status(appmod.get_db(), rid),
                             "verified")

    def test_removed_listing_cannot_be_flagged(self):
        with appmod.app.app_context():
            db = appmod.get_db()
            row = db.execute(
                "SELECT * FROM resources WHERE status = 'verified'"
                " LIMIT 1").fetchone()
            db.execute("UPDATE resources SET status = 'removed'"
                       " WHERE id = ?", (row["id"],))
            db.commit()
        r = client.post("/resource/%d/flag" % row["id"],
                        data={"reason": "closed"})
        self.assertEqual(r.status_code, 404)


if __name__ == "__main__":
    unittest.main()
