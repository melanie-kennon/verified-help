"""Conservative plain-language search expansion for Verified Aid.

Pure standard library, no database, no Flask, no I/O.  This module
answers one question: what did the professional probably mean by
this short query?  It never decides that a listing offers a kind
of help -- the listing's own verified ``help_types`` tags do that.

Interface for ``app.py``
------------------------
>>> expand_query("lights cut off tonight")["codes"]
['power_bill_help']

``expand_query(q)`` always returns a dict with:

``tokens``
    Residual content words, in order, after stop words, intent
    words, a 5-digit ZIP, and words consumed by a recognised help
    phrase are removed.  These are the words worth matching
    against a listing's name or place ("Salvation Army", "Eden").
    A recognised phrase is carried by ``codes`` instead, so
    "food stamps" does not also text-match every food pantry.
``codes``
    Help-type codes from ``config.HELP_TYPES``, in the order the
    query mentioned them, de-duplicated.  Topics, not an AND
    filter: "veteran needs rent" returns both topics and the
    caller should rank listings matching both first.
``intents``
    Any of ``"tonight"``, ``"open_now"``, ``"24_7"``,
    ``"same_day"``, ``"winter"``, ``"after_hours"``.  Hints for
    ranking and for offering the Right Now filters; they must
    never silently hide listings whose hours are unpublished.
``suggestion``
    A "did you mean" query string when a typo was corrected,
    else ``None``.  Show it; do not pretend the user typed it.
``corrections``  ``{typed: corrected}`` for the same purpose.
``phrases``      Recognised help phrases, for "showing: ..." UI.
``zip``          A 5-digit ZIP found in the query, else ``""``.
``original``     The query as given (stringified, stripped).

Suggested integration (parent owns app.py): use ``codes`` when
non-empty and only fall back to ``help_types.search_help_types``
when this module found nothing.  Unioning the two re-introduces
the broadening this module exists to avoid (the regex rules map
the "food" in "food stamps" to pantries and the "shelter" in
"domestic violence shelter" to general emergency shelter).
When ``codes`` is non-empty, a listing should need a code match
or a name match on ``tokens`` -- a description substring alone
should not keep it in the results.

Safety / no dangerous broadening
--------------------------------
- Longest phrase wins and consumes its words: "domestic violence
  shelter" is domestic violence only, never general shelter;
  "food stamps" is benefits only; "gas bill" is heating while
  "gas voucher" is transportation; bare "gas" and bare "housing"
  map to nothing, because guessing would mislead.
- The one deliberate umbrella is an explicit "utility bill/help",
  which really can mean power, heating, or water.
- Typos: only words of 5+ letters, same first letter, edit
  distance 1 (2 only for 7+ letters), and only when exactly one
  vocabulary word is closest.  Names and places are therefore
  almost never rewritten, and an ambiguous typo is left alone.
- Nothing here knows or returns an address, and no intent turns
  unknown hours into open or closed.
"""

import re
import unicodedata

__all__ = ["expand_query", "did_you_mean", "edit_distance",
           "KNOWN_CODES", "INTENTS"]

# Verified against config.HELP_TYPES on 2026-12-30 (125 codes).
# Embedded rather than imported so this module stays pure and
# testable alone; test_search_quality.py re-checks the subset
# against config.py's text when that file is beside it.
KNOWN_CODES = frozenset({
    "food_pantry_groceries", "hot_meals", "food_benefits",
    "clothing", "blankets_warm_gear", "emergency_shelter",
    "winter_shelter", "street_outreach",
    "warming_station", "transitional_housing",
    "permanent_affordable_housing", "rental_assistance",
    "mortgage_assistance", "eviction_prevention",
    "power_bill_help", "gas_heating_cooling_help",
    "water_sewer_bill_help", "phone_internet_help",
    "wifi_computers_charging",
    "emergency_financial_help", "public_benefits",
    "veterans_services", "seniors_aging_services",
    "disability_services", "kids_with_disabilities",
    "medical_care", "dental_care",
    "vision_care", "pharmacy_prescription_help",
    "pregnancy_maternal", "home_health", "hospice",
    "mental_health", "crisis_suicide_help", "addiction_treatment",
    "detox", "recovery_housing_support", "domestic_violence",
    "sexual_assault", "human_trafficking", "legal_aid",
    "childcare", "diapers_baby_supplies", "education_ged",
    "job_training", "employment", "transportation",
    "furniture_household_goods", "hygiene_showers_laundry",
    "home_repair_weatherization", "car_repair", "id_documents",
    "tax_help", "reentry", "immigrant_refugee_services",
    "youth_services", "family_support_case_management",
    "disaster_relief", "holiday_school_supplies", "pet_help",
    "burial_funeral_help", "support_groups",
    "information_referral", "second_chance_housing",
    "grants_nonprofits_churches", "caregiver_respite",
    "expungement", "childcare_subsidy", "fair_chance_employment",
    "period_supplies", "hearing_help", "medical_equipment_loans",
    "mail_voicemail_help", "leaving_foster_care",
    "address_confidentiality", "work_clothes_tools",
    "computers_to_keep", "pet_fostering_boarding",
    "medical_respite", "representative_payee", "storage_help",
    "kinship_care", "quit_smoking_help", "assistive_technology",
    "hiv_aids_services", "family_planning", "car_seat_help",
    "hospital_lodging", "peer_warmline", "gambling_help",
    "eating_disorder_help", "incarcerated_families",
    "service_animal_help", "emergency_vouchers",
    "household_maintenance_chores", "errands_logistics", "moving_heavy_lifting", "caregiving_support", "device_troubleshooting", "online_navigation_scams", "administrative_paperwork", "job_career_prep", "budgeting_bills", "meal_prep_nutrition", "health_advocacy", "major_life_changes", "companionship", "accountability_motivation", "decision_making_support", "after_a_death", "no_insurance_help", "noise_crowd_buffers", "physical_stability_escort", "audio_translation_hearing", "color_visual_checks",
    "home_delivered_meals", "medicare_counseling",
    "health_insurance_enrollment", "credit_counseling",
    "mediation", "community_service_placement",
    "youth_mentoring", "notary_help", "haircuts",
    "other_help",
})

