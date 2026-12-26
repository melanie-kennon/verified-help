"""Frontline modes: a complete front door for each job.

Melanie, Dec 25, 2026: a professional picks the job they are
standing in -- patrol, EMS, jail release, school, library,
church -- and lands on a page built for that job.  The top is
tonight-first: the same listings, cut down to the kinds of
help that job needs most, with what is open now, taking people
in, or answering 24/7 first.  Under that sits EVERY situation
that job runs into, each one linking to its step-by-step
guide, so nothing the role needs is missing from their page.

This is a shortcut layer only.  It adds no listings, changes
no data, and invents no new kinds of help and no new
situations: every help type below is a real code from
config.HELP_TYPES and every situation is a real slug from
situations.SITUATIONS, both checked against those lists.
Where a real situation for a job has no guide and no kind of
help on the site yet, it is NOT faked here -- it goes in the
build report as an honest gap for Melanie to decide on.
(The eight gaps from the Christmas Day build report were
filled later that day, on Melanie's say-so, with real guides
in situations.py -- Safe Haven newborn surrender, bullying
and school refusal, school supplies, notary/fax/printing,
animal control, court date after release, lift assist, and
an interpreter beyond Spanish -- so every mode's list below
now includes them.)

The pick lives inside the signed-in professional account
only -- there is no public "I need help" door, because
Verified Aid is for professionals, not individuals.

The slugs match the job pages in upgrades.MODES on purpose,
so the frontline page for a job can link straight to that
job's steps, call questions, and blank paper forms.
"""

