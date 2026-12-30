"""The Dec 30, 2026 kinds (Melanie, from the what's-missing
audit): haircuts, credit counseling, youth mentoring,
court-ordered community service, Medicare counseling,
notary help, mediation, health insurance enrollment help,
and home-delivered meals split out of hot meals.

Run: python3 -m unittest test_new_kinds -v
No Flask, no network, no seed: classifier, search synonyms,
and the stored-row gain-on-read on a throwaway database.
"""

import sqlite3
import unittest

import config
import help_types as ht
from search_quality import expand_query

NEW = {
    "haircuts": "Haircuts",
    "credit_counseling": "Credit Counseling",
    "youth_mentoring": "Youth Mentoring",
    "community_service_placement":
        "Court-Ordered Community Service",
    "medicare_counseling": "Medicare Counseling",
    "notary_help": "Notary Help",
    "mediation": "Mediation",
    "health_insurance_enrollment":
        "Health Insurance Enrollment Help",
    "home_delivered_meals": "Home-Delivered Meals",
}


def derive(description, name="Test Place", category="other",
           **extra):
    row = {"name": name, "category": category,
           "description": description}
    row.update(extra)
    return ht.derive_help_types(row)


class LabelsAndConfig(unittest.TestCase):
    def test_labels(self):
        for code, label in NEW.items():
            with self.subTest(code=code):
                self.assertEqual(config.HELP_TYPES[code], label)

    def test_kinds_count(self):
        # 116 kinds before Dec 30, 2026, plus these nine.
        self.assertEqual(len(config.HELP_TYPES), 125)


class HomeDeliveredMeals(unittest.TestCase):
    def test_delivered_programs_tag_both(self):
        for text in (
                "Meals on Wheels delivers a hot lunch to "
                "homebound seniors.",
                "Home-delivered meals for older adults who "
                "cannot leave home.",
                "Meal delivery program for homebound "
                "residents, five days a week."):
            with self.subTest(text=text):
                codes = derive(text, category="food")
                self.assertIn("home_delivered_meals", codes)
                # The split is not a move: the meals tag
                # stays.
                self.assertIn("hot_meals", codes)

    def test_meals_you_travel_to_do_not(self):
        for text in (
                "Soup kitchen serving a hot meal at noon.",
                "Congregate meals at the senior center, "
                "weekdays.",
                "Community dinner every Friday night."):
            with self.subTest(text=text):
                self.assertNotIn("home_delivered_meals",
                                 derive(text, category="food"))


class MedicareCounseling(unittest.TestCase):
    def test_ship_programs_tag(self):
        for text in (
                "SHIIP Medicare counseling by appointment.",
                "Free Medicare counseling (SHIIP) for people "
                "turning 65.",
                "Health insurance counseling (SHIIP) and "
                "caregiver support.",
                "A designated SHIIP site for Medicare "
                "decision help.",
                "VICAP offers free Medicare counseling "
                "through the Area Agency on Aging."):
            with self.subTest(text=text):
                self.assertIn("medicare_counseling",
                              derive(text))

    def test_medicare_alone_does_not(self):
        for text in (
                "Clinic accepting Medicare and Medicaid.",
                "Help applying for Medicaid and Medicare "
                "benefits at the DSS office.",
                "Medicare-certified home health agency."):
            with self.subTest(text=text):
                self.assertNotIn("medicare_counseling",
                                 derive(text))


class HealthInsuranceEnrollment(unittest.TestCase):
    def test_navigators_tag(self):
        for text in (
                "Free, unbiased health insurance navigators. "
                "Help with HealthCare.gov Marketplace "
                "coverage and special enrollment.",
                "Certified application counselors help you "
                "enroll in a health plan.",
                "Marketplace enrollment help at the health "
                "center, free."):
            with self.subTest(text=text):
                self.assertIn("health_insurance_enrollment",
                              derive(text))

    def test_other_navigators_do_not(self):
        for text in (
                "Kinship navigator program for grandparents "
                "raising grandchildren.",
                "Patient navigator helps you keep your "
                "doctor appointments.",
                "Housing navigator for people leaving "
                "shelter."):
            with self.subTest(text=text):
                self.assertNotIn("health_insurance_enrollment",
                                 derive(text))