INTENTS = ("tonight", "open_now", "24_7", "same_day", "winter",
           "after_hours")

# Phrase (normalised, space-joined) -> codes.  What professionals
# and the people in front of them actually say, not directory
# labels alone.  Keep entries specific: a phrase that could mean
# two different doors should usually be left unmapped.
_PHRASES = {
    "aa meeting": ("support_groups",),
    "aa meetings": ("support_groups",),
    "a a meeting": ("support_groups",),
    "alcoholics anonymous": ("support_groups",),
    "na meeting": ("support_groups",),
    "na meetings": ("support_groups",),
    "narcotics anonymous": ("support_groups",),
    "al anon": ("support_groups",),
    "nar anon": ("support_groups",),
    "12 step": ("support_groups",),
    "twelve step": ("support_groups",),
    "smart recovery": ("support_groups",),
    "celebrate recovery": ("support_groups",),
    "codependents anonymous": ("support_groups",),
    "co dependents anonymous": ("support_groups",),
    "overeaters anonymous": ("support_groups",),
    "gamblers anonymous": ("support_groups",),
    "gambling meeting": ("support_groups",),
    "adult children of alcoholics": ("support_groups",),
    "aca meeting": ("support_groups",),
    "nami support group": ("support_groups",),
    "nami connection": ("support_groups",),
    "family support group": ("support_groups",),
    "depression and bipolar support": ("support_groups",),
    "grief share": ("support_groups",),
    "grief support": ("support_groups",),
    "recovery meeting": ("support_groups",),
    "recovery meetings": ("support_groups",),
    "oa meeting": ("support_groups",),
    "ga meeting": ("support_groups",),
    "coda meeting": ("support_groups",),
    "support groups": ("support_groups",),
    "meetings": ("support_groups",),
    "after a death": ("after_a_death",),
    "someone died": ("after_a_death",),
    "death certificate": ("after_a_death",),
    "no insurance": ("no_insurance_help",),
    "uninsured": ("no_insurance_help",),
    "free clinic": ("no_insurance_help",),
    "leaky faucet": ("household_maintenance_chores",),
    "mowing": ("household_maintenance_chores",),
    "errands": ("errands_logistics",),
    "heavy lifting": ("moving_heavy_lifting",),
    "crisis nursery": ("caregiving_support",),
    "lost password": ("device_troubleshooting",),
    "scam help": ("online_navigation_scams",),
    "paperwork": ("administrative_paperwork",),
    "resume help": ("job_career_prep",),
    "budgeting": ("budgeting_bills",),
    "meal prep": ("meal_prep_nutrition",),
    "patient navigator": ("health_advocacy",),
    "downsizing": ("major_life_changes",),
    "lonely": ("companionship",),
    "workout partner": ("accountability_motivation",),
    "second opinion": ("decision_making_support",),
    "sensory friendly": ("noise_crowd_buffers",),
    "hard of hearing": ("audio_translation_hearing",),
    "colorblind": ("color_visual_checks",),
    "low vision": ("color_visual_checks",),
    "second chance housing": ("second_chance_housing",),
    "grants for nonprofits": ("grants_nonprofits_churches",),
    "grants for churches": ("grants_nonprofits_churches",),
    "caregiver respite": ("caregiver_respite",),
    "respite care": ("caregiver_respite",),
    "record clearing": ("expungement",),
    "child care subsidy": ("childcare_subsidy",),
    "childcare subsidy": ("childcare_subsidy",),
    "fair chance employment": ("fair_chance_employment",),
    "second chance jobs": ("fair_chance_employment",),
    # The Dec 30, 2026 kinds (what's-missing audit).
    "medicare counseling": ("medicare_counseling",),
    "medicare help": ("medicare_counseling",),
    "health insurance enrollment":
        ("health_insurance_enrollment",),
    "insurance navigator": ("health_insurance_enrollment",),
    "marketplace enrollment": ("health_insurance_enrollment",),
    "credit counseling": ("credit_counseling",),
    "debt counseling": ("credit_counseling",),
    "debt management": ("credit_counseling",),
    "mediation": ("mediation",),
    "community service hours":
        ("community_service_placement",),
    "court ordered community service":
        ("community_service_placement",),
    "youth mentoring": ("youth_mentoring",),
    "notary public": ("notary_help",),
    # Blankets / outside / outreach / WiFi (Dec 10, 2026).
    # "wi fi" is how the normaliser reads Wi-Fi.
    "sleeping bag": ("blankets_warm_gear",),
    "sleeping bags": ("blankets_warm_gear",),
    "hand warmers": ("blankets_warm_gear",),
    "warm gear": ("blankets_warm_gear",),
    "keep warm": ("blankets_warm_gear",),
    "street outreach": ("street_outreach",),
    "homeless outreach": ("street_outreach",),
    "encampment outreach": ("street_outreach",),
    "outreach team": ("street_outreach",),
    "outreach teams": ("street_outreach",),
    "staying outside": ("street_outreach", "blankets_warm_gear"),
    "wont go to a shelter": ("street_outreach",
                             "blankets_warm_gear"),
    "wont go to shelter": ("street_outreach",
                           "blankets_warm_gear"),
    "refuses shelter": ("street_outreach", "blankets_warm_gear"),
    "wi fi": ("wifi_computers_charging",),
    "public computers": ("wifi_computers_charging",),
    "computer lab": ("wifi_computers_charging",),
    "phone charging": ("wifi_computers_charging",),
    "charging station": ("wifi_computers_charging",),
    # Shelter / tonight / cold
    "sleep tonight": ("emergency_shelter",),
    "place to sleep": ("emergency_shelter",),
    "nowhere to sleep": ("emergency_shelter",),
    "nowhere to stay": ("emergency_shelter",),
    "nowhere to go": ("emergency_shelter",),
    "living in car": ("emergency_shelter",),
    "living in a car": ("emergency_shelter",),
    "sleeping in car": ("emergency_shelter",),
    "sleeping in a car": ("emergency_shelter",),
    "sleeping outside": ("emergency_shelter",),
    "couch surfing": ("emergency_shelter",),
    "emergency shelter": ("emergency_shelter",),
    "homeless shelter": ("emergency_shelter",),
    "winter shelter": ("winter_shelter",),
    "cold weather shelter": ("winter_shelter",),
    "white flag": ("winter_shelter", "warming_station"),
    "code blue": ("winter_shelter", "warming_station"),
    "warming station": ("warming_station",),
    "warming center": ("warming_station",),
    "warming centre": ("warming_station",),
    "get warm": ("warming_station",),
    "out of the cold": ("warming_station",),
    "transitional housing": ("transitional_housing",),
    "bridge housing": ("transitional_housing",),
    "affordable housing": ("permanent_affordable_housing",),
    "public housing": ("permanent_affordable_housing",),
    "housing authority": ("permanent_affordable_housing",),
    "section 8": ("permanent_affordable_housing",),
    "housing voucher": ("permanent_affordable_housing",),
    # Rent, eviction, bills
    "behind on rent": ("rental_assistance",),
    "rent is due": ("rental_assistance",),
    "rent due": ("rental_assistance",),
    "rent help": ("rental_assistance",),
    "rental assistance": ("rental_assistance",),
    "security deposit": ("rental_assistance",),
    "deposit help": ("rental_assistance",),
    "first month rent": ("rental_assistance",),
    "eviction notice": ("eviction_prevention",),
    "being evicted": ("eviction_prevention",),
    "kicked out": ("eviction_prevention",),
    "lights cut off": ("power_bill_help",),
    "lights shut off": ("power_bill_help",),
    "power cut off": ("power_bill_help",),
    "power shut off": ("power_bill_help",),
    "power disconnected": ("power_bill_help",),
    "electricity cut off": ("power_bill_help",),
    "disconnect notice": ("power_bill_help",),
    "shutoff notice": ("power_bill_help",),
    "power bill": ("power_bill_help",),
    "electric bill": ("power_bill_help",),
    "electricity bill": ("power_bill_help",),
    "light bill": ("power_bill_help",),
    "energy bill": ("power_bill_help",),
    "no heat": ("gas_heating_cooling_help",),
    "heat is out": ("gas_heating_cooling_help",),
    "heating bill": ("gas_heating_cooling_help",),
    "gas bill": ("gas_heating_cooling_help",),
    "fuel oil": ("gas_heating_cooling_help",),
    "heating oil": ("gas_heating_cooling_help",),
    "air conditioning": ("gas_heating_cooling_help",),
    "water bill": ("water_sewer_bill_help",),
    "water cut off": ("water_sewer_bill_help",),
    "water shut off": ("water_sewer_bill_help",),
    "sewer bill": ("water_sewer_bill_help",),
    # Explicit umbrella only.
    "utility bill": ("power_bill_help", "gas_heating_cooling_help",
                     "water_sewer_bill_help"),
    "utility help": ("power_bill_help", "gas_heating_cooling_help",
                     "water_sewer_bill_help"),
    "utilities help": ("power_bill_help",
                       "gas_heating_cooling_help",
                       "water_sewer_bill_help"),
    "house payment": ("mortgage_assistance",),
    "phone bill": ("phone_internet_help",),
    "cell phone": ("phone_internet_help",),
    "internet bill": ("phone_internet_help",),
    "emergency money": ("emergency_financial_help",),
    "emergency funds": ("emergency_financial_help",),
    "help paying bills": ("emergency_financial_help",),
    # Food and basics
    "food stamps": ("food_benefits",),
    "food stamp": ("food_benefits",),
    "ebt card": ("food_benefits",),
    "food pantry": ("food_pantry_groceries",),
    "food bank": ("food_pantry_groceries",),
    "hot meal": ("hot_meals",),
    "hot meals": ("hot_meals",),
    "soup kitchen": ("hot_meals",),
    "meals on wheels": ("home_delivered_meals", "hot_meals"),
    "home delivered meals": ("home_delivered_meals",
                             "hot_meals"),
    "bag lunch": ("hot_meals",),
    "sack lunch": ("hot_meals",),
    "boxed lunch": ("hot_meals",),
    "soup truck": ("hot_meals",),
    "mobile meals": ("hot_meals",),
    "grab and go": ("hot_meals",),
    "free lunch": ("hot_meals",),
    "free dinner": ("hot_meals",),
    "baby formula": ("diapers_baby_supplies",),
    "baby supplies": ("diapers_baby_supplies",),
    "car seat": ("diapers_baby_supplies",),
    "school supplies": ("holiday_school_supplies",),
    "christmas toys": ("holiday_school_supplies",),
    "toys for tots": ("holiday_school_supplies",),
    "household goods": ("furniture_household_goods",),
    "cleaning supplies": ("hygiene_showers_laundry",),
    "dog food": ("pet_help",),
    "cat food": ("pet_help",),
    "pet food": ("pet_help",),
    # Safety and crisis.  DV phrases consume "shelter" on purpose.
    "domestic violence shelter": ("domestic_violence",),
    "domestic violence": ("domestic_violence",),
    "domestic abuse": ("domestic_violence",),
    "dv shelter": ("domestic_violence",),
    "abusive boyfriend": ("domestic_violence",),
    "abusive husband": ("domestic_violence",),
    "abusive partner": ("domestic_violence",),
    "partner violence": ("domestic_violence",),
    "family violence": ("domestic_violence",),
    "battered woman": ("domestic_violence",),
    "battered women": ("domestic_violence",),
    "intimate partner violence": ("domestic_violence",),
    "dv hotline": ("domestic_violence",),
    "domestic violence hotline": ("domestic_violence",),
    "sexual assault": ("sexual_assault",),
    "human trafficking": ("human_trafficking",),
    "sex trafficking": ("human_trafficking",),
    "wants to die": ("crisis_suicide_help",),
    "want to die": ("crisis_suicide_help",),
    "self harm": ("crisis_suicide_help",),
    "suicide hotline": ("crisis_suicide_help",),
    "crisis line": ("crisis_suicide_help",),
    "mobile crisis": ("crisis_suicide_help",),
    # Health
    "mental health": ("mental_health",),
    "behavioral health": ("mental_health",),
    "substance use": ("addiction_treatment",),
    "substance abuse": ("addiction_treatment",),
    "drug treatment": ("addiction_treatment",),
    "alcohol treatment": ("addiction_treatment",),
    "drug rehab": ("addiction_treatment",),
    "sober living": ("recovery_housing_support",),
    "recovery housing": ("recovery_housing_support",),
    "halfway house": ("recovery_housing_support",),
    "harm reduction": ("recovery_housing_support",),
    "peer support": ("recovery_housing_support",),
    "tooth pain": ("dental_care",),
    "teeth hurt": ("dental_care",),
    "eye exam": ("vision_care",),
    "eye glasses": ("vision_care",),
    "prescription help": ("pharmacy_prescription_help",),
    "cant afford medication": ("pharmacy_prescription_help",),
    "cant afford medicine": ("pharmacy_prescription_help",),
    "home health": ("home_health",),
    "home care": ("home_health",),
    "end of life": ("hospice",),
    "support group": ("support_groups",),
    "support groups": ("support_groups",),
    "grief group": ("support_groups",),
    # People, benefits, documents
    "va benefits": ("veterans_services",),
    "va clinic": ("veterans_services",),
    "va hospital": ("veterans_services",),
    "social security card": ("id_documents",),
    "birth certificate": ("id_documents",),
    "drivers license": ("id_documents",),
    "driver license": ("id_documents",),
    "id stolen": ("id_documents",),
    "lost id": ("id_documents",),
    "no id": ("id_documents",),
    "vital records": ("id_documents",),
    "social services": ("public_benefits",),
    "work first": ("public_benefits",),
    "senior center": ("seniors_aging_services",),
    "older adult": ("seniors_aging_services",),
    "older adults": ("seniors_aging_services",),
    "independent living": ("disability_services",),
    "special needs": ("disability_services",),
    "disabled child": ("kids_with_disabilities",),
    "disabled kid": ("kids_with_disabilities",),
    "children with disabilities": ("kids_with_disabilities",),
    "child with a disability": ("kids_with_disabilities",),
    "special needs child": ("kids_with_disabilities",),
    "special needs kid": ("kids_with_disabilities",),
    "early intervention": ("kids_with_disabilities",),
    "child find": ("kids_with_disabilities",),
    "case management": ("family_support_case_management",),
    "case manager": ("family_support_case_management",),
    "family support": ("family_support_case_management",),
    "head start": ("childcare",),
    "day care": ("childcare",),
    "child care": ("childcare",),
    "after school": ("youth_services",),
    "english classes": ("education_ged",),
    "community college": ("education_ged",),
    "job training": ("job_training",),
    "vocational training": ("job_training",),
    "career center": ("employment",),
    "immigration lawyer": ("immigrant_refugee_services",
                           "legal_aid"),
    "protective order": ("legal_aid",),
    "court help": ("legal_aid",),
    "just got out of jail": ("reentry",),
    "got out of jail": ("reentry",),
    "released from prison": ("reentry",),
    "released from jail": ("reentry",),
    "jail release": ("reentry",),
    "formerly incarcerated": ("reentry",),
    # Getting there / house / car
    "bus ticket": ("transportation",),
    "bus tickets": ("transportation",),
    "bus pass": ("transportation",),
    "gas voucher": ("transportation",),
    "gas card": ("transportation",),
    "ride to": ("transportation",),
    "getting around": ("transportation",),
    "car repair": ("car_repair",),
    "auto repair": ("car_repair",),
    "vehicle repair": ("car_repair",),
    "home repair": ("home_repair_weatherization",),
    "roof repair": ("home_repair_weatherization",),
    "wheelchair ramp": ("home_repair_weatherization",),
    "house fire": ("disaster_relief",),
    "home fire": ("disaster_relief",),
    "red cross": ("disaster_relief",),
    "tax return": ("tax_help",),
    "information and referral": ("information_referral",),
    "referral line": ("information_referral",),
}