# The six jobs, in the order the buttons show on the home page.
# "button" is the short plain name on the button; "line" is the
# one plain sentence under it saying what comes first;
# "help_types" is the tonight-first set at the top of the page;
# "situations" is the full set of situations this job runs
# into, in the order a worker would most likely need them.
MODES = {
    "patrol": {
        "slug": "patrol",
        "button": "Patrol",
        "button_es": "Patrulla",
        "line": "Beds tonight, crisis lines, detox, a safe place "
                "for a victim, rides and food -- what is open and "
                "answering comes first.",
        "line_es": "Camas para esta noche, líneas de crisis, "
                   "desintoxicación, un lugar seguro para una "
                   "víctima, transporte y comida -- lo que está "
                   "abierto y contesta va primero.",
        "help_types": ["emergency_shelter", "winter_shelter",
                       "warming_station", "crisis_suicide_help",
                       "detox", "domestic_violence",
                       "transportation", "hot_meals"],
        "situations": [
            "homeless-at-2am", "dv-fleeing-tonight",
            "dv-wont-go-to-shelter", "sexual-assault",
            "human-trafficking", "suicidal-adult", "suicidal-teen",
            "mental-health-crisis", "psychosis-family",
            "overdose-survivor", "detox-wanted-now",
            "detox-no-bed-tonight", "intoxicated-tonight",
            "child-left-at-scene", "child-removed-cps",
            "safe-haven-newborn",
            "teen-runaway", "lgbtq-youth", "missing-person",
            "dementia-wandering", "elder-abuse-neglect",
            "veteran-homeless", "veteran-crisis", "living-in-car",
            "couple-together", "couple-pet-intoxicated",
            "person-with-dog", "record-eviction-big-dog",
            "sex-offender-housing", "disabled-wheelchair",
            "deaf-blind-crisis", "interpreter-needed",
            "pregnant-nowhere",
            "family-with-kids", "evicted-today", "condemned-home",
            "house-fire", "flood-storm-disaster",
            "disaster-with-pets", "pet-in-crisis",
            "pet-safekeeping", "animal-control-call",
            "extreme-heat-cold",
            "older-person-no-heat", "no-medicine",
            "medical-respite", "naloxone-and-supplies",
            "stranded-traveler", "stranded-no-phone-id",
            "car-towed-impounded", "no-ride", "after-a-death",
            "suicide-loss", "belongings-storage",
        ],
    },
    "ems": {
        "slug": "ems",
        "button": "EMS",
        "button_es": "Emergencias (EMS)",
        "line": "Detox, crisis help, a bed tonight and medical "
                "help -- what is open and answering comes first.",
        "line_es": "Desintoxicación, ayuda en crisis, una cama "
                   "para esta noche y ayuda médica -- lo que "
                   "está abierto y contesta va primero.",
        "help_types": ["detox", "crisis_suicide_help",
                       "mental_health", "emergency_shelter",
                       "medical_care", "addiction_treatment"],
        "situations": [
            "overdose-survivor", "detox-wanted-now",
            "detox-no-bed-tonight", "suicidal-adult",
            "suicidal-teen", "mental-health-crisis",
            "psychosis-family", "homeless-at-2am",
            "hospital-discharge-no-home", "medical-respite",
            "no-medicine", "oxygen-power-outage",
            "medical-equipment-broke", "disabled-wheelchair",
            "dementia-wandering", "elder-abuse-neglect",
            "older-person-no-heat", "extreme-heat-cold",
            "senior-alone", "caregiver-breaking-point",
            "everyday-help", "lift-assist",
            "sensory-accessibility",
            "deaf-blind-crisis", "interpreter-needed",
            "pregnant-no-care",
            "pregnant-nowhere", "miscarriage-stillbirth",
            "safe-haven-newborn",
            "dv-fleeing-tonight", "sexual-assault",
            "intoxicated-tonight", "living-in-car",
            "family-with-kids", "house-fire",
            "flood-storm-disaster", "veteran-crisis",
            "naloxone-and-supplies", "person-with-dog",
            "pet-safekeeping", "no-ride", "no-insurance",
            "child-with-disability",
            "child-disability-first-steps",
            "couple-pet-intoxicated",
        ],
    },
    "jail-release": {
        "slug": "jail-release",
        "button": "Jail release",
        "button_es": "Salida de la cárcel",
        "line": "Reentry help, a bed tonight, food, ID papers, "
                "work clothes and tools, a mailing address and "
                "rides -- what is open and answering comes first.",
        "line_es": "Ayuda de reingreso, una cama para esta "
                   "noche, comida, documentos de identidad, ropa "
                   "y herramientas de trabajo, una dirección "
                   "postal y transporte -- lo que está abierto y "
                   "contesta va primero.",
        "help_types": ["reentry", "emergency_shelter",
                       "winter_shelter", "hot_meals",
                       "food_pantry_groceries", "id_documents",
                       "work_clothes_tools", "mail_voicemail_help",
                       "transportation"],
        "situations": [
            "jail-release-nothing", "court-date-after-release",
            "homeless-at-2am",
            "criminal-record", "reentry-housing-denied",
            "sex-offender-housing", "record-eviction-big-dog",
            "no-id-documents", "no-medicine", "no-phone",
            "no-food-today", "no-ride", "stranded-no-phone-id",
            "stranded-traveler", "living-in-car",
            "benefits-cut-no-income", "benefits-denied-appeal",
            "lost-job-no-money", "starting-a-job",
            "sober-living-fees", "detox-wanted-now",
            "detox-no-bed-tonight", "naloxone-and-supplies",
            "mental-health-crisis", "suicidal-adult",
            "disabled-wheelchair", "interpreter-needed",
            "medical-respite",
            "pregnant-nowhere", "family-with-kids",
            "veteran-homeless", "veteran-benefits",
            "veteran-crisis", "car-towed-impounded",
            "belongings-storage", "pet-safekeeping",
            "deposit-and-fees",
        ],
    },
    "school": {
        "slug": "school",
        "button": "School",
        "button_es": "Escuela",
        "line": "Food, family and youth help, help for a young "
                "person leaving foster care, period supplies, a "
                "computer to keep and youth mental health -- "
                "what is open and answering comes first.",
        "line_es": "Comida, ayuda para familias y jóvenes, "
                   "ayuda para un joven que sale del cuidado "
                   "temporal, productos para el periodo, una "
                   "computadora para quedarse y salud mental "
                   "para jóvenes -- lo que está abierto y "
                   "contesta va primero.",
        "help_types": ["food_pantry_groceries", "hot_meals",
                       "youth_services",
                       "family_support_case_management",
                       "kids_with_disabilities",
                       "leaving_foster_care", "period_supplies",
                       "computers_to_keep", "mental_health",
                       "crisis_suicide_help"],
        "situations": [
            "school-kid-homeless", "homeless-at-2am",
            "family-with-kids", "suicidal-teen",
            "mental-health-crisis", "bullying-school-refusal",
            "teen-runaway", "lgbtq-youth",
            "child-left-at-scene", "child-removed-cps",
            "kinship-caregiver", "child-with-disability",
            "child-disability-first-steps",
            "disabled-wheelchair", "sensory-accessibility",
            "deaf-blind-crisis", "aging-out-foster-care",
            "baby-supplies", "school-supplies",
            "pregnant-no-care",
            "pregnant-nowhere", "no-food-today", "dental-pain",
            "no-medicine", "glasses-and-vision", "sexual-assault",
            "human-trafficking", "dv-fleeing-tonight",
            "supervised-visitation", "immigrant-refugee-family",
            "interpreter-needed",
            "evicted-today", "utility-cut-off",
            "benefits-cut-no-income", "no-ride", "no-phone",
            "house-fire", "flood-storm-disaster", "after-a-death",
            "suicide-loss", "caregiver-breaking-point",
        ],
    },
    "library": {
        "slug": "library",
        "button": "Library",
        "button_es": "Biblioteca",
        "line": "A mailing address and voicemail, computers to "
                "use or to keep, a warm place, food and job "
                "help -- what is open and answering comes first.",
        "line_es": "Una dirección postal y buzón de voz, "
                   "computadoras para usar o para quedarse, un "
                   "lugar cálido, comida y ayuda para buscar "
                   "trabajo -- lo que está abierto y contesta "
                   "va primero.",
        "help_types": ["mail_voicemail_help",
                       "wifi_computers_charging",
                       "computers_to_keep", "emergency_shelter",
                       "warming_station", "hot_meals",
                       "food_pantry_groceries", "employment",
                       "job_training", "information_referral"],
        "situations": [
            "homeless-at-2am", "extreme-heat-cold",
            "older-person-no-heat", "senior-alone", "no-phone",
            "no-food-today", "no-id-documents",
            "notary-fax-printing",
            "benefits-cut-no-income", "benefits-denied-appeal",
            "everyday-help", "scam-account-emptied",
            "lost-job-no-money", "starting-a-job",
            "criminal-record", "jail-release-nothing",
            "stranded-traveler", "stranded-no-phone-id",
            "living-in-car", "mental-health-crisis",
            "suicidal-adult", "intoxicated-tonight",
            "dementia-wandering", "deaf-blind-crisis",
            "sensory-accessibility", "disabled-wheelchair",
            "immigrant-refugee-family", "interpreter-needed",
            "veteran-benefits",
            "no-ride", "no-insurance", "naloxone-and-supplies",
        ],
    },
    "clergy": {
        "slug": "clergy",
        "button": "Church",
        "button_es": "Iglesia",
        "line": "Food pantries, a bed tonight, help with power, "
                "gas and water bills, recovery support and a "
                "little money help -- what is open and "
                "answering comes first.",
        "line_es": "Despensas de comida, una cama para esta "
                   "noche, ayuda con las cuentas de luz, gas y "
                   "agua, apoyo de recuperación y un poco de "
                   "ayuda con dinero -- lo que está abierto y "
                   "contesta va primero.",
        "help_types": ["food_pantry_groceries", "hot_meals",
                       "emergency_shelter", "power_bill_help",
                       "gas_heating_cooling_help",
                       "water_sewer_bill_help",
                       "recovery_housing_support", "support_groups",
                       "emergency_financial_help",
                       "rental_assistance"],
        "situations": [
            "homeless-at-2am", "no-food-today", "utility-cut-off",
            "no-water", "behind-on-rent", "deposit-and-fees",
            "evicted-today", "benefits-cut-no-income",
            "lost-job-no-money", "family-with-kids",
            "baby-supplies", "pregnant-nowhere", "pregnant-no-care",
            "senior-alone", "older-person-no-heat",
            "extreme-heat-cold", "house-fire",
            "flood-storm-disaster", "disaster-with-pets",
            "condemned-home", "after-a-death", "death-no-money",
            "suicide-loss", "miscarriage-stillbirth",
            "no-medicine", "dental-pain", "no-insurance",
            "cancer-no-insurance", "dv-fleeing-tonight",
            "mental-health-crisis", "suicidal-adult",
            "detox-wanted-now", "sober-living-fees",
            "living-in-car", "couple-together", "person-with-dog",
            "pet-safekeeping", "immigrant-refugee-family",
            "interpreter-needed",
            "veteran-homeless", "veteran-crisis",
            "kinship-caregiver", "child-removed-cps",
            "elder-abuse-neglect", "caregiver-breaking-point",
            "no-ride", "no-phone", "stranded-traveler",
            "stranded-no-phone-id",
        ],
    },
}

MODE_ORDER = ["patrol", "ems", "jail-release", "school",
              "library", "clergy"]


def mode_by_slug(slug):
    """One frontline mode by its slug, or None."""
    return MODES.get(str(slug or "").strip().lower())


def _display(mode, spanish=False):
    return {
        "slug": mode["slug"],
        "name": mode["button_es"] if spanish else mode["button"],
        "line": mode["line_es"] if spanish else mode["line"],
        "help_types": list(mode["help_types"]),
        "situations": list(mode["situations"]),
    }


def display_modes(spanish=False):
    """The six modes ready to show: slug, name, the plain line,
    the tonight-first help types, and the full situation list,
    in Spanish when the site is in Spanish."""
    return [_display(MODES[slug], spanish) for slug in MODE_ORDER]


def display_mode(mode, spanish=False):
    """One mode ready to show, same shape as display_modes."""
    if mode is None:
        return None
    return _display(mode, spanish)
