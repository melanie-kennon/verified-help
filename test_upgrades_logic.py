"""Standalone tests for upgrades.py (no app, database files, or network).

Run:  python3 test_upgrades_logic.py
"""
import datetime
import json
import sqlite3
import unittest

import config
import indepth
import situations
import upgrades as u

TODAY = datetime.date(2026, 12, 10)


def row(**kw):
    base = {
        "id": 1, "name": "Example Shelter", "category": "shelter",
        "description": "Emergency shelter for adults.",
        "phone": "336-555-0100", "website": "", "address": "1 Main St",
        "city": "Eden", "county": "Rockingham", "state": "NC",
        "zip": "27288", "hours": "", "last_checked": "2026-12-01",
        "status": "verified", "source": "Organization website",
        "hide_address": 0, "eligibility": "", "intake_how": "",
        "intake_hours": "", "help_types": ["emergency_shelter"],
        "answers_24_7": "", "barriers": {}, "referral_accepts": [],
        "check_method": "", "season_dates": "", "temp_threshold": "",
        "check_in_time": "", "pickup_points": "", "season_status": "",
        "after_hours_phone": "", "referral_phone": "",
        "last_intake": "", "funding_status": "",
    }
    base.update(kw)
    return base


CE = row(id=2, name="Rockingham County Coordinated Entry Access Line",
         description="Coordinated entry for people experiencing "
                     "homelessness and shelter placement.",
         phone="336-555-0111", help_types=["information_referral"])


class CoordinatedEntryTests(unittest.TestCase):
    def test_homeless_types_and_dv_exclusion(self):
        self.assertTrue(u.is_homeless_result(row()))
        self.assertTrue(u.is_homeless_result(row(
            help_types=["warming_station"])))
        self.assertTrue(u.is_homeless_result(CE))
        self.assertFalse(u.is_homeless_result(row(
            category="other", help_types=["rental_assistance"],
            description="Rental assistance.")))
        self.assertFalse(u.is_homeless_result(row(
            category="domestic_violence",
            help_types=["domestic_violence", "emergency_shelter"],
            hide_address=1)))

    def test_shelter_through_ce_is_not_the_door(self):
        shelter = row(description="Emergency shelter. Intake ONLY "
                                  "through Entry Point Durham.",
                      intake_how="Coordinated Entry referral only, "
                                 "no walk-in")
        self.assertFalse(u.is_coordinated_entry(shelter))
        self.assertEqual(u.routing_info(shelter)["code"],
                         "system_required")

    def test_real_name_shapes_and_home_health_rejection(self):
        for name in ("Entry Point Durham",
                     "Homeless Connection Line - Homeward",
                     "Centralized Housing Intake - Western Virginia "
                     "Continuum of Care",
                     "Foothills Housing Network - Central Entry "
                     "(Coordinated Entry)"):
            self.assertTrue(u.is_coordinated_entry(row(
                name=name, description="Homeless shelter and housing "
                                       "referrals.",
                help_types=["information_referral"])), name)
        self.assertFalse(u.is_coordinated_entry(row(
            name="Sentara Home Care Services", category="home_health",
            description="Home health agency.",
            intake_how="Central intake: call us.",
            help_types=["home_health"])))

    def test_exact_county_best_first_or_none(self):
        no_phone = dict(CE, id=3, phone="", name="A Coordinated Entry")
        other = dict(CE, id=4, county="Caswell")
        removed = dict(CE, id=5, status="removed")
        found = u.coordinated_entry_for(
            [no_phone, other, removed, CE], "nc", "Rockingham County")
        self.assertEqual([r["id"] for r in found], [2, 3])
        self.assertIsNone(u.coordinated_entry_for(
            [other], "NC", "Rockingham"))
        msg = u.coordinated_entry_missing_message("NC", "Rockingham")
        self.assertIn("does not mean no system exists", msg)
        self.assertIn("211", msg)

    def test_routing_explicit_only(self):
        self.assertEqual(u.routing_info(row())["code"], "unknown")
        self.assertEqual(u.routing_info(row(
            barriers={"walk_in": "yes"}))["code"], "walk_in")
        self.assertEqual(u.routing_info(row(
            barriers={"referral_required": "yes"}))["code"],
            "system_required")
        mixed = row(intake_how="Coordinated Entry referral only, or "
                               "walk in after 8:00 PM")
        self.assertEqual(u.routing_info(mixed)["code"], "mixed")
        self.assertIn("still call", u.routing_label(
            row(barriers={"walk_in": "yes"})))
        self.assertEqual(u.routing_info(CE)["code"],
                         "coordinated_entry")