# Single words specific enough to carry a code alone.  Deliberately
# absent: gas, housing, help, home, care, support, services, bill,
# money, cold (an intent), shelter is present because alone it
# plainly means emergency shelter.
_WORDS = {
    "shelter": "emergency_shelter", "shelters": "emergency_shelter",
    "homeless": "emergency_shelter",
    "warming": "warming_station",
    "rent": "rental_assistance", "rental": "rental_assistance",
    "eviction": "eviction_prevention",
    "evicted": "eviction_prevention",
    "landlord": "eviction_prevention",
    "mortgage": "mortgage_assistance",
    "foreclosure": "mortgage_assistance",
    "lights": "power_bill_help", "lieap": "power_bill_help",
    "liheap": "power_bill_help", "energyshare": "power_bill_help",
    "propane": "gas_heating_cooling_help",
    "kerosene": "gas_heating_cooling_help",
    "sewer": "water_sewer_bill_help",
    "internet": "phone_internet_help",
    "broadband": "phone_internet_help",
    "wifi": "wifi_computers_charging",
    "computer": "wifi_computers_charging",
    "computers": "wifi_computers_charging",
    "charge": "wifi_computers_charging",
    "charging": "wifi_computers_charging",
    "charger": "wifi_computers_charging",
    "outlet": "wifi_computers_charging",
    "outlets": "wifi_computers_charging",
    "food": "food_pantry_groceries",
    "groceries": "food_pantry_groceries",
    "pantry": "food_pantry_groceries",
    "hungry": "food_pantry_groceries",
    "snap": "food_benefits", "wic": "food_benefits",
    "ebt": "food_benefits",
    "clothing": "clothing", "clothes": "clothing",
    "shoes": "clothing", "coat": "blankets_warm_gear",
    "coats": "blankets_warm_gear",
    "blanket": "blankets_warm_gear",
    "blankets": "blankets_warm_gear",
    "tent": "blankets_warm_gear", "tents": "blankets_warm_gear",
    "tarp": "blankets_warm_gear", "tarps": "blankets_warm_gear",
    "gloves": "blankets_warm_gear", "socks": "blankets_warm_gear",
    "outreach": "street_outreach",
    "thrift": "clothing", "uniform": "clothing",
    "uniforms": "clothing",
    "diaper": "diapers_baby_supplies",
    "diapers": "diapers_baby_supplies",
    "formula": "diapers_baby_supplies",
    "wipes": "diapers_baby_supplies",
    "furniture": "furniture_household_goods",
    "mattress": "furniture_household_goods",
    "appliances": "furniture_household_goods",
    "shower": "hygiene_showers_laundry",
    "showers": "hygiene_showers_laundry",
    "laundry": "hygiene_showers_laundry",
    "bath": "hygiene_showers_laundry",
    "baths": "hygiene_showers_laundry",
    "bathing": "hygiene_showers_laundry",
    "hygiene": "hygiene_showers_laundry",
    "toiletries": "hygiene_showers_laundry",
    "abuse": "domestic_violence", "abused": "domestic_violence", "battered": "domestic_violence", "dv": "domestic_violence",
    "rape": "sexual_assault", "trafficking": "human_trafficking",
    "suicidal": "crisis_suicide_help",
    "suicide": "crisis_suicide_help", "988": "crisis_suicide_help",
    "counseling": "mental_health", "counselling": "mental_health",
    "therapy": "mental_health", "depression": "mental_health",
    "anxiety": "mental_health", "psychiatry": "mental_health",
    "addiction": "addiction_treatment", "rehab": "addiction_treatment",
    "opioid": "addiction_treatment", "overdose": "addiction_treatment",
    "detox": "detox", "withdrawal": "detox",
    "recovery": "recovery_housing_support",
    "narcan": "recovery_housing_support",
    "naloxone": "recovery_housing_support",
    "clinic": "medical_care", "doctor": "medical_care",
    "medical": "medical_care", "hospital": "medical_care",
    "dental": "dental_care", "dentist": "dental_care",
    "dentures": "dental_care", "teeth": "dental_care",
    "vision": "vision_care", "glasses": "vision_care",
    "eyeglasses": "vision_care",
    "pharmacy": "pharmacy_prescription_help",
    "prescription": "pharmacy_prescription_help",
    "prescriptions": "pharmacy_prescription_help",
    "medication": "pharmacy_prescription_help",
    "medications": "pharmacy_prescription_help",
    "insulin": "pharmacy_prescription_help",
    "pregnant": "pregnancy_maternal",
    "pregnancy": "pregnancy_maternal",
    "prenatal": "pregnancy_maternal", "doula": "pregnancy_maternal",
    "hospice": "hospice", "palliative": "hospice",
    "caregiver": "home_health", "homebound": "home_health",
    "veteran": "veterans_services", "veterans": "veterans_services",
    "ssvf": "veterans_services", "military": "veterans_services",
    "senior": "seniors_aging_services",
    "seniors": "seniors_aging_services",
    "elderly": "seniors_aging_services", "aging": "seniors_aging_services",
    "disability": "disability_services",
    "disabled": "disability_services",
    "wheelchair": "disability_services", "autism": "disability_services",
    "medicaid": "public_benefits", "medicare": "public_benefits",
    "tanf": "public_benefits", "ssi": "public_benefits",
    "ssdi": "public_benefits", "dss": "public_benefits",
    "unemployment": "public_benefits", "benefits": "public_benefits",
    "legal": "legal_aid", "lawyer": "legal_aid",
    "attorney": "legal_aid", "expungement": "expungement",
    "custody": "legal_aid",
    "mediation": "mediation", "mediator": "mediation",
    "mediators": "mediation",
    "notary": "notary_help",
    "haircut": "haircuts", "haircuts": "haircuts",
    "barber": "haircuts",
    "childcare": "childcare", "daycare": "childcare",
    "preschool": "childcare", "babysitter": "childcare",
    "ged": "education_ged", "diploma": "education_ged",
    "literacy": "education_ged", "esl": "education_ged",
    "tutoring": "education_ged", "education": "education_ged",
    "apprenticeship": "job_training",
    "job": "employment", "jobs": "employment",
    "employment": "employment", "resume": "employment",
    "ncworks": "employment",
    "transportation": "transportation", "transit": "transportation",
    "bus": "transportation", "paratransit": "transportation",
    "greyhound": "transportation", "stranded": "transportation",
    "weatherization": "home_repair_weatherization",
    "insulation": "home_repair_weatherization",
    "identification": "id_documents", "id": "id_documents",
    "tax": "tax_help", "taxes": "tax_help", "vita": "tax_help",
    "reentry": "reentry", "incarcerated": "reentry",
    "immigrant": "immigrant_refugee_services",
    "immigrants": "immigrant_refugee_services",
    "refugee": "immigrant_refugee_services",
    "refugees": "immigrant_refugee_services",
    "immigration": "immigrant_refugee_services",
    "asylum": "immigrant_refugee_services",
    "youth": "youth_services", "teen": "youth_services",
    "teens": "youth_services", "teenager": "youth_services",
    "mentoring": "youth_services", "parenting": "family_support_case_management",
    "disaster": "disaster_relief", "hurricane": "disaster_relief",
    "flood": "disaster_relief", "fema": "disaster_relief",
    "christmas": "holiday_school_supplies",
    "backpack": "holiday_school_supplies",
    "backpacks": "holiday_school_supplies",
    "pet": "pet_help", "pets": "pet_help", "spay": "pet_help",
    "neuter": "pet_help", "veterinary": "pet_help",
    "funeral": "burial_funeral_help", "burial": "burial_funeral_help",
    "cremation": "burial_funeral_help",
    "211": "information_referral",
    # Fellowship names professionals type (Dec 11, 2026): single
    # tokens only -- bare aa/na/oa/ga/aca stay unmapped (GA is
    # also Georgia), and "meeting" alone stays unmapped.
    "griefshare": "support_groups", "alateen": "support_groups",
    "narateen": "support_groups", "coda": "support_groups",
    "dbsa": "support_groups",
}

