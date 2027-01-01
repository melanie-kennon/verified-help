"""Route tests for the big place page fold (Melanie, Jan 1,
2027): a place with more than 400 listings keeps its lead
groups and its open-now help on the first download, and its
kind-by-kind groups wait behind a Show tap that fetches the
same cards from /smart/group-cards. Small places render
exactly as they always did, and ?full=1 shows everything at
once -- the no-JavaScript path.

Run: python3 -m unittest test_place_defer -v
Uses a throwaway database file, seeded the same way
test_place_page.py seeds: a made-up big county (Zebra, ZIP
38999, 450 bulk food listings), a linked county (Alpha), and
a made-up small county (Tiny, ZIP 37001). Never touches the
live site.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_place_defer.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

COLS = ["name", "category", "description", "phone", "website",
        "address", "city", "county", "state", "zip",
        "service_zips", "hours",
        "verified_on", "last_checked", "status", "source",
        "is_national", "hide_address", "help_types"]

BASE = {
    "name": "Test Resource", "category": "food",
    "description": "Test description.",
    "phone": "336-555-0100",
    "website": "", "address": "", "city": "Zebraville",
    "county": "Zebra", "state": "NC", "zip": "38999",
    "service_zips": "",
    "hours": "", "verified_on": "2026-12-09",
    "last_checked": "2026-12-09", "status": "verified",
    "source": "test", "is_national": 0, "hide_address": 0,
    "help_types": "",
}


def add_resources(rows):
    with appmod.app.app_context():
        db = appmod.get_db()
        ids = []
        for fields in rows:
            base = dict(BASE)
            base.update(fields)
            cur = db.execute(
                "INSERT INTO resources (%s) VALUES (%s)" % (
                    ", ".join(COLS),
                    ", ".join("?" * len(COLS))),
                [base[k] for k in COLS])
            ids.append(cur.lastrowid)
        db.commit()
        return ids


def setUpModule():
    # The big place: Zebra County, ZIP 38999. Two shelters,
    # one of them open around the clock, and 450 food
    # listings -- enough to put the place over the fold line.
    add_resources([
        {"name": "Zebra ZIP Shelter", "category": "shelter",
         "help_types": "emergency_shelter"},
        {"name": "Zebra Night Shelter", "category": "shelter",
         "help_types": "emergency_shelter", "hours": "24/7"},
    ])
    add_resources([
        {"name": "Zebra Bulk Pantry %03d" % n,
         "help_types": "food_pantry_groceries"}
        for n in range(1, 451)])
    # The linked county, nearby only: its shelter publishes
    # Zebra's ZIP in its service area, which links the county.
    add_resources([
        {"name": "Alpha Serving Shelter", "category": "shelter",
         "help_types": "emergency_shelter",
         "city": "Alphaville", "county": "Alpha", "zip": "38001",
         "service_zips": "38999"},
        {"name": "Alpha Plain Pantry",
         "help_types": "food_pantry_groceries",
         "city": "Alphaville", "county": "Alpha", "zip": "38001"},
    ])
    # The small place: Tiny County, ZIP 37001, three listings.
    add_resources([
        {"name": "Tiny Pantry %s" % letter, "city": "Tinyville",
         "county": "Tiny", "zip": "37001",
         "help_types": "food_pantry_groceries"}
        for letter in "ABC"])
    client.post("/signup", data={
        "name": "Defer Test Worker", "organization": "Zebra DSS",
        "work_email": "defer@testcounty.gov",
        "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'defer@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "defer@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"


class BigPlacePage(unittest.TestCase):
    def test_kind_groups_wait_behind_show(self):
        r = client.get("/smart?location=38999")
        self.assertEqual(r.status_code, 200)
        # The group is there -- name and count in its header,
        # a Show tap carrying the group's ids -- but its cards
        # did not come down with the page.
        self.assertIn(b"data-place-group", r.data)
        self.assertIn(b"450 listings", r.data)
        self.assertIn(b"data-show-group", r.data)
        self.assertNotIn(b"Zebra Bulk Pantry 001", r.data)
        self.assertNotIn(b"Zebra Bulk Pantry 450", r.data)
        # Nearby groups fold the same way.
        self.assertNotIn(b"Alpha Plain Pantry", r.data)
        # The page points its Show taps at the whole page at
        # once, for no-JavaScript taps.
        self.assertIn(b"full=1", r.data)

    def test_first_download_is_much_smaller(self):
        small = client.get("/smart?location=38999")
        full = client.get("/smart?location=38999&full=1")
        print("\n27105-scale fixture: first download %d bytes, "
              "full page %d bytes"
              % (len(small.data), len(full.data)))
        self.assertLess(len(small.data), len(full.data) // 3)

    def test_tonight_help_still_renders_right_away(self):
        r = client.get("/smart?location=38999")
        self.assertIn(b"Open now and tonight", r.data)
        self.assertIn(b"Zebra Night Shelter", r.data)

    def test_lead_group_still_leads(self):
        r = client.get("/smart?need=shelter&location=38999")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Zebra ZIP Shelter", r.data)
        # The nearby shelter waits behind its group's tap.
        self.assertNotIn(b"Alpha Serving Shelter", r.data)

    def test_full_page_shows_everything_at_once(self):
        r = client.get("/smart?location=38999&full=1")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"data-place-group", r.data)
        for name in (b"Zebra Bulk Pantry 001",
                     b"Zebra Bulk Pantry 450",
                     b"Zebra ZIP Shelter",
                     b"Alpha Serving Shelter",
                     b"Alpha Plain Pantry"):
            self.assertIn(name, r.data)
        # Nothing shows twice on the full page either.
        self.assertEqual(
            r.data.count(b"Zebra Bulk Pantry 001</a>"), 1)


class GroupCardsEndpoint(unittest.TestCase):
    def _bulk_ids(self, names):
        with appmod.app.app_context():
            db = appmod.get_db()
            out = []
            for name in names:
                row = db.execute(
                    "SELECT id FROM resources WHERE name = ?",
                    (name,)).fetchone()
                out.append(row["id"])
            return out

    def test_cards_come_back_in_the_asked_order(self):
        ids = self._bulk_ids(["Zebra Bulk Pantry 003",
                              "Zebra Bulk Pantry 001",
                              "Zebra Bulk Pantry 002"])
        r = client.post("/smart/group-cards", data={
            "ids": ",".join(str(i) for i in ids), "zip": "38999"})
        self.assertEqual(r.status_code, 200)
        third = r.data.find(b"Zebra Bulk Pantry 003")
        first = r.data.find(b"Zebra Bulk Pantry 001")
        second = r.data.find(b"Zebra Bulk Pantry 002")
        self.assertTrue(0 <= third < first < second)
        # The same cards the full page prints: packet button
        # and the ZIP's tier badge included.
        self.assertIn(b"Add to tonight packet", r.data)
        self.assertIn(b"Serves ZIP 38999", r.data)

    def test_garbage_ids_are_a_quiet_no(self):
        r = client.post("/smart/group-cards",
                        data={"ids": "abc,,;"})
        self.assertEqual(r.status_code, 204)

    def test_endpoint_needs_a_professional(self):
        stranger = appmod.app.test_client()
        r = stranger.post("/smart/group-cards",
                          data={"ids": "1", "zip": "38999"})
        self.assertEqual(r.status_code, 302)
        self.assertIn(b"/login", r.data)


class SmallPlacePage(unittest.TestCase):
    def test_small_place_renders_as_always(self):
        r = client.get("/smart?location=37001")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"data-place-group", r.data)
        for letter in "ABC":
            self.assertIn(
                ("Tiny Pantry %s" % letter).encode("utf-8"),
                r.data)


class WordingFixes(unittest.TestCase):
    def test_footer_says_how_checking_really_runs(self):
        r = client.get("/")
        self.assertIn(
            b"Full county-by-county coverage in North Carolina",
            r.data)
        self.assertIn(
            b"Websites are checked every week, and flagged "
            b"ones every day", r.data)
        self.assertNotIn(
            b"North Carolina and Virginia first. Websites are "
            b"re-checked daily", r.data)

    def test_home_carries_both_slogan_lines(self):
        r = client.get("/")
        self.assertIn(b"Real help, right now", r.data)
        self.assertIn(
            b"One site. One search. Help tonight.", r.data)

    def test_spanish_footer_and_show_button(self):
        client.get("/language/es")
        try:
            r = client.get("/")
            self.assertIn(
                "Cobertura completa condado por condado en "
                "Carolina del Norte".encode("utf-8"), r.data)
            r = client.get("/smart?location=38999")
            self.assertIn(b">Mostrar</a>", r.data)
        finally:
            client.get("/language/en")


if __name__ == "__main__":
    unittest.main()
