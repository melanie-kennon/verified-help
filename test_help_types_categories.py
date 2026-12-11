"""Blankets/warm gear, street outreach, WiFi/computers/charging,
and shower search (Melanie, Dec 10, 2026).

Run: python3 -m unittest test_help_types_categories -v
No Flask, no network, no seed: classifier, search synonyms,
situations, and the stored-row re-tag on a throwaway database.
"""

import sqlite3
import unittest

import config
import help_types as ht
import situations as sit
from search_quality import expand_query

WARM = "blankets_warm_gear"
OUTREACH = "street_outreach"
WIFI = "wifi_computers_charging"


def derive(description, name="Test Place", category="other", **extra):
    row = {"name": name, "category": category,
           "description": description}
    row.update(extra)
    return ht.derive_help_types(row)


class WarmGear(unittest.TestCase):
    def test_gear_really_given_out(self):
        for text in (
                "Gives blankets, sleeping bags and hand warmers "
                "to people outside.",
                "Cold Weather Closet with winter coats, blankets, "
                "hats and gloves when available.",
                "Tents and backpacks on request for those with "
                "the most critical need.",
                "Everyday clothes, and coats and blankets in "
                "cold season.",
                "Clothing including coats, shoes, blankets and "
                "pillows.",
                "Providing donated winter coats, hats, scarves "
                "and gloves to residents.",
                "Winter coats ministry serving the county.",
                "Free tarps and socks for unsheltered neighbors.",
                "Helps guests with items such as coats and "
                "sleeping bags when funds allow.",
                "Food pantry. Blanket donations accepted. Free "
                "blankets given to guests on cold nights."):
            with self.subTest(text=text):
                self.assertIn(WARM, derive(text))

    def test_intake_words_count(self):
        self.assertIn(WARM, derive(
            "Drop-in center.",
            intake_how="Ask at the desk for a blanket."))

    def test_appeals_sales_and_false_friends_do_not(self):
        for text in (
                "Donate blankets to help your neighbors.",
                "Blanket donations accepted at the front desk.",
                "Accepts donations of food and blankets.",
                "Annual coat drive collecting coats for winter.",
                "Blankets needed before the cold arrives.",
                "Thrift store selling coats, clothing and "
                "furniture.",
                "Weatherization with insulation and "
                "water-heater blankets.",
                "No blankets are available here.",
                "Does not provide blankets or tents.",
                "Blankets."):
            with self.subTest(text=text):
                self.assertNotIn(WARM, derive(text))

    def test_thrift_coats_stay_clothing(self):
        self.assertIn("clothing", derive(
            "Thrift store selling coats and clothing."))


class StreetOutreach(unittest.TestCase):
    def test_outside_teams(self):
        for text in (
                "Street outreach for people living in tents, "
                "cars and under bridges.",
                "Homeless outreach and shelter connections.",
                "Outreach team connects unsheltered people to "
                "housing and services."):
            with self.subTest(text=text):
                self.assertIn(OUTREACH, derive(text))

    def test_referral_only_team_is_not_warm_gear(self):
        codes = derive("Street outreach team that connects "
                       "people experiencing unsheltered "
                       "homelessness with housing and referrals.")
        self.assertIn(OUTREACH, codes)
        self.assertNotIn(WARM, codes)
        # Where a person already is, is not gear given to them.
        self.assertNotIn(WARM, derive(
            "Street outreach for people living in tents."))

    def test_gear_text_earns_both(self):
        codes = derive("Street outreach team gives blankets, "
                       "tarps and sleeping bags to people "
                       "staying outside.")
        self.assertTrue({OUTREACH, WARM} <= set(codes))

    def test_generic_outreach_is_not_a_street_team(self):
        for text in ("Senior outreach and a school outreach team.",
                     "Mobile outreach for substance use: call "
                     "the Mobile Outreach Team."):
            with self.subTest(text=text):
                self.assertNotIn(OUTREACH, derive(text))


class WifiComputersCharging(unittest.TestCase):
    def test_explicit_words_only(self):
        for text in (
                "Public library: books, public computers and "
                "Wi-Fi, storytime.",
                "All locations have computers for public use.",
                "Free Wi-Fi and a computer lab.",
                "Charging stations and electrical outlets for "
                "guests.",
                "Guests may charge a phone at the front desk."):
            with self.subTest(text=text):
                self.assertIn(WIFI, derive(text))

    def test_no_charging_or_access_invented(self):
        for text in ("A public library with books and storytime.",
                     "Computer classes and computer training "
                     "for adults.",
                     "Provides computers to low-income students.",
                     "Help paying internet bills and broadband "
                     "discounts.",
                     "No Wi-Fi is available."):
            with self.subTest(text=text):
                self.assertNotIn(WIFI, derive(text))


