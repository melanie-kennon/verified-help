"""Job categories + blank printable paper tools. No network, no seed."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import mode_tools as mt
import situations
import upgrades as u

NEW = {"peer-support", "social-worker", "victim-advocate", "clergy",
       "veterans", "aging-disability"}
FORM_SLUGS = ["referral", "job-checklist", "call-checklist", "consent",
              "handoff"]

# Exact official URLs verified Dec 10, 2026.  EMS has none current.
EXPECTED_URLS = {
    "patrol": [
        "https://www.ncdps.gov/dps-services/office-victim-compensation-services/victim-compensation-program",
        "https://vvf.virginia.gov/victims",
        "https://vvf.virginia.gov/sites/default/files/Forms/VVF-Claim-Form-English-08122025.pdf",
        "https://www.nccourts.gov/help-topics/domestic-violence/domestic-violence-resources",
        "https://selfhelp.vacourts.gov/page/12/protective-orders",
        "https://www.nccourts.gov/help-topics/criminal-law/crime-victims"],
    "ems": [],
    "jail-release": [
        "https://www.dac.nc.gov/local-reentry-councils",
        "https://vadoc.virginia.gov/inmates-and-supervisees/reentry-resources/",
        "https://www.ncdot.gov/dmv/license-id/identification/Pages/default.aspx",
        "https://www.dmv.virginia.gov/licenses-ids/id-cards/get-id"],
    "er-discharge": [
        "https://medicaid.ncdhhs.gov/apply",
        "https://www.dmas.virginia.gov/for-applicants/applying-for-medicaid/",
        "https://www.dss.virginia.gov/general-info/contact-us/"],
    "school": [
        "https://www.dpi.nc.gov/districts-schools/federal-program-monitoring/consolidated/title-i-part-improving-academic-achievement-disadvantaged/homeless-education-and-mckinney-vento-programs",
        "https://www.doe.virginia.gov/programs-services/federal-programs/essa/esea-title-ix",
        "https://www.ncdhhs.gov/divisions/social-services/child-welfare-services/child-protective-services/about-child-abuse-and-child-neglect",
        "https://www.dss.virginia.gov/supporting-families/child-protective-services/report-abuse/",
        "https://www.dpi.nc.gov/news/press-releases/2026/07/01/eligibility-free-or-reduced-price-meals-national-school-lunch-program",
        "https://www.doe.virginia.gov/programs-services/school-operations-support-services/school-nutrition/programs-promotions-and-initiatives"],
    "library": [
        "https://www.dss.virginia.gov/empowering-families/virginia-support-resources/"],
    "peer-support": [
        "https://www.ncdhhs.gov/divisions/mental-health-developmental-disabilities-and-substance-use-services/certified-peer-support-specialists/information-community-members",
        "https://dbhds.virginia.gov/recovery-support/"],
    "clergy": [
        "https://www.dss.virginia.gov/empowering-families/virginia-support-resources/"],
    "veterans": [
        "https://www.milvets.nc.gov/divisions/veterans-affairs/veterans-service-centers",
        "https://www.dvs.virginia.gov/benefits-services"],
    "aging-disability": ["https://vda.virginia.gov/homecbs.htm"],
}
EXPECTED_URLS["victim-advocate"] = EXPECTED_URLS["patrol"]
EXPECTED_URLS["social-worker"] = EXPECTED_URLS["er-discharge"]


class ModeToolUnitTests(unittest.TestCase):
    def test_twelve_categories_and_school_renamed(self):
        self.assertEqual(len(u.MODES), 12)
        self.assertEqual(set(mt.TOOLS), set(u.MODES))
        self.assertEqual(u.MODES["school"]["title"], "Teachers / school")
        who = u.MODES["school"]["who"].lower()
        for word in ("teachers", "counselors", "nurses"):
            self.assertIn(word, who)

    def test_new_modes_real_codes_agency_four_plain_steps(self):
        for slug in NEW:
            mode = u.MODES[slug]
            self.assertTrue(set(mode["situation_slugs"])
                            <= set(situations.SITUATIONS), slug)
            self.assertTrue(set(mode["help_types"])
                            <= set(config.HELP_TYPES), slug)
            self.assertEqual(mode["suggested_filters"]["referral"],
                             "agency")
            self.assertEqual(mode["filter_warning"], u._FILTER_WARNING)
            self.assertEqual(len(mode["steps"]), 4, slug)
            steps = " ".join(mode["steps"]).lower()
            for needle in ("911", "988", "call", "do not promise",
                           "domestic-violence", "no client record"):
                self.assertIn(needle, steps, (slug, needle))

    def test_disclaimer_blank_paper(self):
        text = mt.DISCLAIMER.lower()
        for needle in ("blank paper", "nothing", "stored",
                       "agency policy comes first",
                       "not an official form", "does not promise",
                       "never write a domestic-violence shelter address"):
            self.assertIn(needle, text)

    def test_five_forms_every_category_referral_first(self):
        for slug in u.MODES:
            forms = mt.forms_for(slug)
            self.assertEqual([f["slug"] for f in forms], FORM_SLUGS, slug)
            for form in forms:
                self.assertTrue(form["title"] and form["intro"])
                self.assertTrue(form["fields"] and form["checks"])
            referral = forms[0]
            self.assertIn("any job category can give",
                          referral["intro"].lower())
            fields = " | ".join(referral["fields"]).lower()
            for needle in ("date", "referred by", "callback",
                           "place being referred to", "phone number",
                           "spoke to", "only if they agree",
                           "safe way to contact", "need tonight",
                           "what the place said", "ride plan", "backup"):
                self.assertIn(needle, fields, (slug, needle))
            self.assertIn("called the place first",
                          " ".join(referral["checks"]).lower())
            self.assertEqual(forms[2]["questions"],
                             mt.TOOLS[slug]["call_questions"])
            self.assertEqual(mt.form_by_slug(slug, "consent")["slug"],
                             "consent")
            self.assertEqual(mt.form_by_slug(slug, "handoff")["slug"],
                             "handoff")

    def test_special_checklist_for_each_job(self):
        expected = {
            "patrol": "victim handout", "ems": "community paramedicine",
            "jail-release": "release packet",
            "er-discharge": "hospital discharge",
            "school": "mckinney-vento", "library": "front desk",
            "peer-support": "recovery next-step",
            "social-worker": "documents",
            "victim-advocate": "safety plan",
            "clergy": "benevolence", "veterans": "veterans housing",
            "aging-disability": "home safety"}
        for slug, needle in expected.items():
            tool = mt.TOOLS[slug]
            self.assertIn(needle, tool["special_title"].lower())
            self.assertTrue(tool["call_questions"] and tool["fields"]
                            and tool["checks"])
            job = mt.form_by_slug(slug, "job-checklist")
            self.assertEqual(job["title"], tool["special_title"])
            self.assertEqual(job["fields"], tool["fields"])

    def test_official_links_exact_and_ems_honest(self):
        self.assertEqual(set(EXPECTED_URLS), set(u.MODES))
        for slug, urls in EXPECTED_URLS.items():
            links = mt.official_links_for(slug)
            self.assertEqual([l["url"] for l in links], urls, slug)
            for link in links:
                self.assertEqual(set(link), {"title", "url", "note"})
                self.assertTrue(link["title"] and link["note"])
                self.assertTrue(link["url"].startswith("https://"))
        for slug in ("library", "clergy"):
            self.assertIn("dial 211",
                          mt.official_links_for(slug)[0]["note"])

    def test_unknown_and_copies(self):
        self.assertEqual(mt.forms_for("spaceship"), [])
        self.assertEqual(mt.official_links_for("spaceship"), [])
        self.assertIsNone(mt.form_by_slug("patrol", "spaceship"))
        self.assertIsNone(mt.form_by_slug("spaceship", "referral"))
        forms = mt.forms_for("patrol")
        forms[1]["fields"].append("MUTATED")
        self.assertNotIn("MUTATED", mt.TOOLS["patrol"]["fields"])
        links = mt.official_links_for("patrol")
        links[0]["url"] = "MUTATED"
        self.assertNotEqual(mt.official_links_for("patrol")[0]["url"],
                            "MUTATED")


class ModeToolClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = "/tmp/test_va_mode_tools_%d.db" % os.getpid()
        for suffix in ("", "-wal", "-shm"):
            if os.path.exists(cls.db + suffix):
                os.remove(cls.db + suffix)
        import app as appmod
        cls.appmod = appmod
        appmod.DB_PATH = cls.db
        appmod.app.config["TESTING"] = True
        appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
        cls.client = appmod.app.test_client()

    def test_gated_then_all_modes_and_forms(self):
        c = self.client
        for path in ("/modes/peer-support",
                     "/modes/patrol/forms/referral"):
            self.assertEqual(c.get(path).status_code, 302, path)
        c.post("/signup", data={
            "name": "Pro", "organization": "County",
            "work_email": "modes@test.gov", "role": "Advocate",
            "password": "pro-test-password"})
        with self.appmod.app.app_context():
            db = self.appmod.get_db()
            db.execute("UPDATE professionals SET approved=1,paid=1")
            db.commit()
        c.post("/login", data={"work_email": "modes@test.gov",
                               "password": "pro-test-password"})

        for slug in u.MODES:
            r = c.get("/modes/" + slug)
            body = r.get_data(as_text=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertIn("Printable forms", body)
            self.assertIn("Official links", body)
            # Forms and official links come before the location form.
            self.assertLess(body.index("Printable forms"),
                            body.index('<form method="get"'), slug)
            for form_slug in FORM_SLUGS:
                self.assertIn("/modes/%s/forms/%s" % (slug, form_slug),
                              body)
            for link in mt.official_links_for(slug):
                self.assertIn(link["url"], body, slug)

            r = c.get("/modes/%s/forms/referral" % slug)
            body = r.get_data(as_text=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertIn("Blank paper only", body)
            self.assertIn("write-line", body)
            self.assertIn("check-box", body)
            self.assertIn("Need tonight", body)
            # No form element at all: print CSS hides forms, and there
            # is nothing to submit or store.
            self.assertNotIn("<form", body.lower(), slug)
            self.assertNotIn("<input", body.lower(), slug)

        body = c.get("/modes/ems").get_data(as_text=True)
        self.assertIn("No current official form link", body)
        body = c.get("/modes/school/forms/job-checklist?large=1"
                     ).get_data(as_text=True)
        self.assertIn("McKinney-Vento", body)
        self.assertIn("font-size: 1.35rem", body)
        body = c.get("/modes/victim-advocate/forms/call-checklist"
                     ).get_data(as_text=True)
        self.assertIn("Ask out loud", body)
        self.assertIn("What contact is safe", body)

        self.assertEqual(
            c.post("/modes/patrol/forms/referral",
                   data={"client": "never stored"}).status_code, 405)
        for path in ("/modes/spaceship",
                     "/modes/spaceship/forms/referral",
                     "/modes/patrol/forms/spaceship"):
            self.assertEqual(c.get(path).status_code, 404, path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
