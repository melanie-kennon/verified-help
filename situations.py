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
# Simple headings for the situations page, in page order. Every
# situation carries one of these exact group names.
SITUATION_GROUPS = [
    "Tonight and safety",
    "Health and crisis",
    "Children, family, and older people",
    "Home, money, and food",
    "Papers, records, and coming home",
    "Rides, pets, and everyday needs",
]

SITUATIONS = {
    "homeless-at-2am": {
        "group": "Tonight and safety",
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
        "group": "Tonight and safety",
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
        "group": "Health and crisis",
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
        "group": "Health and crisis",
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
        "group": "Children, family, and older people",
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
        "group": "Papers, records, and coming home",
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
        "group": "Children, family, and older people",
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
        "group": "Tonight and safety",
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
        "group": "Health and crisis",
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

# Added Dec 10, 2026 (Melanie: situations "much much bigger").
# Same rules as above: plain generic plans, real listings pulled
# by help type, 911 / 988 / 211 the only numbers, no organization
# named, no bed or money ever promised.
SITUATIONS.update({
    "dv-fleeing-tonight": {
        "group": "Tonight and safety",
        "title": "Fleeing domestic violence tonight",
        "who": "Police, victim advocates, EMS, hospital staff, clergy",
        "summary": "The person has to leave now and needs a safe "
                   "place the abuser cannot find.",
        "first_types": ["domestic_violence"],
        "backup_types": ["crisis_suicide_help", "sexual_assault",
                         "emergency_financial_help"],
        "tomorrow_types": ["legal_aid", "pet_help",
                           "phone_internet_help",
                           "family_support_case_management",
                           "clothing"],
        "tonight": [
            "Danger right now means 911. Follow your agency's "
            "domestic violence policy and any mandated reporting "
            "duty, especially where children are involved.",
            "Call the local hotline together from a safe phone. "
            "Ask about children, pets, wheelchair access, and how "
            "the person gets there without being followed.",
            "Do not put a shelter address in a text, a report the "
            "abuser might see, or on paper. Verified Aid never "
            "shows one.",
            "Only hand over paper if the person says it is safe to "
            "carry. A tracked phone can give away a location — "
            "ask the hotline about phone safety.",
        ],
        "tomorrow": [
            "Legal aid for a protective order, then clothes, a "
            "safe phone, and pet help in the order the person picks.",
        ],
        "notes": "Never promise a shelter bed. Hotlines safety-plan "
                 "even when their own shelter is full, so call anyway.",
    },
    "house-fire": {
        "group": "Tonight and safety",
        "title": "House fire — home is gone or unlivable",
        "who": "Fire, police, EMS, clergy, school and county staff",
        "summary": "A family is standing outside a burned home with "
                   "what they are wearing.",
        "first_types": ["disaster_relief", "emergency_shelter"],
        "backup_types": ["emergency_financial_help", "clothing",
                         "hot_meals", "information_referral"],
        "tomorrow_types": ["id_documents", "furniture_household_goods",
                           "rental_assistance", "legal_aid",
                           "family_support_case_management"],
        "tonight": [
            "911 and the fire department first. Nobody goes back "
            "inside until the fire department says so — not for "
            "medicine, papers, or pets.",
            "Check medicine, glasses, baby supplies, and pets. "
            "Call disaster relief and shelter listings and ask "
            "what they do the first night and what proof they need.",
            "Call 211 if the first listings do not answer.",
        ],
        "tomorrow": [
            "ID and documents, clothes and furniture, rental help, "
            "and legal aid for landlord or insurance questions.",
        ],
        "notes": "Disaster help rules and money differ by fire and "
                 "by county. Call before promising a motel or funds.",
    },
    "living-in-car": {
        "group": "Tonight and safety",
        "title": "Living or sleeping in a car",
        "who": "Police, outreach, clergy, librarians, school staff",
        "summary": "The car is the home. It may be cold, unsafe, or "
                   "about to be towed.",
        "first_types": ["emergency_shelter", "winter_shelter",
                        "warming_station"],
        "backup_types": ["hot_meals", "hygiene_showers_laundry",
                         "emergency_financial_help"],
        "tomorrow_types": ["family_support_case_management",
                           "car_repair", "id_documents",
                           "rental_assistance", "public_benefits"],
        "tonight": [
            "Check cold, heat, carbon monoxide, medicine, and "
            "children first. Call 911 for medical danger.",
            "Call shelters before going and ask last intake, ID, "
            "pets, couples, and whether the car can park there.",
            "Some people will not leave the car. A meal, a shower, "
            "and a printed handout still help.",
        ],
        "tomorrow": [
            "Case management, car repair, ID, and rental help so "
            "the car stops being the plan.",
        ],
        "notes": "Safe-parking rules are local and change. Only "
                 "send a person to a lot a listing really publishes.",
    },
    "couple-together": {
        "group": "Tonight and safety",
        "title": "Couple who need to stay together",
        "who": "Police, outreach, shelter and hospital staff, clergy",
        "summary": "Two adults will not split up, and many shelters "
                   "separate men and women.",
        "first_types": ["emergency_shelter", "winter_shelter"],
        "backup_types": ["warming_station", "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["family_support_case_management",
                           "rental_assistance", "hot_meals",
                           "id_documents"],
        "tonight": [
            "Ask the couples rule out loud on every call: same "
            "room, same building, or turned away. Check the "
            "couples barrier field, then call anyway.",
            "Ask about marriage papers, ID, pets, and medical needs "
            "before anyone travels.",
            "If nothing takes couples, call 211 and emergency funds "
            "listings before asking them to split.",
        ],
        "tomorrow": [
            "Case management and rental help together, not two "
            "separate plans.",
        ],
        "notes": "'Call to ask' on the couples field means the "
                 "listing does not publish it. Do not guess.",
    },
    "veteran-homeless": {
        "group": "Tonight and safety",
        "title": "Veteran with nowhere to sleep",
        "who": "Police, outreach, veterans workers, clergy, EMS",
        "summary": "A veteran needs a bed tonight and may qualify "
                   "for help other people cannot get.",
        "first_types": ["veterans_services", "emergency_shelter"],
        "backup_types": ["winter_shelter", "crisis_suicide_help",
                         "emergency_financial_help"],
        "tomorrow_types": ["permanent_affordable_housing",
                           "public_benefits", "medical_care",
                           "mental_health", "id_documents"],
        "tonight": [
            "Sleep first. Call veterans listings and shelters and "
            "ask what proof of service is needed tonight, and what "
            "happens if the person has no papers.",
            "For a mental health crisis call or text 988; for "
            "danger right now call 911.",
            "Do not make the person retell their service to get a bed.",
        ],
        "tomorrow": [
            "Veterans housing and benefits, medical and mental "
            "health care, and ID or discharge papers.",
        ],
        "notes": "Discharge status rules differ by program. Ask on "
                 "the call; never decide eligibility yourself.",
    },
    "intoxicated-tonight": {
        "group": "Tonight and safety",
        "title": "Intoxicated person who needs a safe place",
        "who": "Police, EMS, fire, shelter and ER staff",
        "summary": "The person is drunk or high, may be refused by "
                   "shelters, and the weather may kill them.",
        "first_types": ["emergency_shelter", "warming_station",
                        "winter_shelter"],
        "backup_types": ["detox", "crisis_suicide_help",
                         "addiction_treatment"],
        "tomorrow_types": ["addiction_treatment", "detox",
                           "recovery_housing_support", "hot_meals",
                           "medical_care"],
        "tonight": [
            "Medical danger first, and do not assume it is only "
            "alcohol or drugs — head injury, diabetes, and cold "
            "can look the same. Follow protocol and call 911.",
            "Ask the sobriety rule out loud before going. Check the "
            "intoxicated and sobriety barrier fields, then call.",
            "Offer detox numbers without making treatment the price "
            "of a warm place tonight.",
        ],
        "tomorrow": [
            "Detox or treatment intake if the person wants it, a "
            "meal, and a medical check.",
        ],
        "notes": "A shelter that took someone intoxicated last "
                 "winter may not tonight. The phone call decides.",
    },
    "sexual-assault": {
        "group": "Tonight and safety",
        "title": "Sexual assault — help right now",
        "who": "Police, victim advocates, EMS, hospital and school staff",
        "summary": "Someone was assaulted, or just told you they "
                   "were. Their choices lead.",
        "first_types": ["sexual_assault"],
        "backup_types": ["domestic_violence", "crisis_suicide_help",
                         "medical_care"],
        "tomorrow_types": ["legal_aid", "mental_health",
                           "support_groups",
                           "family_support_case_management"],
        "tonight": [
            "Danger or injuries right now mean 911. Follow your "
            "agency's policy and mandated reporting exactly, "
            "especially for a child or a vulnerable adult.",
            "Offer the hotline and an advocate before questions. "
            "An advocate can explain medical care and exam choices.",
            "Medical care and exams can be time-sensitive, so ask "
            "the hotline or hospital soon — but the person decides "
            "what happens to their body and whether to report, "
            "where the law and policy allow that choice.",
            "Only hand over paper if it is safe to carry.",
        ],
        "tomorrow": [
            "Advocacy, medical follow-up, counseling, and legal aid "
            "in the order the person chooses.",
        ],
        "notes": "Never promise an exam, a bed, or a case outcome. "
                 "No domestic violence address is ever shown here.",
    },
    "human-trafficking": {
        "group": "Tonight and safety",
        "title": "Possible human trafficking",
        "who": "Police, EMS, hospital, school and shelter staff, clergy",
        "summary": "Someone may be controlled, forced to work, or "
                   "unable to leave or speak freely.",
        "first_types": ["human_trafficking"],
        "backup_types": ["domestic_violence", "sexual_assault",
                         "crisis_suicide_help", "legal_aid"],
        "tomorrow_types": ["legal_aid", "medical_care", "mental_health",
                           "id_documents",
                           "family_support_case_management"],
        "tonight": [
            "Immediate danger means 911. Follow your agency's "
            "trafficking policy and mandated reporting — a minor "
            "changes the duty, so know yours.",
            "Do not confront a suspected trafficker or try a rescue "
            "yourself. Talk with the person alone only if it is "
            "safe, and use a real interpreter, never the person "
            "who came with them.",
            "Call a trafficking listing for safety planning. The "
            "person may not be ready to leave; a safe number they "
            "can use later still matters.",
        ],
        "tomorrow": [
            "Legal aid, medical and mental health care, and ID help "
            "through an advocate, at the person's pace.",
        ],
        "notes": "This page does not decide whether trafficking "
                 "happened. Policy, training, and advocates do.",
    },
    "suicidal-adult": {
        "group": "Health and crisis",
        "title": "Adult talking about suicide",
        "who": "Police, EMS, dispatch, clergy, counselors, shelter staff",
        "summary": "An adult is talking about ending their life, "
                   "or someone is worried they might.",
        "first_types": ["crisis_suicide_help"],
        "backup_types": ["mental_health", "emergency_shelter"],
        "tomorrow_types": ["mental_health", "support_groups",
                           "family_support_case_management",
                           "public_benefits"],
        "tonight": [
            "If the person may act now or has a plan and means, "
            "call 911 and stay with them if it is safe. Call or "
            "text 988 together.",
            "Follow your agency's crisis and custody policy exactly. "
            "This page does not assess risk.",
            "Call local crisis or mobile crisis listings and ask "
            "who can come, where, and how fast.",
            "Do not promise secrecy you cannot keep.",
        ],
        "tomorrow": [
            "A booked mental health appointment and a person who "
            "will check in, not just a phone number.",
        ],
        "notes": "A calm person can still be in danger. Clinical "
                 "judgment and policy decide the response.",
    },
    "mental-health-crisis": {
        "group": "Health and crisis",
        "title": "Mental health crisis, not suicidal",
        "who": "Police, EMS, dispatch, clergy, shelter and school staff",
        "summary": "Panic, psychosis, mania, or a breakdown — the "
                   "person needs help, not just a bed.",
        "first_types": ["crisis_suicide_help", "mental_health"],
        "backup_types": ["medical_care", "emergency_shelter",
                         "information_referral"],
        "tomorrow_types": ["mental_health", "pharmacy_prescription_help",
                           "support_groups",
                           "family_support_case_management"],
        "tonight": [
            "Danger to anyone right now means 911. Call or text 988 "
            "for a crisis even when suicide is not mentioned.",
            "Rule out medical danger first — infection, head injury, "
            "and missed medicine can look like a mental illness.",
            "Call crisis and mental health listings and ask about "
            "walk-in, mobile crisis, drop-off, and insurance rules.",
            "Keep it quiet and simple: one person talking, plain "
            "words, no crowd.",
        ],
        "tomorrow": [
            "A booked appointment, medicine help, and case "
            "management so the next crisis has a name to call.",
        ],
        "notes": "This page is not a diagnosis. Intake rules and "
                 "beds change by the hour; call before going.",
    },
    "detox-wanted-now": {
        "group": "Health and crisis",
        "title": "Detox or treatment wanted now",
        "who": "EMS, police, peer coaches, counselors, ER staff, clergy",
        "summary": "The person is asking for detox or treatment "
                   "today. That window can close fast.",
        "first_types": ["detox", "addiction_treatment"],
        "backup_types": ["crisis_suicide_help", "mental_health",
                         "medical_care"],
        "tomorrow_types": ["recovery_housing_support", "support_groups",
                           "public_benefits", "id_documents",
                           "employment"],
        "tonight": [
            "Withdrawal can be medically dangerous. Follow clinical "
            "protocol and call 911 for seizures, confusion, or "
            "other medical danger. This page is not medical advice.",
            "Call intake numbers together while the person is with "
            "you. Ask same-day intake, no-insurance rules, what to "
            "bring, and how the person gets there.",
            "If the first place is full, ask who they call next and "
            "keep calling down the list.",
        ],
        "tomorrow": [
            "Recovery housing, benefits and ID if insurance is the "
            "barrier, and a peer or support contact.",
        ],
        "notes": "Never promise a detox bed or a start date. Intake "
                 "answers change by the hour.",
    },
    "no-medicine": {
        "group": "Health and crisis",
        "title": "No medicine — insulin, inhaler, or daily pills",
        "who": "EMS, hospital and clinic staff, pharmacists, clergy",
        "summary": "Medicine is lost, stolen, unaffordable, or left "
                   "in a home the person cannot enter.",
        "first_types": ["pharmacy_prescription_help", "medical_care"],
        "backup_types": ["emergency_financial_help", "home_health",
                         "information_referral"],
        "tomorrow_types": ["public_benefits", "medical_care",
                           "transportation",
                           "family_support_case_management"],
        "tonight": [
            "Symptoms now — trouble breathing, confusion, chest "
            "pain — mean 911, not a directory. This page is not "
            "medical advice.",
            "Call the prescriber or pharmacy first if they are known; "
            "then prescription-help and clinic listings. Ask about "
            "emergency refills, cost, and what proof is needed.",
            "Never share someone else's medicine or guess a dose.",
        ],
        "tomorrow": [
            "A regular clinic, benefits or coverage help, and a "
            "ride plan so refills stop being emergencies.",
        ],
        "notes": "Prescription money runs out and rules differ by "
                 "drug. Call before promising a refill is covered.",
    },
    "dental-pain": {
        "group": "Health and crisis",
        "title": "Bad dental pain with no dentist",
        "who": "Clinic and ER staff, school nurses, clergy, case workers",
        "summary": "A tooth hurts badly and the person has no "
                   "dentist, no insurance, or no money.",
        "first_types": ["dental_care"],
        "backup_types": ["medical_care", "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["public_benefits", "pharmacy_prescription_help",
                           "transportation"],
        "tonight": [
            "Swelling with fever, or trouble breathing or "
            "swallowing, is medical danger — call 911 or get "
            "emergency care. This page is not medical advice.",
            "Call dental listings and ask about emergency slots, "
            "walk-in rules, sliding-scale cost, and what to bring.",
            "Ask what the first visit really covers; an exam is not "
            "always a pulled or fixed tooth.",
        ],
        "tomorrow": [
            "Coverage and benefits help, prescription help, and a "
            "ride to the appointment.",
        ],
        "notes": "Low-cost dental slots fill fast and waitlists are "
                 "real. A listing is not an appointment.",
    },
    "disabled-wheelchair": {
        "group": "Health and crisis",
        "title": "Disabled person or wheelchair user with nowhere to go",
        "who": "Police, EMS, hospital, disability and shelter staff",
        "summary": "A bed is not help if the door, bathroom, or "
                   "ride does not work for the person.",
        "first_types": ["disability_services", "emergency_shelter"],
        "backup_types": ["home_health", "transportation",
                         "emergency_financial_help"],
        "tomorrow_types": ["permanent_affordable_housing",
                           "public_benefits", "medical_care",
                           "family_support_case_management"],
        "tonight": [
            "Ask the person what they need: step-free entry, "
            "accessible bathroom, a real bed, power for equipment, "
            "a service animal, an interpreter, help with medicine.",
            "Say those needs out loud on every shelter call. A mat "
            "on a floor up a flight of stairs is not a placement.",
            "Book a ride that fits the chair or equipment, not just "
            "any ride. Call 911 for medical danger.",
        ],
        "tomorrow": [
            "Disability services, accessible housing, benefits, and "
            "home health.",
        ],
        "notes": "A service animal is not a pet, and accessibility "
                 "fields show only what is published. Call and ask.",
    },
})

SITUATIONS.update({
    "pregnant-nowhere": {
        "group": "Children, family, and older people",
        "title": "Pregnant with nowhere to sleep",
        "who": "Hospital and clinic staff, police, clergy, case workers",
        "summary": "A pregnant person needs a safe bed, care, and "
                   "food — tonight, not after a waitlist.",
        "first_types": ["pregnancy_maternal", "emergency_shelter"],
        "backup_types": ["domestic_violence", "medical_care",
                         "emergency_financial_help"],
        "tomorrow_types": ["food_benefits", "diapers_baby_supplies",
                           "public_benefits",
                           "family_support_case_management",
                           "transitional_housing"],
        "tonight": [
            "Labor, bleeding, bad pain, or other medical danger "
            "means 911. This page is not medical advice.",
            "Call pregnancy and shelter listings and ask about "
            "pregnancy rules, other children, partners, and how "
            "late in pregnancy they accept someone.",
            "Ask privately whether home is unsafe. No domestic "
            "violence address is ever shown here.",
        ],
        "tomorrow": [
            "Prenatal care, food benefits, baby supplies, and "
            "housing that still works after the baby comes.",
        ],
        "notes": "Some programs take only certain stages of "
                 "pregnancy. Ask on the call; never promise a bed.",
    },
    "family-with-kids": {
        "group": "Children, family, and older people",
        "title": "Family with kids and nowhere to sleep",
        "who": "Police, school staff, clergy, shelter and county staff",
        "summary": "A parent and children need one safe place "
                   "together, plus food and school tomorrow.",
        "first_types": ["emergency_shelter",
                        "family_support_case_management"],
        "backup_types": ["emergency_financial_help", "winter_shelter",
                         "information_referral"],
        "tomorrow_types": ["hot_meals", "diapers_baby_supplies",
                           "childcare", "rental_assistance",
                           "holiday_school_supplies"],
        "tonight": [
            "Call before going and say the real picture: ages, how "
            "many adults, a baby, a pet, a wheelchair, ID or none.",
            "Ask last intake and whether the whole family stays "
            "together. Splitting a family is a last resort, and "
            "child safety duties still apply.",
            "If shelters say no, call 211 and emergency funds "
            "listings before a car or the street becomes the plan.",
        ],
        "tomorrow": [
            "School contact, childcare, food, and rental help with "
            "one case manager if possible.",
        ],
        "notes": "Family beds are the scarcest beds. A listing is "
                 "not a room; the phone call is the real check.",
    },
    "baby-supplies": {
        "group": "Children, family, and older people",
        "title": "Baby with no diapers or formula",
        "who": "Clinic and school staff, clergy, police, case workers",
        "summary": "The baby needs to eat and be changed today, "
                   "and the parent has nothing left.",
        "first_types": ["diapers_baby_supplies", "food_benefits"],
        "backup_types": ["food_pantry_groceries",
                         "emergency_financial_help", "medical_care"],
        "tomorrow_types": ["public_benefits", "childcare",
                           "pregnancy_maternal",
                           "family_support_case_management"],
        "tonight": [
            "A sick, dehydrated, or hard-to-wake baby is medical "
            "danger — call 911. This page is not medical advice.",
            "Call baby-supply and pantry listings and ask formula "
            "kind, diaper size, ID, and how often a family can come.",
            "Do not tell a parent to water down formula. If nothing "
            "is open, call 211 and emergency funds listings.",
        ],
        "tomorrow": [
            "Food benefits, a regular diaper source, childcare, and "
            "a clinic contact.",
        ],
        "notes": "Formula kinds are not all the same and stock "
                 "changes. Ask what is really on the shelf.",
    },
    "teen-runaway": {
        "group": "Children, family, and older people",
        "title": "Teen who ran away or was put out",
        "who": "Police, school staff, youth workers, clergy, librarians",
        "summary": "A young person is out tonight and may not be "
                   "safe going home.",
        "first_types": ["youth_services", "crisis_suicide_help"],
        "backup_types": ["emergency_shelter",
                         "family_support_case_management",
                         "human_trafficking"],
        "tomorrow_types": ["mental_health", "education_ged",
                           "legal_aid", "clothing"],
        "tonight": [
            "Your agency's policy, guardian rules, and mandated "
            "reporting decide this one. Call 911 or child "
            "protective services as policy requires.",
            "Ask why home is not safe before anyone sends the teen "
            "back. An adult shelter is usually not the place for a "
            "minor — ask age rules on every call.",
            "Call youth listings about runaway and safe-place rules, "
            "and watch for trafficking danger.",
        ],
        "tomorrow": [
            "School contact, counseling, legal aid, and a safe "
            "adult who knows the plan.",
        ],
        "notes": "No listing here is a placement. Placement belongs "
                 "to child protective services and the court.",
    },
    "lgbtq-youth": {
        "group": "Children, family, and older people",
        "title": "LGBTQ youth put out or unsafe at home",
        "who": "School staff, youth workers, police, clergy, counselors",
        "summary": "A young person was put out, or home is unsafe "
                   "because of who they are.",
        "first_types": ["youth_services", "crisis_suicide_help"],
        "backup_types": ["emergency_shelter", "mental_health",
                         "human_trafficking"],
        "tomorrow_types": ["mental_health", "education_ged",
                           "legal_aid", "support_groups"],
        "tonight": [
            "Policy, guardian rules, and mandated reporting still "
            "apply. Danger now means 911; a crisis means 988.",
            "Use the name and words the young person gives you. Do "
            "not out them to family, school, or a shelter.",
            "Ask each listing plainly whether LGBTQ youth are safe "
            "and welcome there, and what the sleeping rules are.",
        ],
        "tomorrow": [
            "School contact, counseling the young person trusts, "
            "legal aid, and support groups.",
        ],
        "notes": "Welcoming is a question to ask, not a guess to "
                 "make from a name or a faith tradition.",
    },
    "school-kid-homeless": {
        "group": "Children, family, and older people",
        "title": "School child who is homeless",
        "who": "Teachers, counselors, school nurses, bus and county staff",
        "summary": "A student is in a car, a motel, a shelter, or "
                   "doubled up — and still has school tomorrow.",
        "first_types": ["family_support_case_management",
                        "emergency_shelter"],
        "backup_types": ["youth_services", "food_pantry_groceries",
                         "emergency_financial_help"],
        "tomorrow_types": ["holiday_school_supplies", "clothing",
                           "transportation", "rental_assistance",
                           "childcare"],
        "tonight": [
            "Tell the school district's homeless liaison. Ask about "
            "McKinney-Vento rights — enrollment, records, meals, "
            "and rides to the school of origin can be covered, and "
            "the liaison knows the real rules.",
            "Follow mandated reporting and school policy. Homeless "
            "is not the same as neglected; know the difference.",
            "Find the family a bed and food tonight from the real "
            "listings below.",
        ],
        "tomorrow": [
            "School supplies, clothes, a ride plan, and housing "
            "help for the whole family.",
        ],
        "notes": "This page is not legal advice about school "
                 "rights. The district liaison is the real source.",
    },
    "senior-alone": {
        "group": "Children, family, and older people",
        "title": "Older person alone with no food or help",
        "who": "EMS, fire, police, aging services, clergy, neighbors' callers",
        "summary": "An older person is alone, not eating, and may "
                   "be missing medicine or care.",
        "first_types": ["seniors_aging_services",
                        "food_pantry_groceries"],
        "backup_types": ["hot_meals", "home_health",
                         "emergency_financial_help"],
        "tomorrow_types": ["home_health", "caregiver_respite",
                           "public_benefits", "transportation",
                           "home_repair_weatherization"],
        "tonight": [
            "Check the person first: confusion, falls, medicine, "
            "heat, water, and whether anyone is taking their "
            "money. Medical danger means 911.",
            "Adult protective concerns follow your mandated "
            "reporting duty and agency policy.",
            "Call aging and food listings and ask about delivered "
            "meals, not just a pantry across town.",
        ],
        "tomorrow": [
            "Home health, benefits, rides, home repair, and a "
            "regular check-in so alone stops meaning unseen.",
        ],
        "notes": "Meal and home-care waitlists are real. Ask what "
                 "starts this week, not only what exists.",
    },
    "evicted-today": {
        "group": "Home, money, and food",
        "title": "Evicted today or locked out",
        "who": "Police, court and county staff, clergy, case workers",
        "summary": "The locks changed, the sheriff came, or the "
                   "landlord put the family out today.",
        "first_types": ["emergency_shelter", "eviction_prevention"],
        "backup_types": ["legal_aid", "emergency_financial_help",
                         "rental_assistance"],
        "tomorrow_types": ["legal_aid", "second_chance_housing",
                           "furniture_household_goods",
                           "id_documents",
                           "family_support_case_management"],
        "tonight": [
            "A bed first, papers second. Call shelters with the "
            "real picture: kids, pets, ID, medicine left inside.",
            "Ask legal aid about belongings, medicine, and papers "
            "still in the home, and any deadline. Do not give legal "
            "advice yourself or send anyone back inside.",
            "Call 211 and emergency funds listings if shelters are full.",
        ],
        "tomorrow": [
            "Legal aid, rental and second-chance housing help, ID, "
            "and furniture when there is a door again.",
        ],
        "notes": "Eviction law and deadlines differ by state and "
                 "case. Rental money runs out; call before promising it.",
    },
    "utility-cut-off": {
        "group": "Home, money, and food",
        "title": "Power or gas cut off, or about to be",
        "who": "County staff, clergy, EMS, aging and case workers",
        "summary": "The lights or heat are off, or a cut-off notice "
                   "has a date on it.",
        "first_types": ["power_bill_help", "gas_heating_cooling_help"],
        "backup_types": ["emergency_financial_help", "warming_station",
                         "disaster_relief"],
        "tomorrow_types": ["home_repair_weatherization",
                           "public_benefits", "legal_aid",
                           "food_pantry_groceries"],
        "tonight": [
            "Oxygen, medical equipment, babies, and older people "
            "come first. Medical danger or carbon monoxide risk "
            "means 911 — never a grill or generator indoors.",
            "Call power and heating listings with the cut-off date "
            "and amount. Ask crisis rules, papers needed, and "
            "whether help goes to the utility or the person.",
            "If the home is not safe tonight, use warming and "
            "shelter backups and call 211.",
        ],
        "tomorrow": [
            "Weatherization, benefits, and legal aid if the bill or "
            "the landlord is the real problem.",
        ],
        "notes": "Crisis utility money runs out and refills. A "
                 "dated funding note is not a live balance.",
    },
    "no-water": {
        "group": "Home, money, and food",
        "title": "No water at home",
        "who": "County staff, EMS, clergy, school and case workers",
        "summary": "Water is cut off, pipes failed, or the well or "
                   "septic stopped working.",
        "first_types": ["water_sewer_bill_help",
                        "emergency_financial_help"],
        "backup_types": ["hygiene_showers_laundry", "disaster_relief",
                         "emergency_shelter"],
        "tomorrow_types": ["home_repair_weatherization", "legal_aid",
                           "public_benefits"],
        "tonight": [
            "Babies, medicine, dialysis, and older people first. "
            "Medical danger means 911.",
            "Call water-bill and emergency funds listings with the "
            "amount and cut-off date. Ask what papers are needed.",
            "A shower and laundry listing helps today even when the "
            "repair takes longer. Do not drink water nobody has "
            "said is safe.",
        ],
        "tomorrow": [
            "Home repair, legal aid for a landlord who will not fix "
            "it, and benefits help.",
        ],
        "notes": "Bill help does not fix pipes, and repair programs "
                 "have waitlists. Ask which problem each listing solves.",
    },
    "no-food-today": {
        "group": "Home, money, and food",
        "title": "No food today",
        "who": "Anyone helping: police, schools, clergy, clinics, libraries",
        "summary": "The person or family has not eaten, or the "
                   "kitchen is empty tonight.",
        "first_types": ["hot_meals", "food_pantry_groceries"],
        "backup_types": ["food_benefits", "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["food_benefits", "public_benefits",
                           "diapers_baby_supplies", "transportation"],
        "tonight": [
            "A meal that is open now beats a pantry next week. "
            "Check hours, then call — hours not published means call.",
            "Ask ID, address, and how-often rules, and whether food "
            "can be picked up for someone with no ride.",
            "No kitchen changes the answer: ready-to-eat food, not "
            "a bag that needs a stove.",
        ],
        "tomorrow": [
            "Food benefits, a regular pantry, baby supplies, and a "
            "ride plan.",
        ],
        "notes": "Pantry stock and meal days change. A listing is "
                 "not a promise of food on the shelf tonight.",
    },
    "benefits-cut-no-income": {
        "group": "Home, money, and food",
        "title": "Benefits cut or no income at all",
        "who": "County and clinic staff, clergy, case workers, schools",
        "summary": "A check stopped, benefits were cut, or a job "
                   "ended and rent is due.",
        "first_types": ["public_benefits", "emergency_financial_help"],
        "backup_types": ["food_pantry_groceries", "legal_aid",
                         "information_referral"],
        "tomorrow_types": ["employment", "job_training", "tax_help",
                           "rental_assistance", "power_bill_help"],
        "tonight": [
            "Ask what is due first: food, medicine, power, or rent. "
            "Solve tonight's one, then the paperwork.",
            "Call benefits listings and ask about appeal deadlines "
            "out loud — a missed deadline can end the case. This "
            "page is not legal or benefits advice.",
            "Emergency funds are small and run out. Call before "
            "promising any amount.",
        ],
        "tomorrow": [
            "Work and training, tax help, and rental or power help "
            "while the appeal or application runs.",
        ],
        "notes": "Eligibility is the agency's call, never this "
                 "page's. Bring the cut-off or denial letter.",
    },
})

SITUATIONS.update({
    "criminal-record": {
        "group": "Papers, records, and coming home",
        "title": "Criminal record blocking a bed, home, or job",
        "who": "Probation, reentry staff, police, clergy, case workers",
        "summary": "Every door asks about the record, and the person "
                   "keeps hearing no.",
        "first_types": ["reentry", "emergency_shelter"],
        "backup_types": ["second_chance_housing",
                         "emergency_financial_help", "legal_aid"],
        "tomorrow_types": ["expungement", "fair_chance_employment",
                           "id_documents", "public_benefits"],
        "tonight": [
            "Ask the record rule out loud on every call — which "
            "offenses, how old, probation or parole limits. Do not "
            "send a person to a door that will turn them away.",
            "Check the criminal-record barrier field, then call. "
            "'Call to ask' means the listing does not publish it.",
            "Court and supervision conditions come first; this page "
            "never overrides them.",
        ],
        "tomorrow": [
            "Second-chance housing, fair-chance jobs, and legal aid "
            "about expungement or record clearing.",
        ],
        "notes": "Record rules differ by program and change. Share "
                 "only what intake needs and policy allows.",
    },
    "reentry-housing-denied": {
        "group": "Papers, records, and coming home",
        "title": "Coming home from prison and housing said no",
        "who": "Reentry and probation staff, clergy, family workers",
        "summary": "Release is set, or already happened, and the "
                   "housing plan fell through.",
        "first_types": ["reentry", "transitional_housing"],
        "backup_types": ["emergency_shelter", "second_chance_housing",
                         "recovery_housing_support"],
        "tomorrow_types": ["id_documents", "fair_chance_employment",
                           "public_benefits", "medical_care",
                           "expungement"],
        "tonight": [
            "Supervision conditions and approved-address rules come "
            "first. A bed the person is not allowed to use is not help.",
            "Call reentry and transitional listings and ask record "
            "rules, waitlists, fees, and what papers travel with "
            "the person.",
            "If release is tonight and nothing is approved, work "
            "the shelter backups and call 211 with the person.",
        ],
        "tomorrow": [
            "ID first, then work, benefits, medicine, and record-"
            "clearing legal aid.",
        ],
        "notes": "Transitional beds have waitlists and fees. Ask "
                 "the real cost and start date; never promise either.",
    },
    "no-id-documents": {
        "group": "Papers, records, and coming home",
        "title": "No ID or documents",
        "who": "Shelter, jail, hospital, school and county staff, clergy",
        "summary": "No photo ID, no birth certificate, no Social "
                   "Security card — so every office says come back.",
        "first_types": ["id_documents"],
        "backup_types": ["emergency_shelter", "legal_aid",
                         "information_referral"],
        "tomorrow_types": ["public_benefits", "employment",
                           "permanent_affordable_housing",
                           "phone_internet_help"],
        "tonight": [
            "A bed tonight should not wait for papers. Check the "
            "no-ID barrier field and ask each shelter out loud.",
            "Ask ID listings the order of the steps, the fees, and "
            "what address papers can be mailed to.",
            "Print the plan. A person with no papers often has no "
            "phone either.",
        ],
        "tomorrow": [
            "Birth certificate, Social Security card, then photo "
            "ID — then benefits, work, and housing that needed them.",
        ],
        "notes": "Fees, forms, and proof rules differ by state. "
                 "This page does not promise any document will be issued.",
    },
    "immigrant-refugee-family": {
        "group": "Papers, records, and coming home",
        "title": "Immigrant or refugee family needing help",
        "who": "School, clinic, clergy, county and shelter staff",
        "summary": "A family needs a bed, food, or care, and "
                   "language or papers are in the way.",
        "first_types": ["immigrant_refugee_services",
                        "emergency_shelter"],
        "backup_types": ["legal_aid", "food_pantry_groceries",
                         "medical_care"],
        "tomorrow_types": ["education_ged", "childcare", "employment",
                           "public_benefits",
                           "family_support_case_management"],
        "tonight": [
            "Use a real interpreter, never a child or a stranger "
            "who came with the family. Danger now means 911.",
            "Ask only what help requires. Do not ask about status "
            "out of curiosity, and follow your agency's policy.",
            "Call listings and ask languages spoken, ID rules, and "
            "whether the whole family can stay together.",
        ],
        "tomorrow": [
            "Legal aid from a real immigration source, school and "
            "childcare, English classes, and work help.",
        ],
        "notes": "Eligibility differs by program and status, and "
                 "this page is not immigration legal advice.",
    },
    "person-with-dog": {
        "group": "Rides, pets, and everyday needs",
        "title": "Person who will not leave their dog or pet",
        "who": "Police, outreach, shelter and hospital staff, clergy",
        "summary": "The pet is family. A bed that refuses the dog "
                   "is a bed the person will refuse.",
        "first_types": ["emergency_shelter", "pet_help"],
        "backup_types": ["winter_shelter", "warming_station",
                         "emergency_financial_help"],
        "tomorrow_types": ["pet_help", "family_support_case_management",
                           "rental_assistance", "hot_meals"],
        "tonight": [
            "Ask the pet rule out loud on every call: size, breed, "
            "crate, shots, and whether the pet sleeps with the person.",
            "A service animal is not a pet. Say which one this is.",
            "If no shelter takes the pet, call pet-help listings "
            "about short boarding or foster before the street wins.",
        ],
        "tomorrow": [
            "Pet food and vet help, and housing that takes the pet "
            "too.",
        ],
        "notes": "Pet rules change with space and season. The pets "
                 "barrier field is a start; the call decides.",
    },
    "pet-in-crisis": {
        "group": "Rides, pets, and everyday needs",
        "title": "Pet in crisis — vet, food, or a safe place",
        "who": "Police, fire, advocates, shelter and county staff",
        "summary": "A pet is hurt, hungry, or has nowhere safe "
                   "while its person gets help.",
        "first_types": ["pet_help"],
        "backup_types": ["emergency_financial_help",
                         "domestic_violence", "disaster_relief"],
        "tomorrow_types": ["family_support_case_management",
                           "rental_assistance", "legal_aid"],
        "tonight": [
            "People in danger come first: 911 for a person, and "
            "your agency's animal policy for the pet.",
            "Call pet listings and ask emergency vet cost, pet food, "
            "and short boarding or foster rules.",
            "In domestic violence, ask the hotline about the pet "
            "too. Never give away a safe location to get a pet back.",
        ],
        "tomorrow": [
            "A regular pet-food source and housing that keeps the "
            "person and pet together.",
        ],
        "notes": "Vet money and boarding space run out. Ask the real "
                 "cost before promising care.",
    },
    "no-ride": {
        "group": "Rides, pets, and everyday needs",
        "title": "No ride to a shelter, dialysis, or appointment",
        "who": "Dispatch, hospital and clinic staff, police, clergy",
        "summary": "Help exists, but it is across town or in the "
                   "next county and there is no car.",
        "first_types": ["transportation"],
        "backup_types": ["emergency_financial_help", "medical_care",
                         "information_referral"],
        "tomorrow_types": ["public_benefits", "car_repair",
                           "family_support_case_management"],
        "tonight": [
            "Missed dialysis or medical danger is not a ride "
            "problem — call the treatment center or 911. This page "
            "is not medical advice.",
            "Call ride listings and ask same-day rules, wheelchair "
            "fit, children and pets, county lines, and cost.",
            "Ask the shelter or clinic too: pickup points and "
            "vouchers are sometimes on the listing.",
        ],
        "tomorrow": [
            "A standing ride plan, benefits that cover medical "
            "rides, and car repair if a car exists.",
        ],
        "notes": "Most rides must be booked ahead. A listing is "
                 "not a ride until someone confirms the pickup.",
    },
    "no-phone": {
        "group": "Rides, pets, and everyday needs",
        "title": "No phone or internet",
        "who": "Shelter, library, school, clinic and county staff, clergy",
        "summary": "No phone means no intake calls, no job calls, "
                   "and no way for help to call back.",
        "first_types": ["phone_internet_help"],
        "backup_types": ["information_referral",
                         "family_support_case_management",
                         "emergency_financial_help"],
        "tomorrow_types": ["id_documents", "public_benefits",
                           "employment", "education_ged"],
        "tonight": [
            "Make tonight's calls together, now, and print the plan "
            "so it survives without a phone.",
            "Call phone listings and ask ID, benefits, and address "
            "rules, and how long a phone really takes.",
            "Agree where messages can be left, with permission, "
            "before the person walks away.",
        ],
        "tomorrow": [
            "ID and benefits if they unlock a phone, then work and "
            "classes that needed a callback number.",
        ],
        "notes": "Free-phone rules and stock change. Never promise "
                 "a phone today until a listing confirms it.",
    },
})


def grouped_situations():
    """[(group name, [(slug, situation), ...]), ...] in page order.

    A situation with a group nobody listed still shows, at the end,
    under its own name — a typo must never hide a plan.
    """
    groups = list(SITUATION_GROUPS)
    for sit in SITUATIONS.values():
        if sit.get("group") not in groups:
            groups.append(sit.get("group") or "More situations")
    return [(group, [(slug, sit) for slug, sit in SITUATIONS.items()
                      if (sit.get("group") or "More situations") == group])
            for group in groups
            if any((sit.get("group") or "More situations") == group
                   for sit in SITUATIONS.values())]


# ---------------------------------------------------------------------------
# "Describe the situation" — plain keyword matching, NOT AI
# ---------------------------------------------------------------------------
# A professional types a few plain words ("mom with two kids and a
# dog, evicted today, no car") and tonight's plan adds the needs
# those words name. This is a fixed word list a person can read,
# below — no AI, no model, no guessing beyond these words, and the
# page says so. The typed words are used for that one page and
# thrown away: never stored, never logged, never sent anywhere
# (the form posts them, so they are not in a web address either).
# A simple "no / not / without" right before a word turns that
# word off ("no kids", "not suicidal"), while needs that ARE the
# "no" ("no food", "no car") are their own rules.

import re as _re


def _rule(key, chip, title, types, slugs, words, urgent=False):
    return {"key": key, "chip": chip, "title": title,
            "types": types, "slugs": slugs, "words": words,
            "urgent": urgent}


# Order is plan order: danger first, then the rest. Types are the
# focused help types for that need; tonight's plan always adds a
# shelter section and a meal section of its own, so a need here
# does not have to repeat them.
KEYWORD_RULES = [
    _rule("suicide", "suicide or self-harm", "Crisis help now",
          ["crisis_suicide_help", "mental_health"], ["suicidal-adult"],
          ["suicidal", "suicide", "kill himself", "kill herself",
           "kill themselves", "end his life", "end her life",
           "end their life", "wants to die", "want to die",
           "self harm", "self-harm", "hurt himself", "hurt herself",
           "overdose on purpose"], urgent=True),
    _rule("domestic_violence", "domestic violence",
          "Domestic violence hotline — call, no address is shown",
          ["domestic_violence", "sexual_assault"],
          ["dv-fleeing-tonight", "dv-wont-go-to-shelter"],
          ["domestic violence", "dv", "abuser", "abusive husband",
           "abusive boyfriend", "abusive partner", "abusive wife",
           "husband hit", "boyfriend hit", "partner hit", "wife hit",
           "husband beat", "boyfriend beat", "fleeing abuse",
           "fled abuse", "beaten by", "unsafe at home",
           "not safe at home", "afraid to go home", "protective order",
           "restraining order", "stalking", "stalker", "abused", "hitting her",
           "hitting him", "hits her", "hits him"], urgent=True),
    _rule("sexual_assault", "sexual assault", "Sexual assault help",
          ["sexual_assault"], ["sexual-assault"],
          ["sexual assault", "sexually assaulted", "raped", "rape",
           "molested", "sexual abuse"], urgent=True),
    _rule("trafficking", "possible trafficking",
          "Human trafficking help",
          ["human_trafficking"], ["human-trafficking"],
          ["trafficking", "trafficked", "forced to work",
           "forced into", "pimp", "cannot leave", "cant leave",
           "can't leave", "controlled by"], urgent=True),
    _rule("overdose", "overdose", "After an overdose",
          ["detox", "addiction_treatment"], ["overdose-survivor"],
          ["overdose", "overdosed", "narcan", "naloxone", "od"],
          urgent=True),
    _rule("child_alone", "child left alone", "Child left alone",
          ["youth_services", "family_support_case_management"],
          ["child-left-at-scene"],
          ["child left", "kids left", "baby left", "child alone",
           "kids alone", "children alone", "left at the scene",
           "parent arrested", "mom arrested", "mother arrested",
           "dad arrested", "father arrested"], urgent=True),
    _rule("fire", "house fire", "After a fire",
          ["disaster_relief", "emergency_financial_help", "clothing"],
          ["house-fire"],
          ["house fire", "apartment fire", "home burned",
           "house burned", "burned down", "burnt down", "fire",
           "lost everything"], urgent=True),
    _rule("mental_health", "mental health crisis",
          "Mental health crisis help",
          ["crisis_suicide_help", "mental_health"],
          ["mental-health-crisis"],
          ["mental health crisis", "mental health", "psychosis",
           "psychotic", "hallucinating", "hearing voices", "manic",
           "breakdown", "panic attack", "schizophrenia", "bipolar",
           "depressed", "depression", "anxiety"], urgent=True),
    _rule("detox", "detox or treatment wanted",
          "Detox and treatment intake",
          ["detox", "addiction_treatment"], ["detox-wanted-now"],
          ["detox", "withdrawal", "withdrawing", "rehab",
           "drug treatment", "alcohol treatment",
           "wants treatment", "treatment program", "addicted", "addiction", "sober",
           "recovery", "alcoholic", "using drugs", "drug use",
           "meth", "fentanyl", "heroin", "crack", "cocaine"],
          urgent=True),
    _rule("medicine", "medicine needed", "Medicine and clinic help",
          ["pharmacy_prescription_help", "medical_care"],
          ["no-medicine"],
          ["insulin", "medicine", "medication", "meds",
           "prescription", "inhaler", "oxygen", "diabetic",
           "diabetes", "seizure", "blood pressure"], urgent=True),
    _rule("shelter", "nowhere to sleep", "Warm place / shelter tonight",
          ["winter_shelter", "warming_station", "emergency_shelter"],
          ["homeless-at-2am"],
          ["homeless", "nowhere to sleep", "no place to sleep",
           "nowhere to go", "no place to go", "on the street",
           "sleeping outside", "sleep outside", "tent", "shelter",
           "unhoused", "no home", "without a home", "cold outside",
           "freezing", "warming"]),
    _rule("evicted", "evicted", "Eviction and housing help",
          ["eviction_prevention", "rental_assistance", "legal_aid"],
          ["evicted-today"],
          ["evicted", "eviction", "locked out", "put out",
           "kicked out", "landlord changed the locks",
           "sheriff came", "set out"]),
    _rule("living_in_car", "living in a car", "Out of the car tonight",
          ["winter_shelter", "emergency_shelter",
           "hygiene_showers_laundry"], ["living-in-car"],
          ["in a car", "in her car", "in his car", "in their car",
           "in the car", "in my car", "in a van", "in a truck",
           "living in car", "sleeping in car", "car is home",
           "safe parking"]),
    _rule("kids", "kids", "For the kids and family",
          ["family_support_case_management", "childcare"],
          ["family-with-kids"],
          ["kids", "kid", "children", "child", "toddler", "son",
           "daughter", "single mom", "single mother", "single dad",
           "single father", "family", "grandkids", "grandchildren"]),
    _rule("baby", "baby", "Baby supplies",
          ["diapers_baby_supplies", "food_benefits"],
          ["baby-supplies"],
          ["baby", "infant", "newborn", "diapers", "diaper",
           "formula"]),
    _rule("pregnant", "pregnant", "Pregnancy help",
          ["pregnancy_maternal", "medical_care"], ["pregnant-nowhere"],
          ["pregnant", "pregnancy", "expecting a baby", "in labor",
           "prenatal"]),
    _rule("teen", "teen", "Youth help",
          ["youth_services"], ["teen-runaway"],
          ["teen", "teenager", "runaway", "ran away", "youth",
           "13 year old", "14 year old", "15 year old",
           "16 year old", "17 year old"]),
    _rule("lgbtq", "LGBTQ", "Safe youth and support help",
          ["youth_services", "support_groups"], ["lgbtq-youth"],
          ["lgbtq", "lgbt", "gay", "transgender", "trans youth",
           "trans teen", "queer", "lesbian", "bisexual"]),
    _rule("school", "school", "School help",
          ["holiday_school_supplies", "education_ged"],
          ["school-kid-homeless"],
          ["school", "mckinney", "student", "enrollment",
           "enroll", "school bus", "ged"]),
    _rule("senior", "older person", "Aging services",
          ["seniors_aging_services", "home_health"],
          ["senior-alone", "older-person-no-heat"],
          ["elderly", "senior", "older man", "older woman",
           "old man", "old woman", "grandmother", "grandfather",
           "grandma", "grandpa", "aging", "80 year old",
           "70 year old", "90 year old", "lives alone",
           "living alone", "alone at home"]),
    _rule("veteran", "veteran", "Veterans services",
          ["veterans_services"], ["veteran-homeless"],
          ["veteran", "veterans", "dd214", "dd 214", "military",
           "served in the army", "served in the navy",
           "served in the marines", "combat"]),
    _rule("disabled", "disability or wheelchair",
          "Disability services",
          ["disability_services", "home_health"],
          ["disabled-wheelchair"],
          ["wheelchair", "disabled", "disability", "walker",
           "blind", "deaf", "amputee", "mobility", "service animal",
           "accessible", "paralyzed", "autistic", "autism"]),
    _rule("dental", "dental pain", "Dental care",
          ["dental_care"], ["dental-pain"],
          ["tooth", "teeth", "dental", "dentist", "abscess",
           "toothache"]),
    _rule("hospital", "hospital discharge", "After the hospital",
          ["home_health", "medical_care", "pharmacy_prescription_help"],
          ["hospital-discharge-no-home"],
          ["discharged", "discharge", "leaving the hospital",
           "out of the hospital", "hospital", "er patient",
           "wounds", "surgery"]),
    _rule("intoxicated", "intoxicated", "A safe place while intoxicated",
          ["warming_station", "emergency_shelter"],
          ["intoxicated-tonight"],
          ["intoxicated", "drunk", "passed out", "drinking",
           "alcohol", "high right now"]),
    _rule("couple", "couple together", "Staying together",
          ["emergency_shelter", "family_support_case_management"],
          ["couple-together"],
          ["the couple", "couple together", "couple needs",
           "couple with", "married couple", "stay together",
           "husband and wife", "wife and husband", "married",
           "with her husband", "with his wife", "with their partner",
           "and her partner", "and his partner", "wont split",
           "won't split", "not split up"]),
    _rule("pet", "dog or pet", "Pet help",
          ["pet_help"], ["person-with-dog", "pet-in-crisis"],
          ["dog", "dogs", "cat", "cats", "pet", "pets", "puppy",
           "kitten", "vet bill", "veterinarian", "pet food",
           "dog food", "boarding"]),
    _rule("food", "food", "Hot meal or food",
          ["hot_meals", "food_pantry_groceries"], ["no-food-today"],
          ["hungry", "no food", "food", "groceries", "meal",
           "meals", "starving", "havent eaten", "haven't eaten",
           "not eaten", "empty kitchen", "pantry"]),
    _rule("utilities", "power, heat, or gas", "Power and heating help",
          ["power_bill_help", "gas_heating_cooling_help"],
          ["utility-cut-off", "older-person-no-heat"],
          ["power cut", "power off", "lights off", "no power",
           "no electricity", "electric bill", "power bill",
           "utility", "utilities", "disconnected", "cut off notice", "power cut off",
           "no heat", "heat is off", "furnace", "gas bill",
           "heating", "kerosene", "propane", "no ac",
           "air conditioning"]),
    _rule("water", "no water", "Water and sewer help",
          ["water_sewer_bill_help", "hygiene_showers_laundry"],
          ["no-water"],
          ["no water", "water cut", "water off", "water bill",
           "pipes", "sewer", "septic", "well stopped", "no shower",
           "shower", "laundry"]),
    _rule("record", "criminal record", "Record and second-chance help",
          ["reentry", "second_chance_housing", "expungement"],
          ["criminal-record"],
          ["felony", "felon", "criminal record", "record",
           "convicted", "probation", "parole", "sex offender",
           "background check", "expungement"]),
    _rule("jail", "jail or prison release", "Reentry help",
          ["reentry", "transitional_housing"],
          ["jail-release-nothing", "reentry-housing-denied"],
          ["jail", "prison", "released", "just got out", "reentry",
           "coming home", "release date", "incarcerated"]),
    _rule("no_id", "no ID or papers", "ID and documents",
          ["id_documents", "legal_aid"], ["no-id-documents"],
          ["no id", "lost id", "lost his id", "lost her id",
           "no identification", "no documents", "no papers",
           "birth certificate", "social security card",
           "drivers license", "driver license", "photo id",
           "needs id", "id help", "id card"]),
    _rule("immigrant", "immigrant, refugee, or language",
          "Immigrant and refugee services",
          ["immigrant_refugee_services", "legal_aid"],
          ["immigrant-refugee-family"],
          ["immigrant", "refugee", "asylum", "undocumented",
           "no english", "doesnt speak english",
           "doesn't speak english", "spanish speaking",
           "speaks spanish", "interpreter", "new to the country"]),
    _rule("ride", "no car or ride needed", "A ride",
          ["transportation"], ["no-ride"],
          ["no car", "no ride", "ride", "transportation",
           "bus ticket", "bus pass", "dialysis", "gas money",
           "no gas", "cant get there", "can't get there",
           "no way to get", "appointment across town"]),
    _rule("stranded", "stranded", "Stranded traveler help",
          ["emergency_financial_help", "car_repair"],
          ["stranded-traveler"],
          ["stranded", "broken down", "car broke", "missed the bus",
           "missed bus", "far from home", "traveling through",
           "motel", "car repair", "tire"]),
    _rule("money", "no income or benefits cut",
          "Benefits and emergency money",
          ["public_benefits", "emergency_financial_help"],
          ["benefits-cut-no-income"],
          ["no income", "benefits cut", "benefits stopped",
           "check stopped", "lost his job", "lost her job",
           "lost my job", "lost job", "unemployed", "no money",
           "snap cut", "ssi", "ssdi", "laid off", "denied benefits",
           "behind on rent", "rent is due", "cant pay rent",
           "can't pay rent"]),
    _rule("rent", "rent help", "Rental help",
          ["rental_assistance", "eviction_prevention"],
          ["evicted-today"],
          ["rent help", "rental assistance", "help with rent",
           "deposit", "first month", "affordable housing",
           "housing voucher", "section 8"]),
    _rule("job", "work needed", "Work and training",
          ["employment", "job_training", "fair_chance_employment"],
          ["benefits-cut-no-income"],
          ["needs a job", "need a job", "looking for work",
           "employment", "job training", "resume", "hiring"]),
    _rule("phone", "no phone", "Phone and internet help",
          ["phone_internet_help"], ["no-phone"],
          ["no phone", "phone stolen", "dead phone", "lost phone",
           "lost his phone", "lost her phone", "no internet",
           "cell phone", "needs a phone", "phone help"]),
    _rule("clothing", "clothes needed", "Clothing",
          ["clothing", "hygiene_showers_laundry"], ["homeless-at-2am"],
          ["no clothes", "clothes", "clothing", "shoes", "coat",
           "blanket", "hygiene", "clean clothes"]),
]

_NEGATIONS = {"no", "not", "never", "without", "dont", "doesnt",
              "didnt", "isnt", "arent", "wasnt", "none", "neither",
              "nor", "wont"}
_NEG_FILLERS = {"have", "has", "had", "got", "get", "any", "a", "an",
                "the", "longer", "really", "even", "with", "one",
                "single", "be", "is", "are"}


def _plain_words(text):
    text = (text or "").lower().replace("’", "'").replace("'", "")
    return _re.sub(r"[^a-z0-9]+", " ", text).strip()


def _negated(before):
    """True when no/not/without sits right before a word, allowing
    only filler between ("does not have kids", "without a dog") —
    so "no car, two kids" never turns the kids off."""
    tokens = before.split()
    skipped = 0
    for token in reversed(tokens):
        if token in _NEGATIONS:
            return True
        if token in _NEG_FILLERS and skipped < 3:
            skipped += 1
            continue
        return False
    return False


def match_situation_text(text):
    """Keyword-match plain typed words to needs and situations.

    Returns {"needs": [rule, ...], "chips": [label, ...],
    "slugs": [situation slug, ...]}. Fixed word list only; the
    text itself is never returned, stored, or logged by callers.
    """
    plain = _plain_words(text)
    needs = []
    if plain:
        for rule in KEYWORD_RULES:
            for word in rule["words"]:
                term = _plain_words(word)
                hit = False
                for found in _re.finditer(
                        r"(?<![a-z0-9])" + _re.escape(term)
                        + r"(?![a-z0-9])", plain):
                    first = term.split()[0]
                    if (first in _NEGATIONS
                            or not _negated(plain[:found.start()])):
                        hit = True
                        break
                if hit:
                    needs.append(rule)
                    break
    keys = {need["key"] for need in needs}
    slugs = []
    for need in needs:
        for slug in need["slugs"]:
            # A suicidal teen gets the teen plan, not the adult one.
            if slug == "suicidal-adult" and "teen" in keys:
                slug = "suicidal-teen"
            if slug in SITUATIONS and slug not in slugs:
                slugs.append(slug)
    return {"needs": needs,
            "chips": [need["chip"] for need in needs],
            "slugs": slugs}
