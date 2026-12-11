"""Standalone tests for search_quality.py.

Run: python3 -m unittest test_search_quality -v
No Flask, no database, no network.  config.py is read as plain
text (never imported) only to prove every code this module can
emit still exists in config.HELP_TYPES.
"""

import os
import re
import unittest

import search_quality as sq
from search_quality import did_you_mean, edit_distance, expand_query


class PlainLanguage(unittest.TestCase):
    def codes(self, q):
        return expand_query(q)["codes"]

    def test_the_examples_professionals_type(self):
        cases = {
            "lights cut off": ["power_bill_help"],
            "sleep tonight": ["emergency_shelter"],
            "food stamps": ["food_benefits"],
            "rehab": ["addiction_treatment"],
            "bus ticket": ["transportation"],
            "diapers": ["diapers_baby_supplies"],
            "behind on rent": ["rental_assistance"],
            "eviction notice": ["eviction_prevention"],
            "no heat": ["gas_heating_cooling_help"],
            "water cut off": ["water_sewer_bill_help"],
            "soup kitchen": ["hot_meals"],
            "baby formula": ["diapers_baby_supplies"],
            "just got out of jail": ["reentry"],
            "birth certificate": ["id_documents"],
            "tooth pain": ["dental_care"],
            "sober living": ["recovery_housing_support"],
            "warming station": ["warming_station"],
            "funeral": ["burial_funeral_help"],
            "211": ["information_referral"],
        }
        for q, expected in cases.items():
            with self.subTest(q=q):
                self.assertEqual(self.codes(q), expected)

    def test_longest_phrase_wins_and_does_not_broaden(self):
        # The safety-critical one: never general shelter.
        self.assertEqual(self.codes("domestic violence shelter"),
                         ["domestic_violence"])
        self.assertEqual(self.codes("dv shelter"),
                         ["domestic_violence"])
        self.assertNotIn("food_pantry_groceries",
                         self.codes("food stamps"))
        self.assertEqual(self.codes("gas bill"),
                         ["gas_heating_cooling_help"])
        self.assertEqual(self.codes("gas voucher"),
                         ["transportation"])
        self.assertEqual(self.codes("social security card"),
                         ["id_documents"])
        self.assertEqual(self.codes("wheelchair ramp"),
                         ["home_repair_weatherization"])

    def test_meeting_fellowship_names_find_support_groups(self):
        # Dec 11, 2026: pros type fellowship names, not directory
        # labels. Every one of these must find support groups.
        for q in ("AA meeting", "A.A. meeting", "AA meetings",
                  "NA meeting", "Al-Anon", "Nar-Anon", "12-step",
                  "twelve step", "GriefShare", "grief share",
                  "SMART Recovery", "Celebrate Recovery",
                  "Alcoholics Anonymous", "Narcotics Anonymous",
                  "Codependents Anonymous", "Overeaters Anonymous",
                  "Gamblers Anonymous", "gambling meeting",
                  "Adult Children of Alcoholics", "ACA meeting",
                  "NAMI Connection", "NAMI support group",
                  "family support group", "grief support",
                  "depression and bipolar support",
                  "recovery meeting", "OA meeting", "GA meeting",
                  "CoDA meeting", "alateen", "narateen", "coda",
                  "dbsa"):
            with self.subTest(q=q):
                self.assertEqual(self.codes(q), ["support_groups"])

    def test_meeting_words_do_not_overreach(self):
        # Bare GA is Georgia as often as Gamblers Anonymous; a
        # bare "meeting" could be anything; SMART Recovery is a
        # support group, never recovery housing, and "smart" is
        # never typo-corrected to "start".
        self.assertEqual(self.codes("GA"), [])
        self.assertEqual(self.codes("meeting"), [])
        self.assertEqual(self.codes("Georgia"), [])
        r = expand_query("SMART Recovery")
        self.assertEqual(r["codes"], ["support_groups"])
        self.assertNotIn("start", r["tokens"])
        self.assertNotIn("smart", r["corrections"])

    def test_ambiguous_bare_words_are_not_guessed(self):
        for q in ("gas", "housing", "help", "home", "support",
                  "money", "bill"):
            with self.subTest(q=q):
                self.assertEqual(self.codes(q), [])

    def test_explicit_utility_umbrella_only(self):
        self.assertEqual(
            self.codes("utility bill"),
            ["power_bill_help", "gas_heating_cooling_help",
             "water_sewer_bill_help"])

    def test_multiple_needs_in_query_order_deduped(self):
        self.assertEqual(
            self.codes("diapers and food and diapers"),
            ["diapers_baby_supplies", "food_pantry_groceries"])

    def test_residual_tokens_are_names_and_places(self):
        r = expand_query("Salvation Army rent in Eden")
        self.assertEqual(r["codes"], ["rental_assistance"])
        self.assertEqual(r["tokens"], ["salvation", "army", "eden"])
        # Consumed phrase words must not text-match other doors.
        self.assertEqual(expand_query("food stamps")["tokens"], [])
        self.assertEqual(expand_query("women shelter")["tokens"],
                         ["women"])

    def test_zip_extracted_not_a_token(self):
        r = expand_query("food 27288")
        self.assertEqual(r["zip"], "27288")
        self.assertEqual(r["tokens"], [])


