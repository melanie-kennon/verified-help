"""Route tests for the one-search place page (/smart with a
place): the page belongs to the searched place itself.

Run: python3 -m unittest test_place_page -v
Uses a throwaway database file, seeded the same way
test_smart_search_routes.py seeds, plus listings in two
made-up counties: Zebra County (the searched ZIP's own
county) and Alpha County (a linked county whose name sorts
FIRST alphabetically -- the shape of Melanie's Jan 1, 2027
catch, when a Winston-Salem ZIP search led with Alamance
County).  Never touches the live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_place_page.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

HEADING = "Nearby — outside Zebra County, NC".encode("utf-8")


def add_resource(**fields):
    with appmod.app.app_context():
        db = appmod.get_db()
        base = {
            "name": "Test Resource", "category": "food",
            "description": "Test description.",
            "phone": "336-555-0100",
            "website": "", "address": "", "city": "Zebraville",
            "county": "Zebra", "state": "NC", "zip": "38999",
            "service_zips": "",
            "hours": "Mon-Fri 9-5", "verified_on": "2026-12-09",
            "last_checked": "2026-12-09", "status": "verified",
            "source": "test", "is_national": 0, "hide_address": 0,
            "help_types": "",
        }
        base.update(fields)
        cols = ["name", "category", "description", "phone", "website",
                "address", "city", "county", "state", "zip",
                "service_zips", "hours",
                "verified_on", "last_checked", "status", "source",
                "is_national", "hide_address", "help_types"]
        cur = db.execute(
            "INSERT INTO resources (%s) VALUES (%s)" % (
                ", ".join(cols), ", ".join("?" * len(cols))),
            [base[k] for k in cols])
        db.commit()
        return cur.lastrowid


def setUpModule():
    # The searched place: Zebra County, ZIP 38999. Two listings
    # carry the ZIP itself, one sits in another Zebra ZIP.
    add_resource(name="Zebra ZIP Shelter", category="shelter",
                 help_types="emergency_shelter")
    add_resource(name="Zebra ZIP Food Bank", category="food",
                 help_types="food_pantry_groceries")
    add_resource(name="Zebra Far Food Bank", category="food",
                 help_types="food_pantry_groceries", zip="38998")
    # The linked county: Alpha sorts before Zebra, and its
    # shelter publishes Zebra's ZIP in its service area -- that
    # is what links the county. Linked is nearby, never the
    # place itself.
    add_resource(name="Alpha Serving Shelter", category="shelter",
                 help_types="emergency_shelter",
                 city="Alphaville", county="Alpha", zip="38001",
                 service_zips="38999")
    add_resource(name="Alpha Plain Pantry", category="food",
                 help_types="food_pantry_groceries",
                 city="Alphaville", county="Alpha", zip="38001")
    client.post("/signup", data={
        "name": "Place Test Worker", "organization": "Zebra DSS",
        "work_email": "place@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'place@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "place@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class ZipPlacePage(unittest.TestCase):
    def test_header_names_only_the_own_county(self):
        r = client.get("/smart?location=38999")
        self.assertEqual(r.status_code, 200)
        self.assertIn("All help near ZIP 38999".encode("utf-8"),
                      r.data)
        self.assertIn(
            "Zebraville — Zebra County, NC".encode("utf-8"),
            r.data)
        # The old bug printed the whole widened county list as
        # the place's identity, alphabetically. The identity
        # line itself (the lead paragraph under the heading)
        # names the searched place only.
        self.assertNotIn(b"Zebra County, NC, Alpha", r.data)
        lead_start = r.data.find(b'class="lead"')
        self.assertGreater(lead_start, 0)
        lead = r.data[lead_start:lead_start + 200]
        self.assertIn(b"Zebraville", lead)
        self.assertIn(b"Zebra County, NC", lead)
        self.assertNotIn(b"Alpha", lead)

    def test_count_splits_own_and_nearby(self):
        r = client.get("/smart?location=38999")
        self.assertIn(b"3 listings in Zebra County, NC", r.data)
        self.assertIn(b"plus 2 nearby", r.data)
        self.assertIn(
            b"2 of them are right in ZIP 38999 itself.", r.data)

    def test_own_county_shelter_banner_leads(self):
        r = client.get("/smart?location=38999")
        self.assertIn(
            "Start here for shelter — Zebra County, NC".encode(
                "utf-8"), r.data)
        self.assertNotIn(
            "Start here for shelter — Alpha".encode("utf-8"),
            r.data)

    def test_zip_first_then_county_then_nearby(self):
        r = client.get("/smart?location=38999")
        heading = r.data.find(HEADING)
        self.assertGreater(heading, 0)
        zip_food = r.data.find(b"Zebra ZIP Food Bank")
        far_food = r.data.find(b"Zebra Far Food Bank")
        # The exact ZIP's listing leads its group even though
        # its name sorts after the other Zebra listing's.
        self.assertTrue(0 <= zip_food < far_food < heading)
        # The linked county's listings live only in the
        # Nearby section at the bottom.
        self.assertGreater(r.data.find(b"Alpha Serving Shelter"),
                           heading)
        self.assertGreater(r.data.find(b"Alpha Plain Pantry"),
                           heading)
        # A line at the end of the place's own part points
        # down, and the honest widening note sits with the
        # nearby help, not up by the header.
        pointer = r.data.find(
            b"Nearby help is at the bottom of this page.")
        self.assertTrue(0 <= pointer < heading)
        self.assertGreater(
            r.data.find(b"Nearby counties are linked"), heading)

    def test_nothing_shows_twice(self):
        r = client.get("/smart?location=38999")
        for name in (b"Zebra ZIP Shelter", b"Zebra ZIP Food Bank",
                     b"Zebra Far Food Bank",
                     b"Alpha Serving Shelter",
                     b"Alpha Plain Pantry"):
            self.assertEqual(r.data.count(name + b"</a>"), 1,
                             name)


class LeadGroups(unittest.TestCase):
    def test_group_answers_from_the_place_only(self):
        r = client.get("/smart?need=shelter&location=38999")
        self.assertEqual(r.status_code, 200)
        heading = r.data.find(HEADING)
        self.assertGreater(heading, 0)
        self.assertTrue(
            0 <= r.data.find(b"Zebra ZIP Shelter") < heading)
        self.assertGreater(r.data.find(b"Alpha Serving Shelter"),
                           heading)


class CityPlacePage(unittest.TestCase):
    def test_city_search_same_shape(self):
        r = client.get("/smart?location=Zebraville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"3 listings in Zebraville "
                      b"(Zebra County, NC)", r.data)
        heading = r.data.find(
            "Nearby — outside Zebraville "
            "(Zebra County, NC)".encode("utf-8"))
        self.assertGreater(heading, 0)
        self.assertTrue(
            0 <= r.data.find(b"Zebra ZIP Food Bank") < heading)
        self.assertGreater(r.data.find(b"Alpha Plain Pantry"),
                           heading)


if __name__ == "__main__":
    unittest.main()