_STOP = frozenset("""
a an and are as at be been but by can could do does find for from
get getting has have help her here him his how i in into is it its
looking me my near need needs of on or our out please she some
that the their them they this to up us was we what where who will
with would you your about any all am
""".split())
# Note: no / not / off are NOT stop words here -- "no heat",
# "lights cut off" and "no id" carry the meaning.  Unconsumed,
# they are dropped only at the residual-token stage below.
_DROP_RESIDUAL = _STOP | {"no", "not", "off", "now", "open",
                          "right", "same", "day", "hours", "hour"}

_INTENT_PATTERNS = (
    ("tonight", re.compile(
        r"\b(tonight|this evening|overnight|all night|"
        r"after midnight|2 ?a\.?m\.?|3 ?a\.?m\.?|midnight)\b")),
    ("open_now", re.compile(
        r"\b(right now|open now|asap|urgent|urgently|"
        r"immediately|emergency tonight)\b")),
    ("24_7", re.compile(
        r"(24\s*[/-]\s*7|24\s*hours?|around the clock|"
        r"\b24 7\b|\b247\b)")),
    ("same_day", re.compile(
        r"\b(today|same day|same-day|this morning|"
        r"this afternoon)\b")),
    ("winter", re.compile(
        r"\b(winter|cold|freezing|frost|hypothermia|snow|"
        r"warming|white flag|code blue|below freezing)\b")),
    ("after_hours", re.compile(
        r"\b(after hours|after-hours|late night|overnight|"
        r"tonight|midnight)\b")),
)
_INTENT_WORDS = frozenset(
    "tonight overnight midnight urgent urgently immediately asap "
    "today winter cold freezing frost snow".split())