class BenefitsTests(unittest.TestCase):
    def test_verified_official_doors_only(self):
        urls = {d["url"] for d in u.BENEFITS_DOORS}
        self.assertEqual(urls, {
            "https://epass.nc.gov/",
            "https://www.ncdhhs.gov/localDSS",
            "https://www.ncdhhs.gov/divisions/social-services/"
            "energy-assistance",
            "https://medicaid.ncdhhs.gov/apply",
            "https://commonhelp.virginia.gov/",
            "https://www.dss.virginia.gov/localagency/",
            "https://www.dss.virginia.gov/relief/ea/",
            "https://coverva.dmas.virginia.gov/apply/how-to-apply/",
        })
        self.assertTrue(all(d["verified_on"] == "2026-12-10"
                            for d in u.BENEFITS_DOORS))
        self.assertTrue(all("decides eligibility" in d["caution"]
                            for d in u.BENEFITS_DOORS))
        self.assertTrue(all("check the official" in
                            d["what_to_bring"].lower()
                            for d in u.BENEFITS_DOORS))

    def test_doors_for(self):
        self.assertEqual([d["slug"] for d in u.doors_for("NC", "SNAP")],
                         ["nc-epass", "nc-local-dss"])
        self.assertIn("va-energy",
                      [d["slug"] for d in u.doors_for("va", "power bill")])
        self.assertIn("nc-energy",
                      [d["slug"] for d in u.doors_for("NC", "LIEAP")])
        self.assertEqual(u.doors_for("SC", "snap"), [])
        self.assertEqual(u.doors_for("NC", "lottery"), [])
        copy = u.doors_for("NC")[0]
        copy["name"] = "changed"
        self.assertNotEqual(u.doors_for("NC")[0]["name"], "changed")


class SeasonTests(unittest.TestCase):
    def test_parse_dates_conservative(self):
        self.assertEqual(
            u.parse_season_dates("Nov 1, 2026-Feb 28, 2027"),
            (datetime.date(2026, 11, 1), datetime.date(2027, 2, 28)))
        self.assertEqual(
            u.parse_season_dates("December 1, 2026 - March 31, 2027 "
                                 "Hypothermia Program")[1],
            datetime.date(2027, 3, 31))
        for text in ("Winter 2026-27, mid-November-mid-March",
                     "Opened November 1, 2026; end not published",
                     "Nov 1, 2026-Mar 31, 2027; warming Dec 1, 2026",
                     "Mar 31, 2027-Nov 1, 2026", ""):
            self.assertIsNone(u.parse_season_dates(text), text)

    def test_temp_explicit_only(self):
        self.assertEqual(u.temp_thresholds_f(
            "White Flag: 32F or below, or 35F or below with rain"),
            [32, 35])
        self.assertEqual(u.temp_thresholds_f(
            "Code Purple: 32F or below, or 33-40F with precipitation"),
            [32, 33, 40])
        self.assertEqual(u.temp_threshold_f(
            "Opens 50F or below (supersedes older 38/40F figures)"), 50)
        self.assertEqual(u.temp_thresholds_f(
            "Opens 50F or below (supersedes older 38/40F figures)"),
            [50])
        for text in ("Nightly in season", "exact threshold not published",
                     "below freezing", ""):
            self.assertIsNone(u.temp_threshold_f(text), text)

    def test_calendar_groups_and_dv_address_never_copied(self):
        rows = [
            row(id=1, name="Confirmed Winter", help_types=["winter_shelter"],
                season_status="2026-27 confirmed",
                season_dates="Nov 1, 2026-Feb 28, 2027",
                temp_threshold="32F or below"),
            row(id=2, name="Old Winter", help_types=["warming_station"],
                season_status="last season — call to confirm"),
            row(id=3, name="City Cooling Center", category="other",
                description="Cooling center in extreme heat.",
                help_types=["other_help"]),
            row(id=4, name="Cooling Bill Help", category="utility_help",
                description="Help paying cooling bills.",
                help_types=["gas_heating_cooling_help"]),
            row(id=5, name="School Summer Meals", category="food",
                description="Summer meals for children.",
                help_types=["hot_meals"]),
            row(id=6, name="Confidential Winter DV",
                category="domestic_violence", hide_address=1,
                address="SECRET STREET", help_types=["winter_shelter"],
                season_status="2026-27 confirmed"),
            row(id=7, name="Removed", status="removed",
                help_types=["winter_shelter"],
                season_status="2026-27 confirmed"),
        ]
        cal = u.calendar_entries(rows, TODAY)
        self.assertEqual(cal["counts"], {
            "winter_confirmed": 2, "winter_call_to_confirm": 1,
            "cooling": 1, "summer_meals": 1})
        first = [e for e in cal["groups"]["winter_confirmed"]
                 if e["id"] == 1][0]
        self.assertEqual(first["window"], "within published dates")
        self.assertTrue(first["call_first"])
        self.assertFalse(cal["groups"]["cooling"][0]["confirmed"])
        self.assertNotIn("SECRET STREET", json.dumps(cal))
        self.assertNotIn("address", json.dumps(cal))


