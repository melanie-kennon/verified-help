"""Official forms + step by step. No network, no seed."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import official_forms as o
import situations
import upgrades as u


class DataTests(unittest.TestCase):
    def test_counts_and_mappings(self):
        self.assertEqual(o.counts(), {"records": 118, "official": 79,
                                      "gaps": 39, "playbooks": 22})
        self.assertEqual({f["area"] for f in o.FORMS},
                         set(o.AREA_GROUPS))
        for f in o.FORMS:
            self.assertTrue(set(f["situations"])
                            <= set(situations.SITUATIONS))
            self.assertTrue(set(f["professions"]) <= set(u.MODES))
            # Original library checked 2026-12-16; the Dec 19, 2026
            # job-categories additions were checked 2026-12-19.
            self.assertIn(f["checked"], ("2026-12-16", "2026-12-19"))
            if f["official_url"]:
                self.assertTrue(f["official_url"].startswith("http"))
        for p in o.playbooks():
            self.assertEqual(len(p["steps"]), 8, p["slug"])
            self.assertTrue(o.forms_for_playbook(p["slug"]), p["slug"])
            text = " ".join(i for s in p["steps"] for i in s["items"])
            self.assertNotIn("[official form link", text)

    def test_no_dv_address_or_client_promise(self):
        dv = o.forms_for_playbook("domestic-violence")
        text = " ".join(str(v) for f in dv for v in f.values())
        self.assertIsNone(re.search(
            r"\b\d{2,5} [A-Z][a-z]+ (St|Street|Ave|Avenue|Rd|Road|"
            r"Dr|Drive|Blvd)\b", text))
        self.assertIn("never write", o.DISCLAIMER.lower())
        self.assertIn("nothing here promises", o.DISCLAIMER.lower())

    def test_medicaid_work_rules_guide(self):
        # Added Dec 19, 2026 from official CMS / NC DHHS / VA DMAS
        # pages only. Facts, not promises: the guide must state the
        # federal standard and both states' start and grace dates,
        # and must never promise an exemption or eligibility.
        p = o.playbook_by_slug("medicaid-work-rules")
        self.assertIsNotNone(p)
        text = " ".join(i for s in p["steps"] for i in s["items"])
        for fact in ("80 hours", "$580", "January 1, 2027",
                     "March 1, 2027", "December 21, 2026",
                     "June 30, 2027", "North Carolina", "Virginia",
                     "Public Law 119-21", "30 days"):
            self.assertIn(fact, text)
        self.assertIn("never promise one", text)
        self.assertIn("medicaid.nc.gov/changes", text)
        self.assertIn("1-855-242-8282", text)
        self.assertTrue(o.forms_for_playbook("medicaid-work-rules"))
        self.assertIn(p, o.playbooks_for_situation("no-insurance"))

    def test_medicaid_renewals_guide(self):
        # Added Dec 19, 2026 from CMS SMD 26-001 and the NC DHHS
        # changes flyer. The guide must state the 6-month
        # renewal, the shorter back-coverage, and -- in plain
        # words -- that the work-rule grace period does NOT
        # cover renewals.
        p = o.playbook_by_slug("medicaid-renewals")
        self.assertIsNotNone(p)
        text = " ".join(i for s in p["steps"] for i in s["items"])
        for fact in ("every 6 months", "January 1, 2027",
                     "SMD 26-001", "71107", "71112",
                     "1 month", "2 months", "90-day",
                     "June 30, 2027", "does NOT cover renewals",
                     "medicaid.nc.gov/changes", "1-855-242-8282"):
            self.assertIn(fact, text)
        self.assertIn("never promise one", text)
        self.assertTrue(o.forms_for_playbook("medicaid-renewals"))
        self.assertIn(p, o.playbooks_for_situation("no-insurance"))

    def test_shelter_honest_gap(self):
        forms = o.forms_for_playbook("nowhere-to-sleep-tonight")
        self.assertTrue(any(not f["official_form_exists"]
                            for f in forms))


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = "/tmp/test_va_forms_%d.db" % os.getpid()
        for suffix in ("", "-wal", "-shm"):
            if os.path.exists(cls.db + suffix):
                os.remove(cls.db + suffix)
        import app as appmod
        cls.appmod = appmod
        appmod.DB_PATH = cls.db
        appmod.app.config["TESTING"] = True
        appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
        cls.client = appmod.app.test_client()

    def test_gated_then_pages(self):
        c = self.client
        for path in ("/forms", "/forms/no-food-snap",
                     "/forms/no-food-snap/worksheet"):
            r = c.get(path)
            self.assertEqual(r.status_code, 302, path)
            self.assertIn("/login", r.headers["Location"])
        c.post("/signup", data={
            "name": "Pro", "organization": "County",
            "work_email": "forms@test.gov", "role": "Advocate",
            "password": "pro-test-password"})
        with self.appmod.app.app_context():
            db = self.appmod.get_db()
            db.execute("UPDATE professionals SET approved=1,paid=1")
            db.commit()
        c.post("/login", data={"work_email": "forms@test.gov",
                               "password": "pro-test-password"})

        body = c.get("/forms").get_data(as_text=True)
        self.assertIn("Forms &amp; step by step", body)
        self.assertIn("79 official", body)
        for p in o.playbooks():
            self.assertIn("/forms/" + p["slug"], body)
            r = c.get("/forms/" + p["slug"])
            page = r.get_data(as_text=True)
            self.assertEqual(r.status_code, 200, p["slug"])
            for heading in ("Safety first", "Who to call first",
                            "Exact questions to ask out loud",
                            "Documents to gather", "What happens next",
                            "If closed, full, denied, or no answer",
                            "What never to do",
                            "Official forms for this situation",
                            "Checked 2026-12-16"):
                self.assertIn(heading, page, (p["slug"], heading))
            w = c.get("/forms/%s/worksheet" % p["slug"]
                      ).get_data(as_text=True)
            self.assertIn("Blank paper only", w)
            self.assertIn("write-line", w)
            self.assertNotIn("<form", w.lower(), p["slug"])
            self.assertNotIn("<input", w.lower(), p["slug"])
        self.assertIn("font-size: 1.35rem", c.get(
            "/forms/no-food-snap/worksheet?large=1"
        ).get_data(as_text=True))
        self.assertEqual(c.post("/forms/no-food-snap/worksheet",
                                data={"x": "y"}).status_code, 405)
        self.assertEqual(c.get("/forms/spaceship").status_code, 404)

        guide = c.get("/forms/medicaid-work-rules").get_data(as_text=True)
        self.assertIn("Medicaid work rules", guide)
        for fact in ("80 hours", "$580", "January 1, 2027",
                     "June 30, 2027", "grace period"):
            self.assertIn(fact, guide)
        self.assertIn("/forms/medicaid-work-rules",
                      c.get("/situations/no-insurance").get_data(
                          as_text=True))

        renewals = c.get(
            "/forms/medicaid-renewals").get_data(as_text=True)
        self.assertIn("Medicaid renewals in 2027", renewals)
        for fact in ("every 6 months", "does NOT cover renewals",
                     "June 30, 2027", "90-day"):
            self.assertIn(fact, renewals)
        self.assertIn("/forms/medicaid-renewals",
                      c.get("/situations/no-insurance").get_data(
                          as_text=True))

        sit = c.get("/situations/homeless-at-2am").get_data(as_text=True)
        self.assertIn("/forms/nowhere-to-sleep-tonight", sit)
        self.assertIn("Official forms for this situation", sit)
        job = c.get("/modes/patrol").get_data(as_text=True)
        self.assertIn("Forms &amp; step by step for your job", job)
        self.assertIn("/forms/nowhere-to-sleep-tonight", job)


if __name__ == "__main__":
    unittest.main(verbosity=2)