# Vocabulary a typo may be corrected TO: help words and the words
# inside help phrases, plus a few label words.  Never place or
# organisation names -- this module does not know them.
_VOCAB = frozenset(
    set(_WORDS)
    | {w for phrase in _PHRASES for w in phrase.split()}
    | {"assistance", "counselor", "disconnected", "electric",
       "groceries", "housing", "shelter", "veterans", "warming",
       "weatherization", "prescription", "transportation",
       "childcare", "diapers", "eviction", "funeral", "hospice",
       "medicaid", "pregnant", "recovery", "suicidal", "utility",
       "utilities", "violence", "domestic", "certificate",
       "groceries", "medication", "rehab", "detox"})
# Words never rewritten, however close: common words, audiences,
# and the states this directory serves first.
_PROTECTED = _DROP_RESIDUAL | _INTENT_WORDS | frozenset("""
women woman men man children child family families mother father
county north south carolina virginia tennessee georgia state
city town street road church center centre house home care
support services service office department program programs
free walk walks walking first last other more most only also
""".split())

_MAX_QUERY = 300
_MAX_TOKENS = 40


def edit_distance(a, b):
    """Levenshtein distance, with an adjacent transposition as one
    edit (the commonest real typo: 'shelter' typed 'shleter')."""
    a, b = str(a), str(b)
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if not la or not lb:
        return max(la, lb)
    prev2 = None
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        row = [i] + [0] * lb
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            row[j] = min(prev[j] + 1, row[j - 1] + 1,
                         prev[j - 1] + cost)
            if (prev2 is not None and j > 1
                    and a[i - 1] == b[j - 2]
                    and a[i - 2] == b[j - 1]):
                row[j] = min(row[j], prev2[j - 2] + 1)
        prev2, prev = prev, row
    return prev[lb]


