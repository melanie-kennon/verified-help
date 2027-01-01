"""Tests for the frontline modes (Dec 25, 2026).

Run: python3 -m unittest test_frontline -v
Uses a throwaway database seeded the same way test_app.py
seeds.  Never touches the live site.

The frontline modes are a shortcut layer inside the signed-in
professional account: one page per job, each
landing on the same listings cut to that job's kinds of help,
tonight first, with every situation that job runs into under
it.  These tests pin: the gate (nobody signed out sees any of
it), the picker, the tonight-first filter (only the job's
kinds show), the full situation list, the session remembering
the last job, Spanish names, and that every help type and
situation in frontline.py is a real one on the site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_frontline.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402
import config  # noqa: E402
import frontline as flmod  # noqa: E402
import situations as sitmod  # noqa: E402
import upgrades as upmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()

FIX = {}
ZIP = "27288"


def setUpModule():
    client.post("/signup", data={
        "name": "Frontline Test Worker",
        "organization": "Test County DSS",
        "work_email": "fl@testcounty.gov", "role": "Patrol officer",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'fl@testcounty.gov'")
        db.commit()
        places, _label, _problem = appmod.resolve_location(
            db, ZIP, "", "")
        rows, _scope, _nearby = appmod.listings_for_places(
            db, places, origin_zip=ZIP)
        patrol_types = flmod.MODES["patrol"]["help_types"]
        matched = [r for r in rows
                   if appmod.type_matches(r, patrol_types) is not None]
        unmatched = [r for r in rows
                     if appmod.type_matches(r, patrol_types) is None]
        names = {}
        for r in rows:
            names[r["name"]] = names.get(r["name"], 0) + 1
        FIX["matched"] = matched[0]
        FIX["unmatched_unique"] = next(
            r for r in unmatched if names[r["name"]] == 1)
    r = client.post("/login", data={
        "work_email": "fl@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class FrontlineData(unittest.TestCase):
    def test_every_code_and_slug_is_real(self):
        for slug, mode in flmod.MODES.items():
            self.assertIn(slug, upmod.MODES)
            for code in mode["help_types"]:
                self.assertIn(code, config.HELP_TYPES)
            for sit in mode["situations"]:
                self.assertIn(sit, sitmod.SITUATIONS)
            self.assertEqual(len(mode["situations"]),
                             len(set(mode["situations"])))
            self.assertEqual(len(mode["help_types"]),
                             len(set(mode["help_types"])))


class FrontlineGate(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        for path in ("/frontline", "/frontline/patrol",
                     "/frontline/clergy?zip=" + ZIP):
            r = anon.get(path)
            self.assertEqual(r.status_code, 302, path)
            self.assertIn("/login", r.headers["Location"])

    def test_picker_is_not_on_the_public_home(self):
        anon = appmod.app.test_client()
        r = anon.get("/")
        self.assertNotIn(
            b"Pick your job", r.data)


class FrontlinePages(unittest.TestCase):
    def test_home_has_no_picker_but_job_pages_show_all_six(self):
        # Dec 31, 2026: Melanie took the job picker off the home
        # page -- it confused folks. The home page just asks what
        # the person needs now. The job pages themselves are
        # unchanged, and each one still links all six jobs.
        r = client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"Pick your job", r.data)
        self.assertNotIn(b"/frontline/", r.data)
        r = client.get("/frontline/patrol")
        self.assertEqual(r.status_code, 200)
        for mode in flmod.MODES.values():
            self.assertIn(mode["button"].encode(), r.data)
            self.assertIn(("/frontline/" + mode["slug"]).encode(),
                          r.data)

    def test_unknown_job_is_404(self):
        r = client.get("/frontline/not-a-job")
        self.assertEqual(r.status_code, 404)

    def test_each_job_page_loads_with_a_zip(self):
        for slug, mode in flmod.MODES.items():
            r = client.get("/frontline/%s?zip=%s" % (slug, ZIP))
            self.assertEqual(r.status_code, 200, slug)
            self.assertIn(mode["button"].encode(), r.data)
            self.assertIn(
                b"Every situation this job runs into", r.data)

    def test_patrol_page_shows_only_patrol_kinds(self):
        r = client.get("/frontline/patrol?zip=" + ZIP)
        self.assertEqual(r.status_code, 200)
        self.assertIn(FIX["matched"]["name"].encode(), r.data)
        self.assertNotIn(
            FIX["unmatched_unique"]["name"].encode(), r.data)

    def test_patrol_page_lists_its_situations(self):
        r = client.get("/frontline/patrol?zip=" + ZIP)
        for sit in ("homeless-at-2am", "dv-fleeing-tonight",
                    "missing-person", "suicidal-adult"):
            self.assertIn(("/situations/" + sit).encode(), r.data)

    def test_last_job_is_remembered_for_the_session(self):
        client.get("/frontline/school?zip=" + ZIP)
        r = client.get("/frontline")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/frontline/school", r.headers["Location"])

    def test_no_place_asks_for_a_place(self):
        r = client.get("/frontline/library")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Pick a ZIP code or a county above.", r.data)


class FrontlineGapGuides(unittest.TestCase):
    def test_gap_guides_are_wired_into_their_jobs(self):
        # Dec 25, 2026: the eight honest gaps from the first
        # frontline report got real guides on Melanie's say-so,
        # and each one sits in its job's situation list.
        want = {
            "patrol": ("safe-haven-newborn", "animal-control-call",
                       "interpreter-needed"),
            "ems": ("safe-haven-newborn", "lift-assist",
                    "interpreter-needed"),
            "jail-release": ("court-date-after-release",
                             "interpreter-needed"),
            "school": ("bullying-school-refusal", "school-supplies",
                       "interpreter-needed"),
            "library": ("notary-fax-printing", "interpreter-needed"),
            "clergy": ("interpreter-needed",),
        }
        for slug, sits in want.items():
            for sit in sits:
                self.assertIn(sit, flmod.MODES[slug]["situations"],
                              "%s missing %s" % (slug, sit))
                self.assertIn(sit, sitmod.SITUATIONS)


class FrontlineSpanish(unittest.TestCase):
    def test_spanish_names_and_heading(self):
        client.get("/language/es")
        try:
            # Dec 31, 2026: the job picker came off the home page,
            # in Spanish too -- no job heading and no job names
            # there anymore. The job pages themselves keep their
            # Spanish names and headings.
            r = client.get("/")
            self.assertNotIn("¿Qué tipo de ayuda está buscando "
                             "esta noche?".encode(), r.data)
            self.assertNotIn("Patrulla".encode(), r.data)
            r = client.get("/frontline/patrol?zip=" + ZIP)
            self.assertIn("Patrulla".encode(), r.data)
            self.assertIn("Todas las situaciones que este "
                          "trabajo encuentra".encode(), r.data)
        finally:
            client.get("/language/en")


if __name__ == "__main__":
    unittest.main()