class SearchWords(unittest.TestCase):
    def test_meeting_fellowships_classify_as_support_groups(self):
        # Dec 11, 2026: fellowship names with meeting/group
        # context tag the listing a support group.
        for text in (
                "Alcoholics Anonymous Area 51 meeting list.",
                "Narcotics Anonymous meeting search.",
                "Al-Anon meeting locator for families.",
                "SMART Recovery meeting finder.",
                "Celebrate Recovery locator.",
                "GriefShare group finder.",
                "NAMI Connection support group.",
                "DBSA peer-run support groups.",
                "12-step meeting every Tuesday."):
            with self.subTest(text=text):
                self.assertIn("support_groups", derive(text))

    def test_treatment_center_referring_to_aa_is_not_a_group(self):
        # A treatment center that merely refers clients to AA
        # does not run a support group itself.
        self.assertNotIn("support_groups", derive(
            "Inpatient rehab. We refer clients to AA meetings "
            "after discharge.", category="addiction"))

    def test_meeting_synonyms_in_search_fallback(self):
        for query in ("Alcoholics Anonymous", "GriefShare",
                      "twelve step", "alateen", "NAMI Connection",
                      "GA meeting"):
            with self.subTest(query=query):
                self.assertIn("support_groups",
                              ht.search_help_types(query))
        self.assertNotIn("support_groups",
                         ht.search_help_types("GA"))

    def test_precise_search(self):
        cases = {
            "shower": ["hygiene_showers_laundry"],
            "showers": ["hygiene_showers_laundry"],
            "bath": ["hygiene_showers_laundry"],
            "laundry": ["hygiene_showers_laundry"],
            "blanket": [WARM], "tent": [WARM], "tarp": [WARM],
            "sleeping bag": [WARM], "coat": [WARM],
            "street outreach": [OUTREACH],
            "outreach team": [OUTREACH],
            "charge": [WIFI], "charging": [WIFI],
            "phone charging": [WIFI], "outlet": [WIFI],
            "Wi-Fi": [WIFI], "public computers": [WIFI],
            "staying outside": [OUTREACH, WARM],
            "phone bill": ["phone_internet_help"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(expand_query(query)["codes"],
                                 expected)

    def test_fallback_synonyms(self):
        for query, code in (("bath", "hygiene_showers_laundry"),
                            ("showers", "hygiene_showers_laundry"),
                            ("tarp", WARM), ("sleeping bag", WARM),
                            ("outreach team", OUTREACH),
                            ("phone charging", WIFI),
                            ("outlet", WIFI)):
            with self.subTest(query=query):
                self.assertIn(code, ht.search_help_types(query))

    def test_labels_and_config(self):
        self.assertEqual(config.HELP_TYPES[WARM],
                         "Blankets / Coats / Warm Gear")
        self.assertEqual(config.HELP_TYPES[WIFI],
                         "WiFi / Computers / Charging")
        self.assertIn(OUTREACH, config.HELP_TYPES)


class SituationsAndStoredRows(unittest.TestCase):
    def test_cold_situations_carry_gear_and_outreach(self):
        for slug in ("homeless-at-2am", "living-in-car"):
            backup = sit.SITUATIONS[slug]["backup_types"]
            self.assertTrue({WARM, OUTREACH} <= set(backup), slug)
        self.assertIn(WIFI, sit.SITUATIONS["no-phone"]["first_types"])
        needs = sit.match_situation_text(
            "staying outside, needs a tent and phone charging")
        types = {c for need in needs["needs"] for c in need["types"]}
        self.assertTrue({WARM, OUTREACH, WIFI} <= types)

    def test_stored_row_gains_new_codes_on_read(self):
        self.assertIn(WIFI, ht.help_type_list({
            "name": "Library", "category": "education",
            "description": "Public computers and Wi-Fi.",
            "help_types": "education_ged"}))
        self.assertNotIn(WARM, ht.help_type_list({
            "name": "Pantry", "category": "food",
            "description": "Blanket donations accepted.",
            "help_types": "food_pantry_groceries"}))

    def test_backfill_retags_stored_rows_once(self):
        db = sqlite3.connect(":memory:")
        db.row_factory = sqlite3.Row
        db.execute(
            "CREATE TABLE resources (id INTEGER PRIMARY KEY, "
            "name TEXT, category TEXT, description TEXT, "
            "audience TEXT, eligibility TEXT, intake_how TEXT, "
            "help_types TEXT)")
        db.executemany(
            "INSERT INTO resources VALUES (?,?,?,?,?,?,?,?)", [
                (1, "Library", "education",
                 "Books, public computers and Wi-Fi.", "", "", "",
                 "education_ged"),
                (2, "Closet", "clothing",
                 "Free blankets and tarps for guests.", "", "", "",
                 "clothing"),
                (3, "Team", "shelter",
                 "Street outreach referrals for unsheltered "
                 "people.", "", "", "", "emergency_shelter"),
                (4, "Pantry", "food",
                 "Blanket donations accepted.", "", "", "",
                 "food_pantry_groceries"),
                (5, "Center", "other", "Drop-in center.", "", "",
                 "Ask at the desk for a blanket.", "other_help")])
        db.commit()
        self.assertGreaterEqual(ht.backfill_help_types(db), 4)
        tags = {r["id"]: r["help_types"] for r in db.execute(
            "SELECT id, help_types FROM resources")}
        self.assertIn(WIFI, tags[1])
        self.assertIn(WARM, tags[2])
        self.assertIn(OUTREACH, tags[3])
        self.assertNotIn(WARM, tags[3])
        self.assertNotIn(WARM, tags[4])
        self.assertIn(WARM, tags[5])
        self.assertEqual(ht.backfill_help_types(db), 0)
        db.close()


if __name__ == "__main__":
    unittest.main()