def _normalise(text):
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().replace("’", "'").replace("'", "")
    text = re.sub(r"24\s*[/-]\s*7", " 24 7 ", text)
    return re.findall(r"[a-z0-9]+", text)


def _correct(word):
    """One unambiguous correction, or the word unchanged."""
    if (len(word) < 5 or not word.isalpha() or word in _VOCAB
            or word in _PROTECTED):
        return word
    limit = 2 if len(word) >= 7 else 1
    best, best_d, ties = None, limit + 1, 0
    for cand in _VOCAB:
        if (cand[0] != word[0] or not cand.isalpha()
                or abs(len(cand) - len(word)) > limit):
            continue
        d = edit_distance(word, cand)
        if d < best_d:
            best, best_d, ties = cand, d, 1
        elif d == best_d:
            ties += 1
    if best is not None and best_d <= limit and ties == 1:
        return best
    return word


def expand_query(q):
    """Expand one free-text query.  See the module docstring."""
    original = str(q or "").strip()[:_MAX_QUERY]
    raw = _normalise(original)[:_MAX_TOKENS]
    joined = " ".join(raw)
    intents = [name for name, pat in _INTENT_PATTERNS
               if pat.search(original.lower())
               or pat.search(joined)]
    zip_code = ""
    words, corrections = [], {}
    for word in raw:
        if len(word) == 5 and word.isdigit() and not zip_code:
            zip_code = word
            continue
        fixed = _correct(word)
        if fixed != word:
            corrections[word] = fixed
        words.append(fixed)

    codes, phrases, consumed = [], [], [False] * len(words)
    longest = max(len(p.split()) for p in _PHRASES)
    i = 0
    while i < len(words):
        hit = None
        for size in range(min(longest, len(words) - i), 1, -1):
            phrase = " ".join(words[i:i + size])
            if phrase in _PHRASES:
                hit = (size, phrase, _PHRASES[phrase])
                break
        if hit is None and words[i] in _WORDS:
            hit = (1, words[i], (_WORDS[words[i]],))
        if hit is None:
            i += 1
            continue
        size, phrase, found = hit
        phrases.append(phrase)
        for code in found:
            if code in KNOWN_CODES and code not in codes:
                codes.append(code)
        for j in range(i, i + size):
            consumed[j] = True
        i += size

    tokens = []
    for word, used in zip(words, consumed):
        if (used or word in _DROP_RESIDUAL or word in _INTENT_WORDS
                or word in ("24", "7", "247")
                or re.fullmatch(r"\d{1,2}(am|pm)", word)
                or (len(word) < 2 and not word.isdigit())):
            continue
        if word not in tokens:
            tokens.append(word)

    suggestion = None
    if corrections:
        suggestion = " ".join(
            corrections.get(w, w) for w in raw) or None
    return {"tokens": tokens, "codes": codes, "intents": intents,
            "suggestion": suggestion, "corrections": corrections,
            "phrases": phrases, "zip": zip_code,
            "original": original}


def did_you_mean(q):
    """The corrected query string, or ``None`` when nothing was
    confidently corrected.  Never invents a different need."""
    return expand_query(q)["suggestion"]


