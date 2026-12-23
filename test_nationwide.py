"""Tests for the Nationwide help page (nationwide.py + /nationwide).

Run: python3 -m unittest test_nationwide -v
Data tests are pure.  Route tests use a throwaway database,
seeded the same way test_app.py seeds.  Never touches the
live site.
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nationwide as nw

ADDRESS_RE = re.compile(
    r"\b\d{2,5}\s+[A-Z][a-z]+\s+"
    r"(St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Blvd|Lane|Ln|"
    r"Hwy|Highway|Court|Ct)\b")


class Data(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(nw.counts(), {"entries": 23, "groups": 10,
                                       "state_routes": 5})

    def test_groups_in_order_and_all_filled(self):
        ids = [g[0] for g in nw.groups()]
        self.assertEqual(ids, ["start", "health", "mental",
                               "safety", "food", "housing", "money",
                               "veterans", "kids", "seniors"])
        for gid in ids:
            self.assertTrue(nw.entries_for(gid), gid)

    def test_every_entry_is_complete_and_honest(self):
        group_ids = {g[0] for g in nw.groups()}
        for e in nw.ENTRIES:
            with self.subTest(entry=e["name"]):
                self.assertIn(e["group"], group_ids)
                for field in ("name", "what", "who", "url",
                              "acceptance", "source"):
                    self.assertTrue(e[field].strip(), field)
                self.assertTrue(e["url"].startswith("https://"))
                # Cross-area acceptance is always stated, in
                # plain words -- the whole point of the page.
                self.assertTrue(
                    any(w in e["acceptance"] for w in
                        ("any state", "any ZIP", "any city",
                         "anywhere", "every state",
                         "across the U.S.")), e["acceptance"])
                # Checked against an official source.
                self.assertIn("checked Dec 19, 2026", e["source"])
                # No street address anywhere, ever.
                text = " ".join(str(v) for v in e.values())
                self.assertIsNone(ADDRESS_RE.search(text), text)

    def test_key_numbers_are_exact(self):
        by_name = {e["name"]: e for e in nw.ENTRIES}
        self.assertEqual(by_name["211"]["phone"], "211")
        self.assertIn("988", by_name[
            "988 Suicide & Crisis Lifeline"]["phone"])
        self.assertEqual(by_name[
            "SAMHSA National Helpline"]["phone"], "1-800-662-4357")
        self.assertEqual(by_name[
            "National Domestic Violence Hotline"]["phone"],
            "1-800-799-7233")
        self.assertIn("88788", by_name[
            "National Domestic Violence Hotline"]["extra"])
        self.assertEqual(by_name[
            "National Human Trafficking Hotline"]["phone"],
            "1-888-373-7888")
        self.assertEqual(by_name[
            "Eldercare Locator"]["phone"],
            "Call or text 1-800-677-1116")
        self.assertEqual(by_name[
            "FEMA Disaster Assistance"]["phone"], "1-800-621-3362")
        # Benefits.gov is retired; the page must point at its
        # replacement and say so.
        finder = by_name["USAGov Benefit Finder"]
        self.assertIn("usa.gov/benefit-finder", finder["url"])
        self.assertIn("retired", finder["extra"])

    def test_no_promises(self):
        text = " ".join(str(v) for e in nw.ENTRIES
                        for v in e.values()).lower()
        for promise in ("you will qualify", "guaranteed",
                        "you are eligible", "will be approved"):
            self.assertNotIn(promise, text)


class StateRoutes(unittest.TestCase):
    """The state tools run by other groups (Dec 21, 2026;
    Treatment Atlas for North Carolina added Dec 22, 2026;
    Treatment Atlas for Pennsylvania and West Virginia added
    Dec 23, 2026): Treatment Atlas for Virginia, North
    Carolina, Pennsylvania, and West Virginia addiction
    treatment, and MyFriendBen-NC for North Carolina benefits
    screening. North Carolina has both tools, one per job.
    They are routing, not listings, and never Verified Aid's
    own work."""

    def test_routes_one_state_each(self):
        routes = nw.state_routes()
        self.assertEqual([r["name"] for r in routes],
                         ["Treatment Atlas", "Treatment Atlas",
                          "Treatment Atlas", "Treatment Atlas",
                          "MyFriendBen-NC"])
        self.assertEqual([r["state"] for r in routes],
                         ["Virginia", "North Carolina",
                          "Pennsylvania", "West Virginia",
                          "North Carolina"])
        title, blurb = nw.STATE_ROUTES_HEADING
        self.assertTrue(title.strip())
        # The heading says plainly these are not ours.
        self.assertIn("does not check their listings", blurb)
        # And it keeps the two North Carolina tools apart:
        # Atlas is treatment, MyFriendBen is benefits.
        self.assertIn("Treatment Atlas covers Virginia, "
                      "North Carolina, Pennsylvania, and West "
                      "Virginia for treatment", blurb)
        self.assertIn("MyFriendBen-NC covers North Carolina "
                      "for benefits", blurb)

    def test_every_route_is_complete_and_honest(self):
        for r in nw.STATE_ROUTES:
            with self.subTest(route=r["name"] + " " + r["state"]):
                for field in ("name", "state", "what", "who",
                              "url", "acceptance", "source"):
                    self.assertTrue(r[field].strip(), field)
                self.assertTrue(r["url"].startswith("https://"))
                # One state only, said in plain words.
                self.assertIn(r["state"] + " only",
                              r["acceptance"])
                # Checked against an official source, today.
                self.assertRegex(r["source"],
                                 r"checked Dec \d+, 2026")
                # No street address anywhere, ever.
                text = " ".join(str(v) for v in r.values())
                self.assertIsNone(ADDRESS_RE.search(text), text)

    def test_urls_and_runners_are_exact(self):
        by_key = {(r["name"], r["state"]): r
                  for r in nw.STATE_ROUTES}
        atlas_va = by_key[("Treatment Atlas", "Virginia")]
        self.assertEqual(atlas_va["url"],
                         "https://treatmentatlas.org")
        # Named as Shatterproof's tool, with its Virginia
        # launch partners -- never as Verified Aid's.
        self.assertIn("Shatterproof", atlas_va["extra"])
        self.assertIn("211 Virginia", atlas_va["extra"])
        atlas_nc = by_key[("Treatment Atlas",
                           "North Carolina")]
        self.assertEqual(atlas_nc["url"],
                         "https://treatmentatlas.org")
        self.assertIn("Shatterproof", atlas_nc["extra"])
        # The North Carolina entry is about treatment only --
        # no benefits words that would mix it up with
        # MyFriendBen-NC.
        self.assertNotIn("benefit", atlas_nc["what"].lower())
        for state in ("Pennsylvania", "West Virginia"):
            atlas = by_key[("Treatment Atlas", state)]
            self.assertEqual(atlas["url"],
                             "https://treatmentatlas.org")
            self.assertIn("Shatterproof", atlas["extra"])
            # Treatment only, same as the other Atlas entries.
            self.assertNotIn("benefit", atlas["what"].lower())
        ben = by_key[("MyFriendBen-NC", "North Carolina")]
        self.assertEqual(ben["url"], "https://bennc.org")
        self.assertIn("Code the Dream", ben["extra"])
        self.assertIn("NC 211", ben["extra"])
        # The screener says likely; it approves nobody.
        self.assertIn("does not approve", ben["ask"])

    def test_no_promises(self):
        text = " ".join(str(v) for r in nw.STATE_ROUTES
                        for v in r.values()).lower()
        for promise in ("you will qualify", "guaranteed",
                        "you are eligible", "will be approved"):
            self.assertNotIn(promise, text)


TEST_DB = "/tmp/test_nationwide.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def setUpModule():
    client.post("/signup", data={
        "name": "Nationwide Test Worker",
        "organization": "Test County DSS",
        "work_email": "nw@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'nw@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "nw@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class Routes(unittest.TestCase):
    def test_logged_out_is_sent_to_login(self):
        anon = appmod.app.test_client()
        r = anon.get("/nationwide")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_page_groups_and_entries(self):
        r = client.get("/nationwide")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Nationwide help", r.data)
        self.assertIn(b"No insurance, care, and medicine", r.data)
        self.assertIn(b"988 Suicide &amp; Crisis Lifeline", r.data)
        self.assertIn(b"National Domestic Violence Hotline",
                      r.data)
        self.assertIn(b"Works from any state", r.data)
        self.assertIn(b"Home Free", r.data)

    def test_home_links_to_nationwide(self):
        r = client.get("/")
        self.assertIn(b"Nationwide Help", r.data)

    def test_situation_page_links_to_its_group(self):
        r = client.get("/situations/no-insurance")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"/nationwide#health", r.data)
        r = client.get("/situations/dv-fleeing-tonight")
        self.assertIn(b"/nationwide#safety", r.data)

    def test_page_shows_state_routes(self):
        r = client.get("/nationwide")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'id="state-tools"', r.data)
        self.assertIn(b"Treatment Atlas", r.data)
        self.assertIn(b"MyFriendBen-NC", r.data)
        self.assertIn(b"Virginia only", r.data)
        self.assertIn(b"North Carolina only", r.data)
        self.assertIn(b"Pennsylvania only", r.data)
        self.assertIn(b"West Virginia only", r.data)
        self.assertIn(b"https://treatmentatlas.org", r.data)
        self.assertIn(b"https://bennc.org", r.data)

    def test_addiction_situations_show_atlas_strip(self):
        for slug in ("detox-wanted-now", "detox-no-bed-tonight",
                     "overdose-survivor"):
            r = client.get("/situations/" + slug)
            self.assertEqual(r.status_code, 200, slug)
            self.assertIn(b"Treatment Atlas", r.data, slug)
            # The strip names all four Atlas states now.
            self.assertIn(b"In Virginia, North Carolina, "
                          b"Pennsylvania, and West Virginia",
                          r.data, slug)
            self.assertIn(b"/nationwide#state-tools", r.data, slug)

    def test_money_situations_show_myfriendben_strip(self):
        for slug in ("lost-job-no-money",
                     "benefits-cut-no-income"):
            r = client.get("/situations/" + slug)
            self.assertEqual(r.status_code, 200, slug)
            self.assertIn(b"MyFriendBen-NC", r.data, slug)

    def test_other_situations_show_no_state_strip(self):
        r = client.get("/situations/no-food-today")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"Treatment Atlas", r.data)
        self.assertNotIn(b"MyFriendBen-NC", r.data)

    def test_claim_it_links_to_myfriendben(self):
        r = client.get("/claim-it")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"MyFriendBen-NC", r.data)


if __name__ == "__main__":
    unittest.main()
