"""Tests for the Claim-it money page (claim_it.py + /claim-it).

Run: python3 -m unittest test_claim_it -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import claim_it as ci


class Data(unittest.TestCase):
    def test_items_complete(self):
        self.assertEqual(ci.counts(), {"items": 6})
        for it in ci.ITEMS:
            with self.subTest(item=it["id"]):
                for field in ("title", "who", "what", "url",
                              "source"):
                    self.assertTrue(it[field].strip(), field)
                self.assertTrue(it["url"].startswith("https://"))
                self.assertTrue(it["steps"])
                self.assertIn("checked Dec 19, 2026", it["source"])

    def test_key_figures_are_exact(self):
        by_id = {it["id"]: it for it in ci.ITEMS}
        blob = {k: " ".join([v["title"], v["who"], v["what"]]
                            + v["steps"])
                for k, v in by_id.items()}
        self.assertIn("Form 4547", blob["trump-accounts"])
        self.assertIn("NOT automatic", blob["trump-accounts"])
        self.assertIn("2025", blob["trump-accounts"])
        self.assertIn("2028", blob["trump-accounts"])
        self.assertIn("July 4, 2026", blob["trump-accounts"])
        self.assertIn("50%", blob["savers-match"])
        self.assertIn("$1,000", blob["savers-match"])
        self.assertIn("8880-A", blob["savers-match"])
        self.assertIn("138%", blob["va-premium-savings"])
        self.assertIn("250%", blob["va-premium-savings"])
        self.assertIn("70%", blob["va-premium-savings"])
        self.assertIn("January 29, 2027",
                      blob["va-premium-savings"])
        # NC honesty: no NC equivalent exists.
        self.assertIn("North Carolina has no program",
                      blob["va-premium-savings"])
        self.assertIn("3.6%", blob["cola-2027"])
        self.assertIn("$1,029", blob["cola-2027"])
        self.assertIn("$1,544", blob["cola-2027"])
        self.assertIn("December 31, 2026", blob["cola-2027"])
        self.assertIn("$2,200", blob["credits-2026-return"])
        self.assertIn("$1,700", blob["credits-2026-return"])
        self.assertIn("$8,231", blob["credits-2026-return"])
        self.assertIn("mid-February",
                      blob["credits-2026-return"])
        self.assertIn("$25,000", blob["deductions-2026-return"])
        self.assertIn("$12,500", blob["deductions-2026-return"])
        self.assertIn("50%", blob["deductions-2026-return"])

    def test_no_promises(self):
        text = " ".join(str(v) for it in ci.ITEMS
                        for v in ([it["title"], it["who"],
                                   it["what"]] + it["steps"])
                        ).lower()
        for promise in ("you will get", "guaranteed",
                        "you qualify for $", "will be paid $"):
            self.assertNotIn(promise, text)


TEST_DB = "/tmp/test_claim_it.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def setUpModule():
    client.post("/signup", data={
        "name": "Claim It Test Worker",
        "organization": "Test County DSS",
        "work_email": "ci@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'ci@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "ci@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/claim-it")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_page_shows_all_items(self):
        r = client.get("/claim-it")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Claim-it money", r.data)
        self.assertIn(b"Trump Accounts", r.data)
        self.assertIn(b"Saver&#39;s Match", r.data)
        self.assertIn(b"Virginia Premium Savings", r.data)
        self.assertIn(b"Who should check this", r.data)

    def test_money_situations_link_to_it(self):
        r = client.get("/situations/lost-job-no-money")
        self.assertIn(b"/claim-it", r.data)
        r = client.get("/situations/no-insurance")
        self.assertNotIn(b"/claim-it", r.data)


if __name__ == "__main__":
    unittest.main()