class CreditCounseling(unittest.TestCase):
    def test_credit_agencies_tag(self):
        for text in (
                "Free consumer credit counseling - help with "
                "budgeting, debt and money management.",
                "Credit counseling and a debt management "
                "plan for families behind on bills.",
                "An NFCC member agency offering credit "
                "counseling."):
            with self.subTest(text=text):
                self.assertIn("credit_counseling",
                              derive(text))

    def test_credit_counseling_is_not_mental_health(self):
        codes = derive("Free consumer credit counseling for "
                       "residents behind on their bills.")
        self.assertNotIn("mental_health", codes)

    def test_classes_and_homebuyer_programs(self):
        # A class about reading a credit report is not the
        # counseling service itself.
        self.assertNotIn("credit_counseling", derive(
            "Budgeting classes and help reading a credit "
            "report."))
        # A homebuyer program whose own words also offer
        # credit counseling does carry the tag -- the
        # counseling is a real service it offers, next to
        # the homebuyer help.
        self.assertIn("credit_counseling", derive(
            "Lease to purchase homeownership program with "
            "budget and credit counseling."))


class Mediation(unittest.TestCase):
    def test_mediation_centers_tag(self):
        for text in (
                "Community mediation for neighbor and family "
                "disputes, free.",
                "Free mediation from the city to help "
                "landlords and tenants work out a problem "
                "without going to court.",
                "Mediation services through the Conflict "
                "Resolution Center."):
            with self.subTest(text=text):
                self.assertIn("mediation", derive(text))

    def test_court_words_do_not(self):
        for text in (
                "Legal aid: custody, protective orders and "
                "court help.",
                "Remediation of mold in rental units."):
            with self.subTest(text=text):
                self.assertNotIn("mediation", derive(text))


class CommunityServicePlacement(unittest.TestCase):
    def test_court_ordered_sites_tag(self):
        for text in (
                "A placement site for court-ordered "
                "community service hours.",
                "We accept volunteers completing community "
                "service for probation.",
                "Community service opportunities for people "
                "finishing court hours."):
            with self.subTest(text=text):
                self.assertIn("community_service_placement",
                              derive(text))

    def test_plain_volunteering_does_not(self):
        for text in (
                "Community service and outreach are at the "
                "heart of our church.",
                "Volunteers welcome for our community "
                "service day."):
            with self.subTest(text=text):
                self.assertNotIn("community_service_placement",
                                 derive(text))


class YouthMentoring(unittest.TestCase):
    def test_mentoring_programs_tag(self):
        for text in (
                "Big Brothers Big Sisters matches children "
                "with a mentor.",
                "A one-to-one mentoring program pairing "
                "at-risk youth with an adult volunteer "
                "mentor.",
                "Youth mentoring and tutoring for students "
                "ages 6 to 17.",
                "Mentors and role models for children in "
                "the program."):
            with self.subTest(text=text):
                self.assertIn("youth_mentoring", derive(text))

    def test_adult_mentoring_and_places_do_not(self):
        for text in (
                "Men's mentoring and parenting classes at "
                "the pregnancy center.",
                "Mental health and addiction care in Mentor "
                "for children, teens and adults.",
                "Shelter and a mentoring program for single "
                "women and women with children."):
            with self.subTest(text=text):
                self.assertNotIn("youth_mentoring",
                                 derive(text))


class NotaryHelp(unittest.TestCase):
    def test_library_notary_tags(self):
        for text in (
                "Notary services are provided at no charge "
                "at the main desk.",
                "Free notary public service by appointment.",
                "The library offers notary services free of "
                "charge for patrons."):
            with self.subTest(text=text):
                self.assertIn("notary_help", derive(text))

    def test_bring_a_notarized_paper_does_not(self):
        for text in (
                "Bring a notarized letter from your "
                "landlord with your application.",
                "Applications must be signed and notarized "
                "before you turn them in."):
            with self.subTest(text=text):
                self.assertNotIn("notary_help", derive(text))


