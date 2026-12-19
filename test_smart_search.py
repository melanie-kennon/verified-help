"""Standalone tests for smart_search.py, the sentence parser
behind 'Tell us what you need'.

Run: python3 -m unittest test_smart_search -v
No Flask, no database, no network.  Places are a small fixture
shaped exactly like the vocabulary app.py builds from the
listings themselves.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from smart_search import parse_need

PLACES = [
    {"name": "Rockingham", "kind": "county", "state": "NC"},
    {"name": "Guilford", "kind": "county", "state": "NC"},
    {"name": "Eden", "kind": "city", "county": "Rockingham",
     "state": "NC"},
    {"name": "Reidsville", "kind": "city", "county": "Rockingham",
     "state": "NC"},
    {"name": "Greensboro", "kind": "city", "county": "Guilford",
     "state": "NC"},
    {"name": "Danville", "kind": "city", "county": "Danville City",
     "state": "VA"},
]


def parse(q):
    return parse_need(q, PLACES)


class Needs(unittest.TestCase):
    def test_one_need_one_place(self):
        r = parse("Food tonight in Greensboro")
        self.assertEqual(r["needs"], ["food_pantry_groceries"])
        self.assertEqual(r["location"]["name"], "Greensboro")
        self.assertEqual(r["location"]["kind"], "place")
        self.assertTrue(r["urgent"])
        self.assertIn("tonight", r["intents"])
        self.assertTrue(r["understood"])

    def test_several_needs_in_sentence_order(self):
        r = parse("I need diapers and food and help with rent in Eden")
        self.assertEqual(r["needs"], ["diapers_baby_supplies",
                                      "food_pantry_groceries",
                                      "rental_assistance"])
        self.assertEqual(r["location"]["name"], "Eden")

    def test_power_bill_sentence(self):
        r = parse("Help paying a power bill in Eden")
        self.assertEqual(r["needs"], ["power_bill_help"])
        self.assertEqual(r["location"]["name"], "Eden")
        self.assertEqual(r["state"], "NC")

    def test_ride_sentence_maps_to_transportation(self):
        r = parse("A ride to a doctor appointment in Danville")
        self.assertIn("transportation", r["needs"])
        self.assertEqual(r["location"]["name"], "Danville")
        self.assertEqual(r["state"], "VA")

    def test_urgent_needs_come_first(self):
        # Mentioned food first, but the sentence says tonight:
        # a bed outranks a pantry in the group order.
        r = parse("food and a place to sleep tonight in Eden")
        self.assertEqual(r["needs"][0], "emergency_shelter")
        self.assertIn("food_pantry_groceries", r["needs"])
        self.assertTrue(r["urgent"])

    def test_no_urgency_keeps_sentence_order(self):
        r = parse("food and shelter in Eden")
        self.assertEqual(r["needs"], ["food_pantry_groceries",
                                      "emergency_shelter"])
        self.assertFalse(r["urgent"])


class Places(unittest.TestCase):
    def test_county_word_marks_a_county(self):
        r = parse("Shelter for a family in Rockingham County")
        self.assertEqual(r["needs"], ["emergency_shelter"])
        self.assertEqual(r["location"]["name"], "Rockingham")
        self.assertEqual(r["location"]["kind"], "county")

    def test_bare_county_name_still_a_place(self):
        r = parse("rent help in Rockingham")
        self.assertEqual(r["location"]["name"], "Rockingham")

    def test_zip_wins_and_is_not_a_token(self):
        r = parse("rent help near 27288")
        self.assertEqual(r["zip"], "27288")
        self.assertEqual(r["needs"], ["rental_assistance"])
        self.assertNotIn("27288", r["tokens"])

    def test_full_state_name(self):
        r = parse("food in North Carolina")
        self.assertEqual(r["state"], "NC")
        self.assertIsNone(r["location"])

    def test_place_words_leave_the_tokens(self):
        r = parse("Salvation Army food in Eden")
        self.assertIn("salvation", r["tokens"])
        self.assertIn("army", r["tokens"])
        self.assertNotIn("eden", r["tokens"])

    def test_misspelled_place_matched_to_a_real_one(self):
        r = parse("food in greensbro")
        self.assertEqual(r["location"]["name"], "Greensboro")
        self.assertEqual(r["place_correction"],
                         ("greensbro", "Greensboro"))

    def test_unknown_place_is_not_guessed(self):
        r = parse("food in springfield")
        self.assertIsNone(r["location"])
        self.assertIsNone(r["place_correction"])


class SafetyAndFallback(unittest.TestCase):
    def test_dv_shelter_is_dv_only(self):
        r = parse("domestic violence shelter in Eden")
        self.assertEqual(r["needs"], ["domestic_violence"])

    def test_misspelled_need_is_corrected(self):
        r = parse("sheltar in Eden")
        self.assertEqual(r["needs"], ["emergency_shelter"])
        self.assertIsNotNone(r["suggestion"])

    def test_gibberish_yields_no_needs(self):
        # Gibberish words stay as name tokens (an organisation
        # name looks the same to the parser), but no need is
        # ever guessed from them, so the route falls back to
        # the normal keyword search.
        r = parse("asdf qwer zxcv")
        self.assertEqual(r["needs"], [])
        self.assertIsNone(r["location"])

    def test_stop_words_only_is_not_understood(self):
        r = parse("the and of")
        self.assertFalse(r["understood"])
        self.assertEqual(r["needs"], [])

    def test_empty_input(self):
        for q in ("", None, "   "):
            r = parse_need(q, PLACES)
            self.assertFalse(r["understood"])
            self.assertEqual(r["needs"], [])
            self.assertIsNone(r["location"])

    def test_every_emitted_code_is_known(self):
        import search_quality as sq
        for q in ("food and shelter tonight in Eden",
                  "diapers, rent, power bill in Greensboro",
                  "a ride and a meal in Danville"):
            for code in parse(q)["needs"]:
                self.assertIn(code, sq.KNOWN_CODES)


if __name__ == "__main__":
    unittest.main()
