"""Situation pages for Verified Aid: "what do I do right now?"

Each situation is a plain, generic plan — first call, backups,
tonight, tomorrow — plus the help types to pull REAL listings for
from the directory, in the professional's own county or ZIP first.
No organization, phone number, or bed is written in this file.
If the directory has no verified listing of a kind in that county,
the page says so and shows the linked counties' real listings
instead. 911, 988, and 211 are the only numbers named here,
because they are the national emergency / crisis / referral
numbers, not listings.

These pages are for approved, paid professionals only, like the
rest of the directory. They do not replace 911, agency policy,
clinical judgment, or mandated reporting — that sentence is on
every page and every printed handout.
"""

DISCLAIMER = (
    "This page does not replace 911, your agency's policy, clinical "
    "judgment, or mandated reporting. If someone is in danger right "
    "now, call 911. For a mental health crisis, call or text 988. "
    "Listings show what organizations publish; hours, beds, and funds "
    "change, so call before you send or bring a person anywhere. "
    "Nothing here is a live bed or funds board.")

# first / backup: help-type codes, in the order a professional
# would try them. The app pulls verified listings for these types
# from the chosen county or ZIP, then linked counties, then
# nationwide lines. categories may be added where a broad category
# is the honest net (for example domestic violence).
SITUATIONS = {
    "homeless-at-2am": {
        "title": "Person with nowhere to sleep, late at night",
        "who": "Police, dispatch, EMS, outreach, clergy, shelter staff",
        "summary": "It is the middle of the night and a person in "
                   "front of you has nowhere safe to sleep.",
        "first_types": ["emergency_shelter", "winter_shelter",
                        "warming_station"],
        "backup_types": ["crisis_suicide_help",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["food_pantry_groceries", "hot_meals",
                           "clothing", "hygiene_showers_laundry",
                           "family_support_case_management",
                           "id_documents"],
        "tonight": [
            "Ask what the person needs most right now: sleep, safety, "
            "warmth, medicine, or a ride. Check for medical danger "
            "first and call 911 if there is any.",
            "Call the shelter before going. Ask about last intake, "
            "ID, couples, pets, wheelchair access, and whether an "
            "officer or worker can bring the person in.",
            "If the first place says no or does not answer, work down "
            "the backup list, then call 211 for a live specialist.",
            "Give the person the printed handout so the plan survives "
            "a dead phone.",
        ],
        "tomorrow": [
            "Food, a shower, and clean clothes first — they make "
            "every other appointment possible.",
            "Case management and ID help, so tonight's bed can become "
            "a housing plan.",
        ],
        "notes": "Winter shelters and warming stations open on "
                 "season dates and temperature rules, and a "
                 "last-season listing is never current until the "
                 "organization confirms it. Check the season line "
                 "on every listing and call before going.",
    },
    "dv-wont-go-to-shelter": {
        "title": "Domestic violence victim who will not go to a shelter",
        "who": "Police, victim advocates, EMS, hospital staff, clergy",
        "summary": "The person is not safe at home but does not want "
                   "a shelter. Safety planning still matters.",
        "first_types": ["domestic_violence"],
        "backup_types": ["sexual_assault", "legal_aid",
                         "crisis_suicide_help"],
        "tomorrow_types": ["legal_aid", "emergency_financial_help",
                           "pet_help", "phone_internet_help",
                           "family_support_case_management"],
        "tonight": [
            "If there is danger right now, call 911. Follow your "
            "agency's domestic violence policy and any mandated "
            "reporting duty.",
            "Offer a call to the local hotline together. A hotline can "
            "safety-plan with someone who never enters a shelter.",
            "Ask what would help tonight: a safe phone, a ride to "
            "family, a lock change, a place for the dog, medical care.",
            "Only print or hand over paper if the person says it is "
            "safe to carry. Paper can put a person in danger.",
        ],
        "tomorrow": [
            "Legal aid for a protective order and custody questions.",
            "Victim advocacy, emergency funds, and pet help, in the "
            "order the person chooses.",
        ],
        "notes": "No domestic violence address is ever shown on "
                 "Verified Aid, including print. Do not write one on "
                 "a handout.",
    },
    "overdose-survivor": {
        "title": "Overdose survivor who refuses the hospital",
        "who": "EMS, fire, police, peer coaches, addiction counselors",
        "summary": "The person survived and is awake, but will not "
                   "go to the hospital. The next hours matter.",
        "first_types": ["detox", "addiction_treatment"],
        "backup_types": ["crisis_suicide_help", "mental_health",
                         "recovery_housing_support"],
        "tomorrow_types": ["addiction_treatment",
                           "recovery_housing_support", "support_groups",
                           "medical_care", "public_benefits"],
        "tonight": [
            "Medical danger comes first: follow your clinical "
            "protocol and call 911 again if the person worsens. "
            "This page is not medical advice.",
            "Offer detox and treatment intake numbers that answer "
            "day and night, and call together if the person agrees.",
            "Ask about same-day intake, no-insurance rules, and "
            "whether a peer coach can follow up.",
            "Leave naloxone information and the printed handout where "
            "your policy allows.",
        ],
        "tomorrow": [
            "Treatment intake, recovery housing, and a medical "
            "check, booked while motivation is high.",
            "Benefits and ID help if insurance is the barrier.",
        ],
        "notes": "Never promise a detox bed. Intake answers change "
                 "by the hour; the phone call is the real check.",
    },
    "suicidal-teen": {
        "title": "Teen talking about suicide",
        "who": "School counselors, police, EMS, clergy, youth workers",
        "summary": "A young person is talking about ending their "
                   "life, or someone is worried they might.",
        "first_types": ["crisis_suicide_help"],
        "backup_types": ["mental_health", "youth_services"],
        "tomorrow_types": ["mental_health", "youth_services",
                           "family_support_case_management",
                           "support_groups"],
        "tonight": [
            "If the teen may act now or has a plan and means, call "
            "911 and stay with them. Call or text 988 together.",
            "Follow your school or agency policy, guardian "
            "notification rules, and mandated reporting exactly.",
            "Call local crisis or mobile crisis listings and ask "
            "about youth intake and age rules.",
            "Do not promise secrecy you cannot keep.",
        ],
        "tomorrow": [
            "A booked mental health appointment, not just a phone "
            "number, and a school or family support contact.",
            "Youth services if home is part of the problem.",
        ],
        "notes": "This page does not assess risk. Clinical judgment "
                 "and your agency's policy decide the response.",
    },
    "older-person-no-heat": {
        "title": "Older person at home with no heat",
        "who": "EMS, fire, police, aging services, clergy, utilities staff",
        "summary": "An older person is cold at home — no heat, no "
                   "power, or a furnace that stopped.",
        "first_types": ["gas_heating_cooling_help", "power_bill_help"],
        "backup_types": ["warming_station", "winter_shelter",
                         "seniors_aging_services",
                         "emergency_financial_help", "disaster_relief"],
        "tomorrow_types": ["home_repair_weatherization",
                           "seniors_aging_services", "food_pantry_groceries",
                           "home_health", "transportation"],
        "tonight": [
            "Check the person, not just the house: confusion, "
            "shivering, medicine, oxygen, and carbon monoxide risk "
            "come first. Call 911 for medical danger.",
            "Call heating and power-bill listings and ask about "
            "crisis or after-hours help and what papers are needed.",
            "If the home cannot be made safe tonight, use the shelter "
            "and emergency funds backups and call 211.",
            "Adult protective concerns follow your mandated reporting "
            "duty and agency policy.",
        ],
        "tomorrow": [
            "Weatherization, home repair, meals, and aging services "
            "so the next cold night is not an emergency.",
        ],
        "notes": "Crisis heating money runs out and refills. A dated "
                 "funding note on a listing is not a live balance.",
    },
    "jail-release-nothing": {
        "title": "Released from jail with nothing",
        "who": "Jail and reentry staff, probation, police, clergy",
        "summary": "No home, no ID, no phone, no medicine, no ride — "
                   "and it may be night.",
        "first_types": ["reentry", "emergency_shelter"],
        "backup_types": ["emergency_financial_help", "clothing",
                         "transportation"],
        "tomorrow_types": ["id_documents", "public_benefits",
                           "employment", "medical_care", "legal_aid",
                           "phone_internet_help"],
        "tonight": [
            "Sleep first. Call shelters and ask the record, ID, and "
            "last-intake rules out loud — do not send a person to a "
            "door that will turn them away.",
            "Clothes, food, and a ride if a listing publishes them.",
            "Print the handout. A person with no phone needs paper.",
        ],
        "tomorrow": [
            "ID and documents first; benefits, work, and housing "
            "usually need them.",
            "Medicine and medical care, then legal aid for license, "
            "record, or court questions.",
        ],
        "notes": "Record rules differ by program and change. The "
                 "barrier fields show only what is published; "
                 "'call to ask' means call.",
    },
    "child-left-at-scene": {
        "title": "Child left at a scene",
        "who": "Police, EMS, child protective services, schools",
        "summary": "A child is alone after an arrest, a crash, or a "
                   "call, and family cannot be reached yet.",
        "first_types": ["youth_services",
                        "family_support_case_management"],
        "backup_types": ["crisis_suicide_help", "childcare",
                         "emergency_shelter"],
        "tomorrow_types": ["diapers_baby_supplies", "clothing",
                           "food_pantry_groceries", "childcare",
                           "legal_aid"],
        "tonight": [
            "Your agency's policy and mandated reporting decide this "
            "one. Call child protective services and 911 as your "
            "policy requires; this page never replaces that call.",
            "Keep the child warm, fed, and with a safe adult while "
            "the official process runs.",
            "Kinship family who can take the child may need beds, "
            "food, diapers, and childcare today — the listings below "
            "are for that practical help.",
        ],
        "tomorrow": [
            "Supplies and childcare for the family member who stepped "
            "in, and legal aid for custody questions.",
        ],
        "notes": "No listing here is a placement. Placement belongs "
                 "to child protective services and the court.",
    },
    "stranded-traveler": {
        "title": "Stranded traveler with no money",
        "who": "Police, dispatch, clergy, librarians, motel and station staff",
        "summary": "Broken car, missed bus, no gas money, far from home.",
        "first_types": ["emergency_financial_help", "transportation"],
        "backup_types": ["emergency_shelter", "winter_shelter",
                         "warming_station", "hot_meals",
                         "information_referral"],
        "tomorrow_types": ["car_repair", "food_pantry_groceries",
                           "family_support_case_management"],
        "tonight": [
            "Ask what gets the person home: gas, a bus ticket, a "
            "motel night, or a car repair. Each has different rules.",
            "Call emergency funds listings and ask about vouchers, "
            "ID, and whether help is for residents only.",
            "If nothing is open, shelter and a hot meal tonight, "
            "funds offices in the morning. Call 211 for a specialist.",
        ],
        "tomorrow": [
            "Car repair and funds offices when they open, with the "
            "papers their listings say to bring.",
        ],
        "notes": "Voucher money is small and runs out. Call before "
                 "promising a motel or a ticket.",
    },
    "hospital-discharge-no-home": {
        "title": "Hospital discharge with no home to go to",
        "who": "Hospital discharge and ER staff, social workers, EMS",
        "summary": "The patient is being discharged, may still be "
                   "sick, and has no home.",
        "first_types": ["emergency_shelter", "home_health"],
        "backup_types": ["medical_care", "emergency_financial_help",
                         "transportation"],
        "tomorrow_types": ["pharmacy_prescription_help",
                           "family_support_case_management",
                           "public_benefits", "permanent_affordable_housing",
                           "disability_services"],
        "tonight": [
            "Call the shelter with the real medical picture: oxygen, "
            "wounds, wheelchair, medicine, follow-up. A shelter mat "
            "is not medical respite.",
            "Ask who accepts hospital referrals and what papers must "
            "travel with the patient.",
            "Book the ride and the pharmacy stop before discharge, "
            "not after.",
        ],
        "tomorrow": [
            "Prescription help, benefits, case management, and a "
            "housing plan with the follow-up appointment written down.",
        ],
        "notes": "Medical limits are the shelter's call. Barrier "
                 "fields show published rules only; call and describe "
                 "the patient.",
    },
}