class Haircuts(unittest.TestCase):
    def test_cuts_tag(self):
        for text in (
                "Basic needs, showers, haircuts, food and "
                "peer support at the day center.",
                "Free haircuts the first Monday of the "
                "month.",
                "A barber gives free cuts at the mission "
                "on Saturdays."):
            with self.subTest(text=text):
                self.assertIn("haircuts", derive(text))

    def test_barber_school_training_does_not(self):
        self.assertNotIn("haircuts", derive(
            "Workforce training including barbering and "
            "nail technology."))
        self.assertNotIn("haircuts", derive(
            "Courses including phlebotomy, nurse aide, "
            "registered barber and manicurist, plus career "
            "studies."))


class SearchWords(unittest.TestCase):
    def test_fallback_synonyms(self):
        for query, code in (
                ("notary", "notary_help"),
                ("notarized", "notary_help"),
                ("medicare counseling", "medicare_counseling"),
                ("shiip", "medicare_counseling"),
                ("insurance navigator",
                 "health_insurance_enrollment"),
                ("credit counseling", "credit_counseling"),
                ("mediation", "mediation"),
                ("community service hours",
                 "community_service_placement"),
                ("mentoring", "youth_mentoring"),
                ("haircut", "haircuts"),
                ("barber", "haircuts"),
                ("meals on wheels", "home_delivered_meals"),
                ("home delivered meals",
                 "home_delivered_meals")):
            with self.subTest(query=query):
                self.assertIn(code, ht.search_help_types(query))

    def test_precise_search(self):
        cases = {
            "haircut": ["haircuts"],
            "notary": ["notary_help"],
            "mediation": ["mediation"],
            "credit counseling": ["credit_counseling"],
            "medicare counseling": ["medicare_counseling"],
            "community service hours":
                ["community_service_placement"],
            "meals on wheels":
                ["home_delivered_meals", "hot_meals"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(expand_query(query)["codes"],
                                 expected)


class StoredRows(unittest.TestCase):
    def test_stored_row_gains_new_codes_on_read(self):
        self.assertIn("notary_help", ht.help_type_list({
            "name": "County Library", "category": "education",
            "description": "Books and public computers. "
                           "Notary services are free for "
                           "patrons.",
            "help_types": "education_ged"}))
        self.assertIn("home_delivered_meals",
                      ht.help_type_list({
                          "name": "Senior Services",
                          "category": "food",
                          "description": "Meals on Wheels for "
                                         "homebound seniors.",
                          "help_types": "hot_meals"}))
        # And a stored row whose words only touch the topic
        # gains nothing.
        self.assertNotIn("notary_help", ht.help_type_list({
            "name": "Housing Office", "category": "housing",
            "description": "Bring a notarized letter with "
                           "your application.",
            "help_types": "rental_assistance"}))

    def test_backfill_derives_new_kinds_for_blank_rows(self):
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
                 "Notary services free for patrons.", "", "",
                 "", ""),
                (2, "Senior Center", "food",
                 "Meals on Wheels and congregate meals.", "",
                 "", "", ""),
                (3, "Pantry", "food",
                 "Food pantry open weekdays.", "", "", "",
                 "")])
        db.commit()
        self.assertGreaterEqual(ht.backfill_help_types(db), 3)
        tags = {r["id"]: r["help_types"] for r in db.execute(
            "SELECT id, help_types FROM resources")}
        self.assertIn("notary_help", tags[1])
        self.assertIn("home_delivered_meals", tags[2])
        self.assertIn("hot_meals", tags[2])
        self.assertNotIn("notary_help", tags[3])
        self.assertEqual(ht.backfill_help_types(db), 0)
        db.close()


if __name__ == "__main__":
    unittest.main()