# ---------------------------------------------------------------------------
# Spanish need words (Dec 19, 2026, dedicated Spanish build).
# The normaliser strips accents, so every key here is written the
# way _normalise produces it: "pañales" arrives as "panales",
# "frío" as "frio".  Spanish phrases map to the same help-type
# codes as their English equivalents, so a Spanish sentence and
# its English twin return the same listings.  Ambiguous words are
# left unmapped on purpose, exactly like the English table: "luz"
# alone can be a light or the power bill, so only "factura de
# luz" / "factura de electricidad" map to power bill help.
# ---------------------------------------------------------------------------

_PHRASES_ES = {
    "comida caliente": ("hot_meals",),
    "comidas calientes": ("hot_meals",),
    "banco de alimentos": ("food_pantry_groceries",),
    "banco de comida": ("food_pantry_groceries",),
    "despensa de alimentos": ("food_pantry_groceries",),
    "despensa de comida": ("food_pantry_groceries",),
    "cupones de alimentos": ("food_benefits",),
    "cupones de comida": ("food_benefits",),
    "beneficios de alimentos": ("food_benefits",),
    "sin seguro": ("no_insurance_help",),
    "sin seguro medico": ("no_insurance_help",),
    "clinica gratuita": ("no_insurance_help", "medical_care"),
    "clinica gratis": ("no_insurance_help", "medical_care"),
    "atencion medica": ("medical_care",),
    "atencion dental": ("dental_care",),
    "cuidado de ninos": ("childcare",),
    "cuidado de nino": ("childcare",),
    "guarderia": ("childcare",),
    "panales para bebe": ("diapers_baby_supplies",),
    "articulos para bebe": ("diapers_baby_supplies",),
    "violencia domestica": ("domestic_violence",),
    "violencia familiar": ("domestic_violence",),
    "agresion sexual": ("sexual_assault",),
    "abuso sexual": ("sexual_assault",),
    "trata de personas": ("human_trafficking",),
    "salud mental": ("mental_health",),
    "crisis suicida": ("crisis_suicide_help",),
    "quiere morir": ("crisis_suicide_help",),
    "quiere suicidarse": ("crisis_suicide_help",),
    "tratamiento de adicciones": ("addiction_treatment",),
    "tratamiento para drogas": ("addiction_treatment",),
    "tratamiento para alcohol": ("addiction_treatment",),
    "ayuda legal": ("legal_aid",),
    "asistencia legal": ("legal_aid",),
    "ayuda con el alquiler": ("rental_assistance",),
    "ayuda para la renta": ("rental_assistance",),
    "ayuda con la renta": ("rental_assistance",),
    "pagar la renta": ("rental_assistance",),
    "pagar el alquiler": ("rental_assistance",),
    "factura de luz": ("power_bill_help",),
    "factura de electricidad": ("power_bill_help",),
    "factura de energia": ("power_bill_help",),
    "factura del agua": ("water_sewer_bill_help",),
    "factura de agua": ("water_sewer_bill_help",),
    "factura de telefono": ("phone_internet_help",),
    "factura de internet": ("phone_internet_help",),
    "sin hogar": ("emergency_shelter",),
    "persona sin hogar": ("emergency_shelter",),
    "donde dormir": ("emergency_shelter",),
    "lugar para dormir": ("emergency_shelter",),
    "no tengo donde dormir": ("emergency_shelter",),
    "no tiene donde dormir": ("emergency_shelter",),
    "duerme en el carro": ("emergency_shelter",),
    "durmiendo en el carro": ("emergency_shelter",),
    "duerme en la calle": ("emergency_shelter", "street_outreach"),
    "refugio de emergencia": ("emergency_shelter",),
    "refugio para esta noche": ("emergency_shelter",),
    "centro de calentamiento": ("warming_station",),
    "lugar para calentarse": ("warming_station",),
    "vivienda de transicion": ("transitional_housing",),
    "vivienda asequible": ("permanent_affordable_housing",),
    "vivienda publica": ("permanent_affordable_housing",),
    "ayuda financiera de emergencia": ("emergency_financial_help",),
    "ayuda de emergencia con dinero": ("emergency_financial_help",),
    "beneficios publicos": ("public_benefits",),
    "servicios para veteranos": ("veterans_services",),
    "servicios para adultos mayores": ("seniors_aging_services",),
    "servicios para personas con discapacidad": ("disability_services",),
    "grupos de apoyo": ("support_groups",),
    "grupo de apoyo": ("support_groups",),
    "reunion de aa": ("support_groups",),
    "reunion de na": ("support_groups",),
    "alcoholicos anonimos": ("support_groups",),
    "narcoticos anonimos": ("support_groups",),
    "despues de una muerte": ("after_a_death",),
    "alguien murio": ("after_a_death",),
    "certificado de defuncion": ("after_a_death",),
    "ayuda para funeral": ("burial_funeral_help",),
    "ayuda para entierro": ("burial_funeral_help",),
    "gastos de funeral": ("burial_funeral_help",),
    "capacitacion laboral": ("job_training",),
    "buscar trabajo": ("employment",),
    "busca trabajo": ("employment",),
    "busco trabajo": ("employment",),
    "ayuda con impuestos": ("tax_help",),
    "preparacion de impuestos": ("tax_help",),
    "documentos de identificacion": ("id_documents",),
    "tarjeta de identificacion": ("id_documents",),
    "sin identificacion": ("id_documents",),
    "no tengo identificacion": ("id_documents",),
    "no tiene identificacion": ("id_documents",),
    "certificado de nacimiento": ("id_documents",),
    "acta de nacimiento": ("id_documents",),
    "ayuda para mascotas": ("pet_help",),
    "comida para mascotas": ("pet_help",),
    "reparacion del auto": ("car_repair",),
    "reparacion de autos": ("car_repair",),
    "reparacion del hogar": ("home_repair_weatherization",),
    "reparaciones en casa": ("home_repair_weatherization",),
    "muebles para el hogar": ("furniture_household_goods",),
    "articulos para el hogar": ("furniture_household_goods",),
    "duchas y lavanderia": ("hygiene_showers_laundry",),
    "productos de higiene": ("hygiene_showers_laundry",),
    "segunda oportunidad de vivienda": ("second_chance_housing",),
    "reinsercion despues de la carcel": ("reentry",),
    "salio de la carcel": ("reentry",),
    "salio de prision": ("reentry",),
    "servicios para inmigrantes": ("immigrant_refugee_services",),
    "servicios para refugiados": ("immigrant_refugee_services",),
    "servicios para jovenes": ("youth_services",),
    "apoyo familiar": ("family_support_case_management",),
    "manejo de casos": ("family_support_case_management",),
    "ayuda por desastres": ("disaster_relief",),
    "alivio por desastre": ("disaster_relief",),
    "articulos escolares": ("holiday_school_supplies",),
    "utiles escolares": ("holiday_school_supplies",),
    "relevo para cuidadores": ("caregiver_respite",),
    "subsidio de cuidado de ninos": ("childcare_subsidy",),
    "cancelacion de antecedentes": ("expungement",),
    "limpieza de antecedentes": ("expungement",),
    "empleo de oportunidad justa": ("fair_chance_employment",),
    "ayuda sin seguro": ("no_insurance_help",),
}