class ModeTests(unittest.TestCase):
    def test_modes_use_real_slugs_and_codes(self):
        self.assertEqual(set(u.MODES), {"patrol", "ems", "jail-release",
                                        "er-discharge", "school",
                                        "library", "peer-support",
                                        "social-worker",
                                        "victim-advocate", "clergy",
                                        "veterans", "aging-disability"})
        for mode in u.MODES.values():
            self.assertTrue(set(mode["situation_slugs"])
                            <= set(situations.SITUATIONS))
            self.assertTrue(set(mode["help_types"])
                            <= set(config.HELP_TYPES))
            referral = mode["suggested_filters"]["referral"]
            self.assertTrue(referral == ""
                            or referral in indepth.REFERRAL_SOURCES)
            self.assertTrue(set(mode["suggested_filters"]["barriers"])
                            <= set(indepth.BARRIERS))
            self.assertTrue(mode["steps"])
            self.assertIn("optional", mode["filter_warning"])
        self.assertEqual(u.mode_by_slug("PATROL")["slug"], "patrol")
        self.assertIsNone(u.mode_by_slug("spaceship"))


class ChangeTests(unittest.TestCase):
    def test_added_removed_changed_no_address_or_client(self):
        old = [row(id=1), row(id=2, name="Gone Pantry",
                              category="food", help_types=["hot_meals"])]
        new = [row(id=1, phone="336-555-0199", hours="Mon-Fri 9am-5pm",
                   season_status="2026-27 confirmed",
                   address="SECRET STREET",
                   category="domestic_violence", hide_address=1,
                   last_checked="2026-12-10", source="New source"),
               row(id=3, name="New Pantry", category="food",
                   help_types=["hot_meals"])]
        entries = u.change_alerts(old, new, state="NC",
                                  county="Rockingham County")
        kinds = {(e["kind"], e["field"]) for e in entries}
        self.assertIn(("added", None), kinds)
        self.assertIn(("removed", None), kinds)
        self.assertIn(("changed", "phone"), kinds)
        self.assertIn(("changed", "hours"), kinds)
        self.assertIn(("changed", "season_status"), kinds)
        self.assertNotIn(("changed", "last_checked"), kinds)
        self.assertNotIn("SECRET STREET", json.dumps(entries))
        self.assertEqual(u.change_alerts(old, new, county="Caswell"), [])

    def test_seed_fallback_identity_documented_by_behavior(self):
        a = row(id=None)
        b = row(id=None, phone="336-555-0199")
        self.assertEqual({e["kind"] for e in u.change_alerts([a], [b])},
                         {"added", "removed"})
        self.assertEqual(u.diff_snapshots(u.snapshot_listings([a]),
                                          u.snapshot_listings([dict(a)])),
                         [])


class ProofTrustQueueTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            row(id=1, name="Winter", help_types=["winter_shelter"],
                season_status="2026-27 confirmed",
                check_method="phone", last_checked="2026-12-05",
                barriers={"walk_in": "yes", "pets": "no"},
                referral_accepts=["police"]),
            row(id=2, name="Shelter", last_checked="2026-08-01",
                check_method="website"),
            row(id=3, name="Pantry", category="food",
                help_types=["food_pantry_groceries"], source="",
                last_checked="", check_method="phone"),
            row(id=4, name="Removed", status="removed"),
        ]

    def test_county_proof_recorded_counts_only(self):
        proof = u.county_proof(self.rows, TODAY)
        self.assertEqual(proof["total"], 3)
        self.assertEqual(proof["excluded_removed"], 1)
        self.assertEqual(proof["phone_checked_with_date"], 1)
        self.assertEqual(proof["phone_checked_this_month"], 1)
        self.assertEqual(proof["website_checked_with_date"], 1)
        self.assertEqual(proof["winter_confirmed"], 1)
        self.assertEqual(proof["barriers_filled_listings"], 1)
        self.assertEqual(proof["barrier_fields_filled"], 2)
        self.assertEqual(proof["stale_over_90_days"], 1)
        self.assertEqual(proof["source_and_date_coverage"]["count"], 2)
        self.assertNotIn("competitor", json.dumps(proof).lower()
                         .replace("no competitor", ""))

    def test_trust_labels_and_stale(self):
        self.assertTrue(u.is_stale(self.rows[1], TODAY))
        self.assertFalse(u.is_stale(self.rows[2], TODAY))
        self.assertEqual(u.freshness_status(self.rows[2], TODAY),
                         "date_not_recorded")
        self.assertIn("Phone-checked, last checked 2026-12-05",
                      u.source_date_label(self.rows[0], TODAY))
        self.assertIn("Source not recorded",
                      u.source_date_label(self.rows[2], TODAY))
        self.assertIn("check method not recorded",
                      u.source_date_label(row(), TODAY))
        self.assertIn("can buy ranking", u.NO_PAID_PLACEMENT)
        self.assertIn("within 48 hours", u.CORRECTION_SLA)
        self.assertIn("only when it can", u.CORRECTION_SLA)

    def test_phone_queue_tonight_oldest_and_recent_skip(self):
        rows = self.rows + [
            row(id=5, name="Old Winter", help_types=["warming_station"],
                last_checked="2026-01-01", phone=""),
            row(id=6, name="DV Hotline", category="domestic_violence",
                help_types=["domestic_violence"], hide_address=1,
                address="SECRET STREET", last_checked="2026-01-01"),
            row(id=7, name="Crisis", category="mental_health",
                help_types=["crisis_suicide_help"], answers_24_7="yes",
                last_checked="2026-02-01"),
            row(id=8, name="Meals", category="food",
                help_types=["hot_meals"], last_checked="2025-01-01"),
        ]
        queue = u.phone_check_queue(rows, TODAY)
        self.assertEqual(queue[0]["name"], "Old Winter")
        self.assertTrue(queue[0]["needs_phone_number"])
        self.assertNotIn("Winter", [e["name"] for e in queue
                                    if e["id"] == 1])
        self.assertLess([e["id"] for e in queue].index(6),
                        [e["id"] for e in queue].index(8))
        self.assertNotIn("SECRET STREET", json.dumps(queue))
        full = u.phone_check_queue(rows, TODAY,
                                   include_recent_phone_checks=True)
        self.assertIn(1, [e["id"] for e in full])


class RowShapeTests(unittest.TestCase):
    def test_sqlite_row_and_json_text_fields(self):
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute(
            "CREATE TABLE r (id INTEGER, name TEXT, category TEXT, "
            "description TEXT, phone TEXT, county TEXT, state TEXT, "
            "status TEXT, source TEXT, last_checked TEXT, "
            "check_method TEXT, help_types TEXT, barriers TEXT, "
            "referral_accepts TEXT, season_status TEXT, "
            "season_dates TEXT, temp_threshold TEXT, hours TEXT, "
            "intake_how TEXT, eligibility TEXT, intake_hours TEXT)")
        conn.execute(
            "INSERT INTO r VALUES (1,'Winter Shelter','shelter',"
            "'Winter shelter','336-555-0100','Rockingham','NC',"
            "'verified','County page','2026-12-01','website',"
            "'winter_shelter','{\"walk_in\": \"yes\"}','[\"police\"]',"
            "'2026-27 confirmed','Nov 1, 2026-Feb 28, 2027',"
            "'32F or below','','','','')")
        dbrow = conn.execute("SELECT * FROM r").fetchone()
        self.assertTrue(u.is_homeless_result(dbrow))
        self.assertEqual(u.routing_info(dbrow)["code"], "walk_in")
        self.assertEqual(u.calendar_entries([dbrow], TODAY)
                         ["counts"]["winter_confirmed"], 1)
        self.assertEqual(u.county_proof([dbrow], TODAY)
                         ["barrier_fields_filled"], 1)
        conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