class Intents(unittest.TestCase):
    def test_intents(self):
        self.assertIn("tonight",
                      expand_query("sleep tonight")["intents"])
        self.assertIn("24_7",
                      expand_query("24/7 detox")["intents"])
        self.assertIn("24_7",
                      expand_query("detox 24 hours")["intents"])
        self.assertIn("winter",
                      expand_query("freezing, code blue")["intents"])
        self.assertIn("open_now",
                      expand_query("food pantry right now")["intents"])
        self.assertIn("same_day",
                      expand_query("diapers today")["intents"])
        self.assertIn("tonight",
                      expand_query("2am homeless")["intents"])

    def test_no_intent_invented(self):
        self.assertEqual(expand_query("rent")["intents"], [])
        # Shelter alone is not a winter or tonight claim.
        self.assertEqual(expand_query("shelter")["intents"], [])

    def test_intent_words_not_residual_tokens(self):
        self.assertEqual(
            expand_query("detox right now tonight")["tokens"], [])


class Typos(unittest.TestCase):
    def test_edit_distance(self):
        self.assertEqual(edit_distance("", ""), 0)
        self.assertEqual(edit_distance("shelter", "shelter"), 0)
        self.assertEqual(edit_distance("shleter", "shelter"), 1)
        self.assertEqual(edit_distance("sheltar", "shelter"), 1)
        self.assertEqual(edit_distance("kitten", "sitting"), 3)

    def test_confident_typos_corrected_with_suggestion(self):
        r = expand_query("sheltar eden")
        self.assertEqual(r["codes"], ["emergency_shelter"])
        self.assertEqual(r["suggestion"], "shelter eden")
        self.assertEqual(did_you_mean("vetrans"), "veterans")
        self.assertEqual(expand_query("evicton notice")["codes"],
                         ["eviction_prevention"])
        self.assertEqual(expand_query("grocerys")["codes"],
                         ["food_pantry_groceries"])

    def test_ambiguous_short_and_name_words_left_alone(self):
        # diaperz is one edit from both diaper and diapers.
        self.assertIsNone(did_you_mean("diaperz"))
        self.assertIsNone(did_you_mean("rent"))       # short, known
        self.assertIsNone(did_you_mean("Rockingham county"))
        self.assertIsNone(did_you_mean("Salvation Army"))
        self.assertIsNone(did_you_mean("xhelter"))    # first letter
        self.assertEqual(expand_query("Rockingham")["tokens"],
                         ["rockingham"])

    def test_correct_query_has_no_suggestion(self):
        self.assertIsNone(did_you_mean("food pantry tonight"))


class Contract(unittest.TestCase):
    def test_shape_and_empty(self):
        for q in ("", None, "   ", "!!!"):
            r = expand_query(q)
            self.assertEqual(
                set(r), {"tokens", "codes", "intents", "suggestion",
                         "corrections", "phrases", "zip", "original"})
            self.assertEqual(r["codes"], [])
            self.assertIsNone(r["suggestion"])

    def test_bounded_input(self):
        r = expand_query("shelter " * 500)
        self.assertLessEqual(len(r["original"]), 300)
        self.assertEqual(r["codes"], ["emergency_shelter"])

    def test_case_punctuation_and_accents(self):
        self.assertEqual(
            expand_query("LIGHTS CUT OFF!!")["codes"],
            ["power_bill_help"])
        self.assertEqual(expand_query("can't afford medicine")
                         ["codes"],
                         ["pharmacy_prescription_help"])

    def test_every_emitted_code_is_known(self):
        emitted = set()
        for codes in sq._PHRASES.values():
            emitted.update(codes)
        emitted.update(sq._WORDS.values())
        self.assertTrue(emitted <= sq.KNOWN_CODES, emitted)

    def test_codes_exist_in_config_text(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "config.py")
        if not os.path.exists(path):
            self.skipTest("config.py not beside this test")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        block = text.split("HELP_TYPES = {", 1)[1].split("\n}", 1)[0]
        in_config = set(re.findall(r'^\s+"([a-z_]+)":', block,
                                   re.MULTILINE))
        self.assertTrue(in_config, "could not parse HELP_TYPES")
        self.assertEqual(sq.KNOWN_CODES, in_config)


if __name__ == "__main__":
    unittest.main()