_WORDS_ES = {
    "comida": "food_pantry_groceries",
    "comidas": "hot_meals",
    "alimentos": "food_pantry_groceries",
    "despensa": "food_pantry_groceries",
    "despensas": "food_pantry_groceries",
    "refugio": "emergency_shelter",
    "refugios": "emergency_shelter",
    "albergue": "emergency_shelter",
    "albergues": "emergency_shelter",
    "renta": "rental_assistance",
    "alquiler": "rental_assistance",
    "desalojo": "eviction_prevention",
    "hipoteca": "mortgage_assistance",
    "electricidad": "power_bill_help",
    "calefaccion": "gas_heating_cooling_help",
    "panales": "diapers_baby_supplies",
    "transporte": "transportation",
    "medicamentos": "pharmacy_prescription_help",
    "medicinas": "pharmacy_prescription_help",
    "medicina": "pharmacy_prescription_help",
    "recetas": "pharmacy_prescription_help",
    "farmacia": "pharmacy_prescription_help",
    "ropa": "clothing",
    "mantas": "blankets_warm_gear",
    "abrigos": "blankets_warm_gear",
    "abrigo": "blankets_warm_gear",
    "dentista": "dental_care",
    "dental": "dental_care",
    "medico": "medical_care",
    "medica": "medical_care",
    "clinica": "medical_care",
    "hospital": "medical_care",
    "embarazo": "pregnancy_maternal",
    "embarazada": "pregnancy_maternal",
    "detox": "detox",
    "desintoxicacion": "detox",
    "adicciones": "addiction_treatment",
    "adiccion": "addiction_treatment",
    "abogado": "legal_aid",
    "abogados": "legal_aid",
    "empleo": "employment",
    "trabajos": "employment",
    "impuestos": "tax_help",
    "identificacion": "id_documents",
    "documentos": "id_documents",
    "mascotas": "pet_help",
    "mascota": "pet_help",
    "funeral": "burial_funeral_help",
    "entierro": "burial_funeral_help",
    "muebles": "furniture_household_goods",
    "ducha": "hygiene_showers_laundry",
    "duchas": "hygiene_showers_laundry",
    "lavanderia": "hygiene_showers_laundry",
    "higiene": "hygiene_showers_laundry",
    "vivienda": "permanent_affordable_housing",
    "veteranos": "veterans_services",
    "veterano": "veterans_services",
    "jovenes": "youth_services",
    "internet": "phone_internet_help",
    "telefono": "phone_internet_help",
    "wifi": "wifi_computers_charging",
    "computadoras": "wifi_computers_charging",
    "educacion": "education_ged",
    "escuela": "education_ged",
    "cuidadores": "caregiving_support",
    "cuidador": "caregiving_support",
}

_PHRASES.update(_PHRASES_ES)
_WORDS.update(_WORDS_ES)

_INTENT_PATTERNS = _INTENT_PATTERNS + (
    ("tonight", re.compile(
        r"\b(esta noche|por la noche|toda la noche|"
        r"a medianoche|medianoche)\b")),
    ("open_now", re.compile(
        r"\b(ahora mismo|de inmediato|inmediatamente|"
        r"urgente|urgentemente|emergencia esta noche)\b")),
    ("same_day", re.compile(
        r"\b(hoy|esta manana|esta tarde|mismo dia)\b")),
    ("winter", re.compile(
        r"\b(invierno|frio|congelado|congelando|escarcha|"
        r"hipotermia|nieve|bajo cero|calentamiento)\b")),
    ("after_hours", re.compile(
        r"\b(fuera de horario|tarde en la noche|esta noche|"
        r"medianoche)\b")),
)

# Spanish filler words: dropped as residual tokens, never used
# as name words, and never typo-"corrected" into English.
_STOP_ES = frozenset("""
el la los las un una unos unas de del al en y o u que es son
para por con sin sobre entre hasta desde mi mis tu su sus
necesito necesita necesito ayuda buscar busco busca buscan
quiero quiere queremos tienen tiene tengo hay alguien cerca
cercano cercana aqui alli donde cuando como cuanto favor
gracias hoy noche dia dias este esta esto estos estas ese
esa eso aquel aquella no se lo le les nos me te ya muy mas
tambien puede pueden podria deberia ser estar tiene
""".split())

_STOP = _STOP | _STOP_ES
_DROP_RESIDUAL = _DROP_RESIDUAL | _STOP_ES | {
    "ahora", "esta", "noche", "hoy", "invierno", "frio"}
_INTENT_WORDS = _INTENT_WORDS | frozenset(
    "noche medianoche urgente urgentemente inmediatamente "
    "hoy invierno frio congelado nieve".split())
_VOCAB = _VOCAB | frozenset(_WORDS_ES) | frozenset(
    w for p in _PHRASES_ES for w in p.split())
_PROTECTED = _PROTECTED | _STOP_ES | frozenset(
    "condado ciudad pueblo calle mujeres mujer hombres hombre "
    "ninos nino ninas nina familia familias madre padre "
    "carolina virginia".split())
