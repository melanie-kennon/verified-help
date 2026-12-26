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
        "backup_types": ["blankets_warm_gear", "street_outreach",
                         "crisis_suicide_help",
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
    "court-date-after-release": {
        "group": "Papers, records, and coming home",
        "title": "Court date coming up after release",
        "who": "Reentry workers, jail and court staff, case "
               "workers, clergy, family",
        "summary": "The person is out, but a court date is "
                   "hanging over them — the papers are lost, "
                   "there is no ride, and one missed date can "
                   "put them back inside.",
        "first_types": ["legal_aid", "transportation"],
        "backup_types": ["id_documents", "information_referral",
                         "mail_voicemail_help"],
        "tomorrow_types": ["reentry", "legal_aid",
                           "family_support_case_management"],
        "tonight": [
            "Find the real date first. It is on the release or "
            "bond papers. If those are gone, the clerk of "
            "court's office can confirm it, and both states "
            "post case information online — North Carolina's "
            "eCourts Portal and Virginia's court case "
            "information system. Never guess a date.",
            "Write the date, time, courthouse, and courtroom "
            "on paper the person keeps, and say plainly what "
            "a missed date usually means: a warrant and "
            "possibly a new charge. A kept date is how the "
            "case ends.",
            "Plan the ride now, not that morning. Use the "
            "ride listings under this guide, ask about "
            "reentry and court transport help, and set a "
            "leave time that survives a late bus.",
            "If the person has a lawyer or a public defender, "
            "that office needs to know the person is out and "
            "how to reach them. A mailing address or "
            "voicemail from the listings gives the court and "
            "the lawyer somewhere to send papers.",
        ],
        "tomorrow": [
            "Missed the date already? Call the clerk and "
            "legal aid the same day. Courts sometimes reset a "
            "date when a person comes forward fast; hiding "
            "makes it worse.",
            "Line up what the court may ask about next: ID, "
            "proof of address, treatment or class enrollment, "
            "community service. The reentry listings under "
            "this guide cover most of them.",
        ],
        "notes": "Court dates, rooms, and times change, "
                 "sometimes the day before. What a website or "
                 "a listing said last week is not proof — "
                 "confirm with the clerk close to the date. "
                 "Nothing here is legal advice; the legal aid "
                 "listings are the lawyers.",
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
        "backup_types": ["blankets_warm_gear", "street_outreach",
                         "hot_meals", "hygiene_showers_laundry",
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
    "after-a-death": {
        "group": "Home, money, and food",
        "title": "After a death — no idea what to do",
        "who": "Police, EMS, hospital and hospice staff, clergy, case workers",
        "summary": "Someone has died and the family does not know the first step, or has no money for burial.",
        "first_types": ["after_a_death", "burial_funeral_help"],
        "backup_types": ["support_groups", "hospice", "legal_aid", "public_benefits", "veterans_services", "information_referral"],
        "tomorrow_types": ["major_life_changes", "administrative_paperwork", "pet_help", "companionship", "mental_health"],
        "tonight": [
            "First 24 hours: unexpected or unattended death, call 911 and do not move or clean things up until responders say you can. If hospice was involved, call the hospice number the team gave you. A medical examiner in some deaths is routine, not an accusation.",
            "Call close family and ask one person to tell everyone else. Tonight: who has the children, dependent adults, pets, medicines and keys? Secure home and car if lawful; throw no papers away.",
            "No funeral package has to be bought today. FTC Funeral Rule: buy only what you want, get prices by phone, keep a written itemized General Price List, and get the total in writing before paying. No casket is required by law for cremation. consumer.ftc.gov/articles/ftc-funeral-rule",
            "No money: say so plainly and ask the lowest-cost lawful option, itemized, before signing. Check VA for a veteran, victim compensation after a violent crime, and call county DSS/locality about unclaimed or unable-to-pay rules - NC and VA laws are not a promise to pay a family funeral. Ask 211, hospice and hospital social workers what local help exists right now.",
            "Words to use: My person died. I do not know what to do. What is the first step, what do I bring, and what does it cost? Please put that in writing.",
        ],
        "tomorrow": [
            "First week: certified death certificates - NC Register of Deeds where the death took place is usually fastest; NC state search is $24 with one copy, $15 each extra from same search (vitalrecords.nc.gov). Virginia local health department; fees differ by page, call and confirm before going (vdh.virginia.gov). Bring photo ID.",
            "Social Security: report the death, ask survivor benefits and the $255 lump sum for an eligible spouse or child (apply within 2 years); do not spend the month-of-death payment without asking SSA. ssa.gov/personal-record/when-someone-dies",
            "Veteran: report to VA, ask survivor and burial allowance (amounts and deadlines change - read va.gov/burials-memorials/veterans-burial-allowance). Employer HR for final pay, insurance and pension; each insurer; bank and cards - ask what court papers are needed.",
            "Court: NC clerk of superior court for wills and estates; Virginia circuit court clerk where the person lived. Clerks explain procedure, not legal advice. Do not pay their debts from your money or sign estate papers you do not understand until you talk to the clerk or an attorney.",
            "First month: mail needs proof you are executor/administrator, not only a death certificate. Notify credit bureaus, cancel subscriptions one at a time, keep certificates and Social Security number private, watch obituary scams. Nothing must be emptied this week unless a lease or court says so in writing. Pets, school counselor, grief and kids grief - hospice bereavement is often open even if hospice was never used. Suicide loss: ask listings and call or text 988 in crisis.",
        ],
        "notes": "Official information only, not legal advice. Costs, deadlines and local burial help change; call the listing. No funeral home is recommended or paid to be here. Print this handout for the family.",
    },
    "no-insurance": {
        "group": "Health and crisis",
        "title": "No insurance, no idea where to start",
        "who": "Clinic, hospital, school, library, shelter and county staff, clergy",
        "summary": "Sick, in pain, out of medicine, or needing care with no insurance and no idea where to go.",
        "first_types": ["no_insurance_help", "medical_care"],
        "backup_types": ["public_benefits", "dental_care", "vision_care", "pharmacy_prescription_help", "mental_health", "addiction_treatment", "information_referral"],
        "tomorrow_types": ["health_advocacy", "administrative_paperwork", "transportation", "budgeting_bills", "pregnancy_maternal", "disability_services"],
        "tonight": [
            "Emergency: 911. Mental health crisis: call or text 988. Emergency departments must screen and stabilize emergencies; that is not free ongoing care, so ask financial counseling too.",
            "Apply for Medicaid even if you think you make too much - NC ePASS.nc.gov, Virginia commonhelp.virginia.gov. Kids and pregnant people often qualify at higher income; ask about presumptive eligibility. Free navigators in the listings help with Medicaid and Marketplace.",
            "At the same time call a community health center (FQHC) or free clinic. Ask: uninsured sliding fee, proof of income or no income, dental, eyes, medicines, and how soon. County health department for vaccines, testing, pregnancy, child health and cancer screening.",
            "Medicines: ask the clinic about in-house or 340B pricing, MedAssist, discount generics and drug-company help. Mental health or addiction: NC LME-MCO or Virginia Community Services Board, ask uninsured intake.",
            "Bring ID, address and income proof, medicine list and bills if you have them; if not, ask what they accept instead. Do not wait for an insurance card if care is needed now.",
        ],
        "tomorrow": [
            "Hospital bill: call financial counseling right away - Medicaid screening, charity care, itemized bill, and a collections pause while applying. Keep every letter and name.",
            "Cancer screening and navigation, equipment reuse, rides (Medicaid transport is different from uninsured rides), dental and glasses in the listings. Dialysis without insurance is hard and no center is promised here; hospital social worker and ESRD Medicare questions first.",
            "Call 211 for rides, equipment, food and local help. Script: I have no insurance and no idea where to start. What will this cost me, what do I bring, and who helps me apply?",
        ],
        "notes": "Sliding fees and eligibility change and are only printed where published; call to ask. Official information only, not medical or legal advice. Print this handout.",
    },
    "everyday-help": {
        "group": "Rides, pets, and everyday needs",
        "title": "Everyday help at home — chores, errands, paperwork, company",
        "who": "Aging, library, clergy, clinic, school and case workers",
        "summary": "The small thing is the whole problem: a faucet, a form, a resume, a ride, a lonely week.",
        "first_types": ["household_maintenance_chores", "errands_logistics", "administrative_paperwork", "companionship"],
        "backup_types": ["transportation", "moving_heavy_lifting", "caregiving_support", "device_troubleshooting", "online_navigation_scams", "job_career_prep", "information_referral"],
        "tomorrow_types": ["budgeting_bills", "meal_prep_nutrition", "health_advocacy", "accountability_motivation", "decision_making_support", "major_life_changes"],
        "tonight": ["Name the exact task and deadline, then call the listing and ask who qualifies, cost, and wait. Many chore and errand programs are age, disability or income based.", "Honest gap: nobody verified here waits for a repair tech, does returns, or offers general free movers, mowing, deep cleaning, malware removal or password recovery. Do not promise it; call 211 and churches."],
        "tomorrow": ["Library tech help, taxes and insurance counseling, resume and interview practice, budgeting, cooking, friendly calls and mediation are in the categories."],
        "notes": "Free or low-cost nonprofit, government, library, church and volunteer help only. No commercial handyman, mover or cleaner is paid to be here.",
    },
    "lift-assist": {
        "group": "Rides, pets, and everyday needs",
        "title": "Lift assist — person down at home, not hurt",
        "who": "EMS, fire, dispatch, aging and home-health "
               "workers",
        "summary": "The person fell or slid to the floor and "
                   "cannot get up, but says they are not hurt. "
                   "The lift is the easy part; the reason they "
                   "fell is the real call.",
        "first_types": ["home_health", "caregiving_support",
                        "seniors_aging_services"],
        "backup_types": ["medical_care", "disability_services",
                         "transportation"],
        "tomorrow_types": ["seniors_aging_services",
                           "household_maintenance_chores",
                           "companionship"],
        "tonight": [
            "Check for hurt before anyone lifts: pain, a bump "
            "on the head, blood thinners, dizziness, or a "
            "long time on the floor all change the call. When "
            "in doubt, treat it as a medical call and follow "
            "your protocol. This page is not medical advice.",
            "Ask how long they were down, and whether they "
            "have eaten, had anything to drink, or taken "
            "their medicine. A long time on the floor can "
            "hurt a person even when the fall did not.",
            "Lift the way your agency trains and staffs it. "
            "If the person cannot bear weight, or cannot stay "
            "up once lifted, that is a transport "
            "conversation, not a second lift.",
            "Before you clear, set the room back up: walker "
            "or cane in reach, a clear path to the bathroom, "
            "phone charged and close by, and who to call next "
            "time, written down where the person can see it.",
        ],
        "tomorrow": [
            "Repeat lift assists are a warning sign, not a "
            "routine. With the person's okay, connect them to "
            "aging services, home health, or a fall check "
            "through the listings — rails, rugs, lighting, "
            "and medicine side effects are the usual fixes.",
            "A personal alert button or a daily check-in call "
            "fits some people. The companionship and aging "
            "listings are where those live.",
        ],
        "notes": "Whether a lift assist is free, billed, or "
                 "limited is set by each local agency and is "
                 "not published here — do not promise either "
                 "way. If the person refuses help and seems "
                 "unsafe alone, follow your agency's policy and "
                 "your mandated reporting duty.",
    },
    "sensory-accessibility": {
        "group": "Rides, pets, and everyday needs",
        "title": "Sensory and accessibility needs — crowds, hearing, vision, balance",
        "who": "Disability, aging, library, clinic, transit and case workers",
        "summary": "Loud stores, stairs, not hearing the cashier, or not seeing colors and labels.",
        "first_types": ["noise_crowd_buffers", "physical_stability_escort", "audio_translation_hearing", "color_visual_checks"],
        "backup_types": ["disability_services", "vision_care", "transportation", "companionship", "information_referral"],
        "tomorrow_types": ["seniors_aging_services", "device_troubleshooting", "health_advocacy"],
        "tonight": ["Ask what the person actually needs: quiet hours, a wheelchair or escort at an airport, relay or interpreter, or a visual check app. Centers for independent living are the first local call.", "Safety: a thermometer, not an app, says meat is cooked; a worrying bruise needs a clinician. Interpreters are usually arranged by the venue or agency, not free store help."],
        "tomorrow": ["Deaf and blind services, talking books, assistive tech loans, captioned phones and autism resources in the listings."],
        "notes": "Honest gap: no verified local program publishes a crowd-buffer person, grocery arm, cashier repeater or sock checks as a named service. Closest real answers are labeled with their limits.",
    },
    "flood-storm-disaster": {
        "group": "Tonight and safety",
        "title": "Flood, tornado, or storm — home is unlivable",
        "who": "Fire, police, EMS, dispatch, county and school "
               "staff, clergy, outreach",
        "summary": "Water, wind, or a fallen tree made the home "
                   "unsafe, and the family may have left with "
                   "almost nothing.",
        "first_types": ["disaster_relief", "emergency_shelter"],
        "backup_types": ["emergency_financial_help", "hot_meals",
                         "clothing", "information_referral",
                         "pet_help"],
        "tomorrow_types": ["id_documents", "legal_aid",
                           "rental_assistance",
                           "home_repair_weatherization",
                           "furniture_household_goods",
                           "family_support_case_management"],
        "tonight": [
            "Danger right now means 911. Follow evacuation orders "
            "from local officials, and never walk or drive through "
            "flood water or around a barricade — water hides washed "
            "out roads, debris, and live wires.",
            "Nobody goes back until local officials say the area is "
            "safe. A road reopening is not proof a home is safe: "
            "gas smell, standing water, downed lines, or a shifted "
            "roof or wall means stay out and ask officials. Never "
            "run a generator or grill indoors or in a garage.",
            "Check medicine, glasses, baby supplies, medical "
            "equipment and its power, and pets. Call disaster relief "
            "and shelter listings, then 211, and ask which shelter "
            "is really open for this storm, not just listed.",
            "Papers if you have them: photo ID, proof of the address "
            "such as a lease or utility bill, insurance papers, and "
            "benefit or medicine cards. No papers is common after a "
            "storm — ask what else each place accepts.",
            "Warn about scams plainly: real federal disaster help "
            "does not charge a fee to apply or inspect, and nobody "
            "can promise a grant for cash up front. Ask any worker "
            "for official photo ID before giving personal details.",
        ],
        "tomorrow": [
            "Report the damage the way local officials ask, tell an "
            "insurer or landlord soon if there is one, and ask "
            "whether state or federal disaster help has been opened "
            "for this county and this storm. Photograph damage and "
            "keep receipts only when officials say it is safe.",
            "ID and documents, legal aid for landlord, insurance, or "
            "contractor questions, then rental, repair, and "
            "furniture help. Get repair work and price in writing; "
            "do not pay for a whole job in advance.",
        ],
        "notes": "Honest gaps: disaster help depends on the storm, "
                 "the county, and whether aid is declared at all, and "
                 "it does not replace insurance or cover every loss. "
                 "Listed places may be flooded, without power, or "
                 "closed themselves, and an everyday shelter is not "
                 "always the shelter opened for this event. Call 211 "
                 "and follow local officials over any listing.",
    },
    "extreme-heat-cold": {
        "group": "Tonight and safety",
        "title": "Dangerous heat or freezing cold, inside or out",
        "who": "Police, EMS, fire, dispatch, outreach, clergy, "
               "aging and shelter staff",
        "summary": "A heat wave or a freezing night, and the person "
                   "is outside or in a home that is not a safe "
                   "temperature.",
        "first_types": ["warming_station", "emergency_shelter",
                        "street_outreach"],
        "backup_types": ["winter_shelter", "blankets_warm_gear",
                         "gas_heating_cooling_help", "power_bill_help",
                         "wifi_computers_charging", "medical_care"],
        "tomorrow_types": ["home_repair_weatherization",
                           "seniors_aging_services",
                           "family_support_case_management",
                           "hot_meals", "transportation"],
        "tonight": [
            "Check the person, not just the weather. Confusion, "
            "slurred speech, fainting, seizures, very hot skin, "
            "shivering that stops, or numb white skin can mean "
            "medical danger — call 911 and follow your protocol. "
            "This page is not medical advice.",
            "Get the person to a safer temperature first. Call "
            "warming, shelter, and outreach listings and ask the "
            "real question for today: open now, heated or cooled, "
            "last intake, ride, pets, wheelchair access, and "
            "whether a person can just sit inside.",
            "At home, check power, oxygen and medical equipment, "
            "babies, older people, medicine that must stay cold, "
            "and water. Never a grill, oven, or generator for heat "
            "indoors. If the home cannot be made safe, move the "
            "person and call 211.",
            "Papers if you have them: photo ID, a utility bill or "
            "cut-off notice, proof of address, and benefit or "
            "medicine cards. A person outside with no papers still "
            "needs the call made.",
            "If the person will not come in, leave what your policy "
            "allows — water, blankets and warm gear, dry socks, a "
            "meal, and a printed handout — and ask outreach to "
            "check again. Dry clothes matter in the cold.",
        ],
        "tomorrow": [
            "Heating and cooling help, weatherization, and a bill "
            "plan before the next extreme day, not during it.",
            "Aging or case management contact, meals, and a ride "
            "plan for someone who was alone in an unsafe home.",
        ],
        "notes": "Honest gaps: warming stations open on season and "
                 "temperature rules, and a winter warming listing is "
                 "not proof of a summer cooling place. A daytime "
                 "computer or charging place may be cool and open, or "
                 "may not — call and ask. Never promise a bed, a "
                 "ride, or that a place is open tonight.",
    },
    "condemned-home": {
        "group": "Home, money, and food",
        "title": "Home condemned or unlivable, or locked out by a "
                 "landlord",
        "who": "Police, fire, inspectors, court and county staff, "
               "clergy, case workers",
        "summary": "An inspector posted the home unsafe, the roof or "
                   "sewage failed, or the landlord changed the locks "
                   "without a court eviction the person knows of.",
        "first_types": ["emergency_shelter", "legal_aid"],
        "backup_types": ["emergency_financial_help",
                         "rental_assistance", "hot_meals",
                         "information_referral"],
        "tomorrow_types": ["legal_aid", "second_chance_housing",
                           "home_repair_weatherization",
                           "id_documents",
                           "furniture_household_goods",
                           "family_support_case_management"],
        "tonight": [
            "Work out which one this is, because the plan differs: "
            "a government condemnation or unsafe-home notice, a "
            "court eviction, or a landlord lockout, utility cut, or "
            "removed door. Read the posted notice and photograph it "
            "if it is safe.",
            "Do not send anyone into a condemned or unsafe home, "
            "and do not force a lock or start a fight at the door. "
            "Danger, a child or pet trapped inside, or medical "
            "danger means 911.",
            "A bed first. Call shelters with the real picture: kids, "
            "pets, ID, medicine and papers left inside, and how long "
            "the home may be closed. Call 211 if shelters are full.",
            "Call legal aid as early as it opens, and sooner if a "
            "listing publishes urgent intake. Ask about getting "
            "back in lawfully, belongings and medicine, rent and "
            "deposit, repairs, and any short deadline. Do not give "
            "legal advice yourself.",
            "Papers if you have them: the posted notice or court "
            "papers, lease, rent receipts, utility bills, photos of "
            "the condition, and messages with the landlord. Keep "
            "copies somewhere the landlord cannot reach.",
        ],
        "tomorrow": [
            "Legal aid first, then the inspector or county office "
            "that posted the home: who ordered it, what must be "
            "fixed, and how belongings are retrieved lawfully.",
            "Rental and second-chance housing, ID, furniture, and "
            "one case manager if the home is not coming back soon.",
        ],
        "notes": "Honest gaps: this is not the evicted-today page "
                 "and not legal advice. Whether a lockout was lawful, "
                 "who pays for a motel, and what rent or deposit is "
                 "owed depend on the state, the lease, and the facts "
                 "— a lawyer decides, not this page. Relocation money "
                 "may not exist in the county at all.",
    },
    "car-towed-impounded": {
        "group": "Rides, pets, and everyday needs",
        "title": "Car towed or impounded — home, medicine, or job "
                 "in it",
        "who": "Police, dispatch, outreach, clergy, case workers, "
               "shelter staff",
        "summary": "The car is gone, and with it may be the bed, "
                   "medicine, papers, child seats, tools, or the "
                   "only way to work.",
        "first_types": ["emergency_shelter",
                        "emergency_financial_help", "transportation"],
        "backup_types": ["legal_aid", "pharmacy_prescription_help",
                         "hot_meals", "information_referral"],
        "tomorrow_types": ["legal_aid", "car_repair", "id_documents",
                           "family_support_case_management",
                           "employment"],
        "tonight": [
            "Find out who has the car and why before anyone pays: "
            "police tow, parking lot tow, court or ticket hold, or a "
            "lender taking it back are different problems with "
            "different rules. If it may be stolen, or a child or pet "
            "is inside, call 911.",
            "Ask the lot or agency, in plain words: total to get it "
            "out today, what the daily storage charge is, what ID "
            "and ownership proof they accept, hours, and whether "
            "medicine, papers, or a child seat can be retrieved "
            "without paying the whole bill. Get names and answers "
            "in writing where you can.",
            "Sleep, medicine, and food cannot wait for the car. Call "
            "shelters and prescription help tonight, and call 211 if "
            "the first listings do not answer.",
            "Papers if you have them: photo ID or license, title or "
            "registration, insurance card, loan or court papers, and "
            "the tow notice. Photograph the car and the lot paperwork "
            "when it is seen.",
            "Do not break into a lot, drive a car out without "
            "release, or hand cash to someone who only promises to "
            "get it back. Ask legal aid before signing the car away.",
        ],
        "tomorrow": [
            "Legal aid on fees, holds, tickets, a lender, or a tow "
            "that looks wrong — early, because storage charges and "
            "sale deadlines can run while a person waits.",
            "A ride plan for work, school, and appointments, ID "
            "help, and car repair only once the car is really back.",
        ],
        "notes": "Honest gaps: emergency funds may not pay tow, "
                 "storage, ticket, or loan bills at all, and no listing "
                 "here can order a lot to release a car. Fees and "
                 "rules differ by lot, town, and reason for the tow. "
                 "Never promise the car back or a fee waived.",
    },
    "lost-job-no-money": {
        "group": "Home, money, and food",
        "title": "Job lost today and no money at all",
        "who": "Case workers, clergy, county and school staff, "
               "librarians, outreach",
        "summary": "Fired, laid off, or hours cut to nothing today, "
                   "with rent, food, and bills already due.",
        "first_types": ["food_pantry_groceries", "hot_meals",
                        "public_benefits"],
        "backup_types": ["emergency_financial_help",
                         "wifi_computers_charging", "power_bill_help",
                         "information_referral"],
        "tomorrow_types": ["employment", "job_training",
                           "rental_assistance", "legal_aid",
                           "food_benefits",
                           "family_support_case_management"],
        "tonight": [
            "Food today first, then the bills with a date on them: "
            "rent, cut-off notice, car, medicine. Call food and "
            "emergency funds listings and call 211; ask what is open "
            "today, not only what exists.",
            "Help the person start the state unemployment claim as "
            "soon as possible, in the state where the work was done. "
            "Waiting can cost weeks, and the claim usually needs "
            "weekly follow-up after it is filed. A computer and "
            "charging listing can be the office for this.",
            "Ask the employer, in writing where possible, about the "
            "last paycheck, unused leave, separation papers, and "
            "when health coverage ends. Keep every letter; do not "
            "sign away a claim in a hurry without legal aid.",
            "Papers if you have them: photo ID, recent pay stubs or "
            "tax wage forms, employer name and address, work dates, "
            "separation letter, lease, and utility bills. Missing "
            "papers should not stop the first call or claim.",
            "Call the landlord and utility before a deadline passes "
            "and ask what payment plan or hold they really offer. "
            "Write down who said what. A promise on the phone is not "
            "a plan in writing.",
        ],
        "tomorrow": [
            "Benefits and food benefits, rental and power bill help, "
            "and legal aid if pay is withheld or the firing looks "
            "unlawful.",
            "Employment and job training with a real next step: a "
            "booked appointment, a working phone and email, and a "
            "ride plan.",
        ],
        "notes": "Honest gaps: unemployment is not same-day money, "
                 "not everyone qualifies, and why the job ended, past "
                 "wages, and being able and available for work all "
                 "matter. This page does not decide eligibility or "
                 "give legal advice. Emergency funds run out; call "
                 "before promising rent or a bill is covered.",
    },
    "stranded-no-phone-id": {
        "group": "Tonight and safety",
        "title": "Stranded in town with no phone, no ID, and no "
                 "money",
        "who": "Police, dispatch, clergy, librarians, outreach, "
               "station and motel staff",
        "summary": "Everything at once: no phone to call with, no "
                   "ID to show, no money, and maybe nobody who knows "
                   "where the person is.",
        "first_types": ["emergency_shelter", "winter_shelter",
                        "warming_station"],
        "backup_types": ["street_outreach", "hot_meals",
                         "wifi_computers_charging",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["id_documents", "phone_internet_help",
                           "transportation",
                           "family_support_case_management",
                           "public_benefits", "clothing"],
        "tonight": [
            "Safety first: medical danger, a child alone, or someone "
            "being followed or controlled means 911. Ask privately "
            "whether the person is fleeing someone before calling "
            "family or handing over paper.",
            "Make the calls with the person, not for a phone they do "
            "not have. Say the whole picture out loud on every call: "
            "no ID, no money, no phone, kids or pets, medicine, "
            "wheelchair, and last intake. Do not send them to a door "
            "that will turn them away.",
            "If shelters say no, work down outreach, meals, and "
            "emergency funds, then call 211 together and ask what "
            "takes a person with no ID tonight.",
            "Papers if you have them: anything at all with a name on "
            "it — benefit or medicine card, court or hospital paper, "
            "old mail, a photo of an ID. No papers is the starting "
            "point here, not a reason to stop.",
            "Print the handout with addresses, hours, and the order "
            "to try them, and check the person can read it and get "
            "there. A charged phone later does not help tonight.",
        ],
        "tomorrow": [
            "ID and documents in the right order, a phone or a "
            "reliable message number, and a mailing address the "
            "person can really use — most other help needs one of "
            "these.",
            "A ride home or to family if that is safe and wanted, "
            "case management if it is not, plus food, clothes, and "
            "benefits.",
        ],
        "notes": "Honest gaps: some shelters, motels, and voucher "
                 "programs may require ID, and replacement ID has "
                 "its own proof and waiting rules and may cost money. 'Call to ask' on an "
                 "ID field means call. No domestic violence address "
                 "is ever shown here, including print.",
    },
    "scam-account-emptied": {
        "group": "Papers, records, and coming home",
        "title": "Scam or identity theft — account or benefits "
                 "emptied",
        "who": "Police, case workers, clergy, aging services, "
               "librarians, county staff",
        "summary": "A scam call, a stolen card, or copied card "
                   "details took the rent, the paycheck, or the "
                   "month's food benefits.",
        "first_types": ["food_pantry_groceries", "hot_meals",
                        "legal_aid"],
        "backup_types": ["emergency_financial_help", "public_benefits",
                         "wifi_computers_charging",
                         "information_referral"],
        "tomorrow_types": ["legal_aid", "id_documents",
                           "rental_assistance", "power_bill_help",
                           "family_support_case_management",
                           "seniors_aging_services"],
        "tonight": [
            "Stop the loss first. End contact with the scammer, then "
            "call the bank, card company, or benefit office using a "
            "number from the card, a statement, or an official site "
            "— never a number in the scam message. Ask them to freeze "
            "or close what was hit and open a fraud claim.",
            "Change passwords and card PINs from a safe device, "
            "starting with email and banking. Do not use a device or "
            "link the scammer touched until it is checked.",
            "Food and medicine today cannot wait for a fraud claim. "
            "Call food listings and 211, and tell the landlord and "
            "utility early if rent or a bill will miss.",
            "Papers if you have them: statements showing the charges, "
            "benefit letters, the scam texts or emails, and photo ID. "
            "Save screenshots and write down dates, amounts, and who "
            "was called. Do not delete the evidence out of shame.",
            "Say plainly that scams are built to fool careful people. "
            "Nobody real needs gift cards, wire money, or a fee to get "
            "stolen money back — a second caller offering recovery "
            "may be the same scam.",
        ],
        "tomorrow": [
            "A federal identity theft report and recovery plan if "
            "personal details were used, a free credit freeze or "
            "fraud alert, and a police report where your policy or a "
            "creditor needs one. Legal aid can sort the letters.",
            "Benefit office follow-up in writing, replacement card "
            "and new PIN, ID help, and rental or power bill help "
            "while claims are decided.",
        ],
        "notes": "Honest gaps: recovery is not guaranteed for stolen "
                 "cash, gift cards, or wired money, bank and benefit "
                 "repayment "
                 "rules differ and change, and replaced benefits are "
                 "never guaranteed. This page is not legal or financial "
                 "advice. Never promise money back or a claim approved.",
    },
    "disaster-with-pets": {
        "group": "Rides, pets, and everyday needs",
        "title": "Evacuating a disaster with pets",
        "who": "Fire, police, EMS, dispatch, animal and county "
               "staff, clergy, outreach",
        "summary": "The family must leave now and will not, or "
                   "cannot, leave the dog, cat, or other animals "
                   "behind.",
        "first_types": ["disaster_relief", "pet_help",
                        "emergency_shelter"],
        "backup_types": ["emergency_financial_help", "transportation",
                         "hot_meals", "information_referral"],
        "tomorrow_types": ["pet_help", "rental_assistance",
                           "id_documents",
                           "family_support_case_management",
                           "legal_aid"],
        "tonight": [
            "People and animals leave together when officials say "
            "evacuate, if it can be done safely. Danger right now "
            "means 911. Nobody goes back into flood water, fire, or "
            "an unsafe home for an animal — tell responders exactly "
            "where the animal is instead.",
            "Call before traveling and ask the pet rule out loud: "
            "animals with the family, animals housed nearby, service "
            "animals only, or no animals. Say the kind, size, and "
            "number of animals, and ask about crates, leashes, and "
            "shot records. Then call 211 if the first places say no.",
            "A service animal is not a pet. Say so on the call, and "
            "do not make the person prove a disability to get out of "
            "danger.",
            "Papers if you have them: photo ID, shot or vet records, "
            "a photo of the person with each animal, and medicine "
            "lists for people and pets. Collars, leashes, carriers, "
            "food, and water matter more than perfect papers.",
            "If no shelter takes the animals, work the backups in "
            "order: family or friends out of the area, pet help "
            "listings, emergency funds for a motel that really "
            "accepts pets, and a ride that fits the crates. Never "
            "leave an animal in a hot or flooding car.",
        ],
        "tomorrow": [
            "Pet food, vet care, and a safe place that lasts past "
            "the first night, with the animal's whereabouts written "
            "down if the family was split up.",
            "Rental help that accepts the animals, ID and documents, "
            "and legal aid if a landlord or insurer is the barrier.",
        ],
        "notes": "Honest gaps: many public shelters take only "
                 "service animals, pet space in a disaster may fill fast, "
                 "and large, farm, or unusual animals may have no "
                 "listed place in the county at all. A pet-friendly "
                 "listing from an ordinary week is not proof for this "
                 "storm. Never promise the family and pets stay "
                 "together.",
    },
    "child-removed-cps": {
        "group": "Children, family, and older people",
        "title": "Parent whose child was just removed",
        "who": "Social workers, police, clergy, school and court staff",
        "summary": "The child is gone, papers may be in the "
                   "parent's hand, and nobody has explained the "
                   "next step in plain words.",
        "first_types": ["legal_aid",
                        "family_support_case_management"],
        "backup_types": ["crisis_suicide_help", "mental_health",
                         "information_referral"],
        "tomorrow_types": ["legal_aid", "public_benefits",
                           "addiction_treatment", "mental_health",
                           "transportation", "id_documents"],
        "tonight": [
            "Slow it down and get the exact facts: which county, "
            "which court, the case or petition number if there is "
            "one, the worker's name, and the date, time, and place "
            "of the first hearing. That hearing can come within "
            "days, so do not let the parent guess at it.",
            "Tell the parent to ask the court right away about a "
            "lawyer, including a court-appointed lawyer if they "
            "cannot pay. Legal aid listings below are a second "
            "call, not a replacement for the lawyer in the case.",
            "Ask the worker, in writing where possible, how visits "
            "or calls with the child work, what the child needs "
            "tonight, and which relatives or trusted adults can be "
            "looked at for kinship care. Placement belongs to "
            "child protective services and the court, not to this "
            "page or to you.",
            "Do not promise the child is coming home, and do not "
            "give legal advice yourself. A lawyer can explain "
            "papers the parent does not understand before they "
            "agree to anything.",
            "Check the parent, too: a mental health crisis means "
            "988, and danger right now means 911. Your mandated "
            "reporting duty and agency policy still apply.",
            "Papers if you have them: every paper handed over at "
            "removal, photo ID, the child's birth certificate, "
            "medicine and school information, names and phone "
            "numbers for relatives, and proof of housing or income. "
            "Missing papers are a job for tomorrow, not a reason "
            "to miss court.",
        ],
        "tomorrow": [
            "A lawyer the parent has really spoken to, a ride to "
            "court, and the hearing date written on paper.",
            "Whatever the case plan is likely to ask about — "
            "treatment, counseling, housing, benefits, ID — "
            "started, not just listed, with proof of each step kept.",
        ],
        "notes": "Honest gaps: deadlines, visit rules, and lawyer "
                 "rules differ by state and by case, and a removal "
                 "at night can leave a parent with almost no "
                 "information until offices open. The court papers "
                 "and the parent's own lawyer are the real source. "
                 "This page is not legal advice.",
    },
    "safe-haven-newborn": {
        "group": "Children, family, and older people",
        "title": "Parent surrendering a newborn — Safe Haven",
        "who": "EMS, fire, police, hospital and health department "
               "staff, social services workers",
        "summary": "A parent in crisis has a newborn they cannot "
                   "keep. The law gives them a safe, legal way to "
                   "hand the baby to the right person — and you "
                   "may be that person.",
        "first_types": ["pregnancy_maternal", "medical_care",
                        "crisis_suicide_help"],
        "backup_types": ["family_support_case_management",
                         "information_referral"],
        "tomorrow_types": ["mental_health", "pregnancy_maternal",
                           "family_support_case_management"],
        "tonight": [
            "Check the baby and the parent first. A parent who "
            "just gave birth may need medical care too. Danger or "
            "a medical problem means 911 and your normal "
            "protocol.",
            "Stay calm and do not judge. Thank the parent for "
            "coming somewhere safe. Do not try to talk them out "
            "of it, and do not promise what happens later in "
            "court.",
            "Know your state's law before you need it. North "
            "Carolina: a parent may surrender a baby 7 days old "
            "or younger, unharmed, to a health care provider at "
            "a hospital, a health department, or a nonprofit "
            "community health center, to a first responder (law "
            "enforcement, a certified EMS worker, or a "
            "firefighter), or to a social services worker at "
            "the county social services office. Virginia: a "
            "parent may surrender a baby 30 days old or "
            "younger, unharmed, to staff at a hospital with "
            "24-hour emergency services or at a staffed EMS "
            "agency, fire station, or rescue squad, or use a "
            "newborn safety device at one of those places.",
            "Take the baby — that is the job. In North Carolina "
            "the people named in the law take the baby into "
            "temporary custody without a court order, and the "
            "county social services office is notified right "
            "away. In Virginia the law protects the parent from "
            "prosecution when the surrender is done the way the "
            "law says.",
            "You may ask — never demand — the baby's birth date "
            "and any medical history that would help care for "
            "the baby, and offer the parent the written "
            "information about their rights. The parent may "
            "stay anonymous and may leave.",
        ],
        "tomorrow": [
            "Social services takes it from there: medical care "
            "and a safe placement for the baby, and the court "
            "process the law sets out. Your part is a clean "
            "handoff and honest notes.",
            "Offer the parent help for themselves, too — "
            "medical care after birth, crisis help at 988, and "
            "a person to talk to. A surrender is usually only "
            "part of the crisis.",
        ],
        "notes": "Every state has a safe haven law, but the age "
                 "limit and who may take the baby are different "
                 "in each state — 7 days in North Carolina, 30 "
                 "days in Virginia. Outside those two states, "
                 "check your own state's law; the National Safe "
                 "Haven Alliance keeps state-by-state information "
                 "and runs a safe haven hotline that answers day "
                 "and night. The law's protection covers a "
                 "surrender done the way the law says; a baby who "
                 "has been harmed is outside it, and leaving a "
                 "baby anywhere else can be a crime. Follow your "
                 "agency's policy and your mandated reporting "
                 "duty. Nothing here is legal advice.",
    },
    "dementia-wandering": {
        "group": "Children, family, and older people",
        "title": "Person with dementia missing, wandering, or "
                 "found confused",
        "who": "Police, dispatch, EMS, aging services, clergy, "
               "caregivers' callers",
        "summary": "Someone who cannot find their way home is out "
                   "there, or has just been found and cannot say "
                   "who they are.",
        "first_types": ["seniors_aging_services", "medical_care"],
        "backup_types": ["home_health", "caregiver_respite",
                         "information_referral"],
        "tomorrow_types": ["seniors_aging_services", "home_health",
                           "caregiver_respite", "public_benefits",
                           "legal_aid", "support_groups"],
        "tonight": [
            "Missing means call 911 now, not after a family search "
            "fails. Law enforcement decides whether a state "
            "missing-person alert fits, and that decision needs a "
            "report first.",
            "Give dispatch the real picture: last place and time "
            "seen, clothes, a recent photo, car and tag if they "
            "may be driving, medicine they cannot miss, and places "
            "from their past they may head for.",
            "Found and confused is a medical question first. Cold, "
            "heat, a fall, infection, or missed medicine can sit "
            "on top of dementia. Call 911 for medical danger and "
            "follow protocol; this page is not medical advice.",
            "Keep it calm and simple: one person talking, plain "
            "words, no arguing about what year it is. Check "
            "pockets, a wallet, jewelry, or a phone for a name or "
            "a caregiver, as policy allows.",
            "If home may not be safe, or nobody is really caring "
            "for this person, adult protective concerns follow "
            "your mandated reporting duty and agency policy.",
            "Papers if you have them: a recent photo, ID, a "
            "medicine list, the caregiver's phone number, and any "
            "guardianship or power-of-attorney papers. A family "
            "with none of these still calls 911 first.",
        ],
        "tomorrow": [
            "A medical check, aging services, and home help so "
            "the next walk out the door is caught early.",
            "Caregiver respite and support. Wandering often means "
            "the caregiver is past what one person can carry.",
        ],
        "notes": "Honest gaps: alert rules have age and diagnosis "
                 "tests and differ by state, so never promise an "
                 "alert will go out. Night, weather, water, and "
                 "roads make minutes matter more than paperwork.",
    },
    "elder-abuse-neglect": {
        "group": "Children, family, and older people",
        "title": "Elder abuse, neglect, or money being taken",
        "who": "EMS, fire, police, aging and home-health staff, "
               "clergy, bank and clinic staff",
        "summary": "Bruises, no food or medicine, a house that is "
                   "not safe, or someone taking an older person's "
                   "money.",
        "first_types": ["seniors_aging_services", "medical_care"],
        "backup_types": ["domestic_violence", "legal_aid",
                         "emergency_shelter",
                         "emergency_financial_help"],
        "tomorrow_types": ["legal_aid", "home_health",
                           "food_pantry_groceries", "public_benefits",
                           "caregiver_respite", "transportation"],
        "tonight": [
            "Danger or medical harm right now means 911. Then "
            "report to adult protective services in the county or "
            "city where the adult lives, as your mandated "
            "reporting duty and agency policy require. This page "
            "never replaces that report.",
            "Talk with the person alone if it is safe, never "
            "through the caregiver or family member you are "
            "worried about. Use a real interpreter where one is "
            "needed.",
            "Do not investigate it yourself or confront anyone. "
            "Write down what you saw and heard, with dates, and "
            "give it to the people whose job it is.",
            "Money being taken moves fast. With the person's "
            "agreement where they can give it, legal aid and their "
            "own bank are same-day calls; ask what can be frozen "
            "or watched and what papers are needed.",
            "Check the basics tonight: food, medicine, heat, "
            "water, and a safe place to sleep. No domestic "
            "violence address is ever shown here.",
            "Papers if you have them: ID, a medicine list, benefit "
            "or bank letters, any power-of-attorney papers, and "
            "the names of people who come into the home. Do not "
            "take originals away from the person.",
        ],
        "tomorrow": [
            "Legal aid, home health, food, and benefits, with one "
            "named person checking back in.",
            "Caregiver help where neglect is really a caregiver "
            "who has collapsed under the job.",
        ],
        "notes": "Honest gaps: who adult protective services can "
                 "serve, and what they can make happen, differs by "
                 "state, and an adult who can decide for themselves "
                 "may refuse some help. Report anyway where your "
                 "duty says report, and never promise an outcome. "
                 "This page is not legal advice.",
    },
    "oxygen-power-outage": {
        "group": "Health and crisis",
        "title": "Oxygen or powered medical equipment and the "
                 "power is out",
        "who": "EMS, fire, dispatch, home-health and aging staff, "
               "clergy",
        "summary": "The concentrator, ventilator, pump, or powered "
                   "chair has only the battery or tank that is "
                   "left.",
        "first_types": ["home_health", "medical_care"],
        "backup_types": ["disaster_relief", "warming_station",
                         "emergency_shelter", "transportation"],
        "tomorrow_types": ["home_health", "public_benefits",
                           "power_bill_help", "disability_services",
                           "emergency_financial_help"],
        "tonight": [
            "If the person depends on the equipment to stay alive, "
            "or has trouble breathing or other medical danger, "
            "call 911 now. Do not wait to see how long a battery "
            "lasts. This page is not medical advice.",
            "Call the equipment supplier and the power company. "
            "Say plainly what the equipment is, how much battery "
            "or tank is left, and ask about backup tanks, a swap, "
            "and any medical-need list. A list is not a promise "
            "the power comes back first.",
            "No candles, gas lights, or smoking near oxygen — "
            "battery lights only. Never run a generator inside a "
            "home, basement, or garage, or outside an open window "
            "or door where exhaust can come in.",
            "Ask before moving anyone: does the shelter or warming "
            "place really have power, outlets, and room for the "
            "equipment, and does the ride fit it? Call 211 if the "
            "first listings do not answer.",
            "Papers if you have them: the supplier's number from "
            "the equipment, a medicine and equipment list, "
            "coverage cards, and the prescriber's name. No papers "
            "never delays 911.",
        ],
        "tomorrow": [
            "A written outage plan with the supplier and care "
            "team: backup tanks or batteries, how long they last, "
            "and where the person goes when they run out.",
            "Power-bill and benefits help if a cut-off, not a "
            "storm, is the real problem.",
        ],
        "notes": "Honest gaps: battery and tank time depends on "
                 "the device and its settings, shelters may have no "
                 "power either, and a widespread outage can swamp "
                 "every supplier at once. When the equipment keeps "
                 "someone alive, emergency services come first.",
    },
    "medical-equipment-broke": {
        "group": "Health and crisis",
        "title": "Wheelchair or medical equipment broke and the "
                 "person is stranded",
        "who": "Police, EMS, disability and home-health staff, "
               "transit and shelter staff",
        "summary": "A chair, lift, brace, or other equipment "
                   "stopped working, and the person cannot move, "
                   "get home, or get out of bed.",
        "first_types": ["disability_services", "home_health"],
        "backup_types": ["transportation", "medical_care",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["disability_services", "public_benefits",
                           "legal_aid", "home_repair_weatherization",
                           "family_support_case_management"],
        "tonight": [
            "Ask the person what they need and what is safe. They "
            "know their equipment and their body. Medical danger, "
            "a fall, or being stuck somewhere unsafe means 911.",
            "Do not lift, transfer, or take equipment apart in a "
            "way the person says is unsafe, and do not leave "
            "someone in a chair or bed with no way to reach food, "
            "water, medicine, or a bathroom.",
            "Call the supplier who provided the equipment first, "
            "then the coverage plan if there is one. Ask about "
            "after-hours repair, warranty, a loaner, and who pays "
            "— rented and owned equipment can follow different "
            "rules.",
            "Call disability listings and ask about loan closets "
            "and repair help, saying the real size and kind. A "
            "borrowed chair that does not fit can injure someone.",
            "Book only a ride that fits the person and the broken "
            "equipment, and say so out loud on the call.",
            "Papers if you have them: the supplier's name from the "
            "equipment, coverage cards, the prescriber's name, and "
            "any warranty or delivery papers. A photo of the "
            "broken part helps a repair call.",
        ],
        "tomorrow": [
            "Repair or replacement started in writing, benefits "
            "help if coverage is the wall, and legal aid if a "
            "denial needs answering.",
            "A backup plan: a charged battery, a loaner source, "
            "and a person who can be called at night.",
        ],
        "notes": "Honest gaps: parts, prior approval, and repair "
                 "shops can take days or longer, custom chairs "
                 "rarely have a same-day twin, and many counties "
                 "have no loan closet at all. Never promise a "
                 "repair date or that coverage will pay.",
    },
    "pregnant-no-care": {
        "group": "Children, family, and older people",
        "title": "Pregnant with no prenatal care and no insurance",
        "who": "Clinic and school staff, clergy, case workers, "
               "food and shelter staff",
        "summary": "The person may have a place to sleep, but has "
                   "had no prenatal visits and no way to pay for "
                   "them. For no bed tonight, use the pregnant "
                   "with nowhere to sleep plan as well.",
        "first_types": ["pregnancy_maternal", "medical_care"],
        "backup_types": ["public_benefits", "food_benefits",
                         "information_referral"],
        "tomorrow_types": ["food_benefits", "public_benefits",
                           "diapers_baby_supplies", "transportation",
                           "dental_care",
                           "family_support_case_management"],
        "tonight": [
            "Labor, bleeding, bad pain, or other medical danger "
            "means 911, insurance or not. This page is not "
            "medical advice.",
            "Call pregnancy and clinic listings, including the "
            "local health department, and ask for the first real "
            "prenatal appointment, what it costs with no "
            "insurance, and how late in pregnancy they take "
            "someone new.",
            "Start the coverage application the same day. Ask "
            "whether temporary coverage for prenatal care exists "
            "while an application is decided, and whether "
            "pregnancy changes the income rules — it often does, "
            "but only the benefits office can say for this person.",
            "Ask privately about safety at home, food, medicine, "
            "and substance use, without judgment, and follow "
            "mandated reporting and agency policy.",
            "Papers if you have them: photo ID, proof of address "
            "and income, any pregnancy test or medical papers, "
            "and a medicine list. A person with no papers should "
            "still call and ask what to bring instead.",
        ],
        "tomorrow": [
            "Food benefits, a ride plan for every visit, baby "
            "supplies, and one named contact who knows the due "
            "date.",
            "Coverage followed to a real answer, not left as an "
            "application nobody checks.",
        ],
        "notes": "Honest gaps: some counties have no prenatal "
                 "provider taking new uninsured patients, waits are "
                 "real, and coverage rules differ by state, income, "
                 "and immigration status. A listing is not an "
                 "appointment, and nobody here can promise coverage.",
    },
    "miscarriage-stillbirth": {
        "group": "Children, family, and older people",
        "title": "Miscarriage or stillbirth",
        "who": "Hospital and clinic staff, clergy, counselors, "
               "school and case workers",
        "summary": "A baby has died before or during birth. "
                   "Medical care, grief, and hard practical "
                   "questions all arrive at once.",
        "first_types": ["pregnancy_maternal", "medical_care"],
        "backup_types": ["crisis_suicide_help", "mental_health",
                         "support_groups"],
        "tomorrow_types": ["mental_health", "support_groups",
                           "burial_funeral_help", "public_benefits",
                           "emergency_financial_help", "legal_aid"],
        "tonight": [
            "Heavy bleeding, bad pain, fever, fainting, or other "
            "medical danger means 911 or emergency care now. This "
            "page is not medical advice, and only the care team "
            "can say what medical care is needed.",
            "Use the words the family uses, including the baby's "
            "name if there is one. Do not explain why it happened, "
            "assign blame, or hurry anyone past the first hours.",
            "Ask the care team what choices really exist — time "
            "with the baby, photos or keepsakes, testing, and "
            "burial or cremation — and which choices have a "
            "deadline. Write the answers down for the family.",
            "A mental health crisis means 988. Partners, other "
            "children, and grandparents grieve too, and may need "
            "their own call.",
            "Papers if you have them: photo ID, coverage cards, "
            "any medical papers, and the name of the clinic or "
            "hospital contact. Paperwork can wait behind medical "
            "care.",
        ],
        "tomorrow": [
            "A follow-up medical appointment really booked, grief "
            "support the family chooses, and burial or funeral "
            "help where money is the wall.",
            "Benefits, emergency funds, and legal aid for work "
            "leave, bills, or records questions, at the family's "
            "pace.",
        ],
        "notes": "Honest gaps: many counties have no pregnancy-loss "
                 "support group, funeral and burial money is small "
                 "and rules differ, and testing does not always find "
                 "a cause. Never promise an answer, a payment, or "
                 "that grief will follow a schedule.",
    },
    "cancer-no-insurance": {
        "group": "Health and crisis",
        "title": "Cancer diagnosis with no insurance",
        "who": "Hospital and clinic staff, social workers, clergy, "
               "case workers",
        "summary": "The diagnosis is real, treatment cannot wait "
                   "forever, and there is no coverage to pay for it.",
        "first_types": ["medical_care", "public_benefits"],
        "backup_types": ["emergency_financial_help",
                         "pharmacy_prescription_help",
                         "information_referral"],
        "tomorrow_types": ["transportation", "food_pantry_groceries",
                           "legal_aid", "support_groups",
                           "home_health",
                           "family_support_case_management"],
        "tonight": [
            "Medical danger means 911. This page is not medical "
            "advice and does not judge how fast treatment must "
            "start — the care team does, so ask them plainly.",
            "Get a named hospital social worker or financial "
            "counselor into the case today. Ask about charity or "
            "reduced-cost care, payment plans, and who helps with "
            "coverage applications.",
            "Apply for public coverage right away and ask whether "
            "disability, income, or the kind of cancer opens a "
            "door. Breast and cervical cancer can have special "
            "treatment coverage, with strict rules about where "
            "and how the diagnosis was made, so ask before "
            "assuming either way.",
            "Ask the care team about medicine help and whether a "
            "clinical trial is a real option for this person. A "
            "trial is a medical decision, never a promise of free "
            "treatment.",
            "Papers if you have them: photo ID, diagnosis and test "
            "records, proof of address and income, bank or benefit "
            "letters, and a medicine list. Records travel badly, "
            "so help the person keep one folder.",
        ],
        "tomorrow": [
            "Coverage followed to a real answer, rides and food "
            "for treatment days, and prescription help.",
            "Legal aid for work, disability, or debt questions, "
            "and support the person actually wants.",
        ],
        "notes": "Honest gaps: charity care, coverage, and drug "
                 "help each have their own tests and can still leave "
                 "bills, rural treatment can mean long rides and "
                 "nights away, and funds open and close. Never "
                 "promise coverage, a start date, or an outcome.",
    },
    "deaf-blind-crisis": {
        "group": "Health and crisis",
        "title": "Deaf, blind, or no English in a crisis",
        "who": "Police, EMS, dispatch, hospital, shelter and "
               "school staff, clergy",
        "summary": "Help may be in the room, but the person cannot "
                   "hear it, see it, or understand the language it "
                   "is offered in.",
        "first_types": ["disability_services",
                         "immigrant_refugee_services"],
        "backup_types": ["crisis_suicide_help", "medical_care",
                         "legal_aid", "information_referral"],
        "tomorrow_types": ["disability_services",
                           "immigrant_refugee_services",
                           "vision_care", "legal_aid",
                           "family_support_case_management",
                           "phone_internet_help"],
        "tonight": [
            "Danger right now means 911, and tell dispatch the "
            "communication need in the same breath. A mental "
            "health crisis means 988; ask how that call can be "
            "made in the person's own way of communicating.",
            "Ask the person how they communicate best, and believe "
            "the answer: sign language, writing, captions, large "
            "print, Braille, a reader, touch, a communication "
            "device, or another spoken language.",
            "Get a qualified interpreter for anything medical, "
            "legal, or about safety — in person or by video or "
            "phone where that really works. Never use a child, "
            "and never the family member, partner, or driver you "
            "may be worried about. A translation app alone is not "
            "enough where a mistake can harm someone.",
            "Telephone relay services let deaf, hard of hearing, "
            "deaf-blind, and speech-disabled people make and take "
            "calls through a trained go-between. Accept relay "
            "calls like any other call, and speak to the person, "
            "not to the interpreter.",
            "Say the need out loud on every shelter, hospital, and "
            "ride call, and ask what will really be there on "
            "arrival. A service animal stays with the person. "
            "Mandated reporting and agency policy still apply, in "
            "a language and form the person can understand.",
            "Papers if you have them: ID, a communication card, "
            "coverage cards, a medicine list, and the name of a "
            "trusted contact. No papers never delays an "
            "interpreter or 911.",
        ],
        "tomorrow": [
            "Disability or immigrant services with the interpreter "
            "booked before the appointment, not chased after it.",
            "Legal aid where communication was refused, and a "
            "written or recorded plan in the form the person uses.",
        ],
        "notes": "Honest gaps: qualified interpreters, especially "
                 "at night, in rural counties, and for less common "
                 "languages or deaf-blind communication, can take "
                 "real time to find, and video interpreting fails "
                 "without a screen, signal, or sight. Never promise "
                 "one is on the way until someone has really booked "
                 "it. This page is not legal advice about access "
                 "rights.",
    },
    "interpreter-needed": {
        "group": "Health and crisis",
        "title": "Interpreter needed — a language beyond "
                 "Spanish",
        "who": "Police, EMS, school, library, church and case "
               "workers — every frontline role",
        "summary": "The person in front of you speaks a "
                   "language nobody on scene speaks. Guessing, "
                   "or using their child to interpret, can wreck "
                   "a medical, legal, or safety call.",
        "first_types": ["audio_translation_hearing",
                        "immigrant_refugee_services",
                        "information_referral"],
        "backup_types": ["legal_aid",
                         "family_support_case_management"],
        "tomorrow_types": ["immigrant_refugee_services",
                           "information_referral",
                           "family_support_case_management"],
        "tonight": [
            "Name the language first. A point-to-it language "
            "card or a phone translation app can find the "
            "language; do not guess from how a person looks. "
            "Getting the language right is half the call.",
            "Use a real interpreter line. Most 911 centers "
            "can add a phone interpreter, and 988 and 211 can "
            "bring an interpreter onto the line. Hospitals "
            "and government offices have to provide language "
            "help at no charge to the person — ask for it by "
            "name.",
            "Never use a child to interpret, and avoid family "
            "members for medical, legal, or safety matters. "
            "Meanings get softened, and some things will not "
            "be said in front of family at all.",
            "Speak to the person, not the interpreter, in "
            "short plain sentences. Check understanding by "
            "asking the person to say it back, and write key "
            "facts — names, dates, places — where both sides "
            "can see them.",
        ],
        "tomorrow": [
            "Book the interpreter when you book the follow-up "
            "visit, not when you arrive. The listings under "
            "this guide include refugee and immigrant "
            "services that often know the local interpreter "
            "pools.",
            "Note the language in the file, with the person's "
            "permission, so the next worker starts with an "
            "interpreter on the line instead of starting "
            "over.",
        ],
        "notes": "Spanish has its own translated pages on this "
                 "site; this guide is for every other language. "
                 "A phone's machine translation is a bridge for "
                 "simple things — directions, a glass of water "
                 "— and is not a stand-in for an interpreter on "
                 "medical, legal, or safety matters.",
    },
    "detox-no-bed-tonight": {
        "group": "Health and crisis",
        "title": "Wants detox, but every bed is full tonight",
        "who": "EMS, police, peer coaches, counselors, ER staff, clergy",
        "summary": "The person is asking for detox now, every place "
                   "called is full, and waiting may not be medically safe.",
        "first_types": ["detox", "medical_care"],
        "backup_types": ["crisis_suicide_help", "addiction_treatment",
                         "emergency_shelter", "information_referral"],
        "tomorrow_types": ["detox", "addiction_treatment",
                           "recovery_housing_support", "public_benefits",
                           "transportation"],
        "tonight": [
            "Medical danger decides first, not bed space. Alcohol "
            "withdrawal can be severe and can kill, and other "
            "withdrawal can need medical care too. A seizure, "
            "confusion, seeing things that are not there, chest "
            "pain, trouble breathing, repeated vomiting, or thoughts "
            "of suicide mean 911 or emergency care now. Follow "
            "clinical protocol; this page is not medical advice.",
            "Do not give the person alcohol, drugs, or someone "
            "else's medicine, and do not make up a taper plan. Only "
            "a clinician can say whether waiting at home or in a "
            "shelter is safe.",
            "Keep calling together and widen the map. Ask each place "
            "about a cancellation list, the next assessment time, "
            "no-insurance rules, pregnancy, medicine for withdrawal "
            "or cravings, and who they call when they are full. "
            "Call 211 and crisis listings too.",
            "If a clinician says tonight can be waited out, make a "
            "real plan: a safe indoor place, a person who will check "
            "in, a charged phone, the first call to make in the "
            "morning, and a ride. A shelter bed is not detox and "
            "shelter staff may not be able to watch withdrawal.",
            "Papers if you have them: photo ID, coverage card, a "
            "medicine list, and treatment or discharge papers. "
            "Missing papers should not stop the calls.",
        ],
        "tomorrow": [
            "Call again as soon as intake opens; a bed that was full "
            "last night may open, and a promised callback may not "
            "come. Book treatment after detox and the ride together.",
            "Coverage, benefits, and recovery housing, so money and "
            "nowhere to go do not close the window again.",
        ],
        "notes": "There is no live detox bed board here. 'Full' is "
                 "an answer for that hour, not a plan, and no listing "
                 "promises a bed, a start date, or safe withdrawal.",
    },
    "veteran-crisis": {
        "group": "Health and crisis",
        "title": "Veteran in crisis",
        "who": "Police, EMS, dispatch, veterans workers, clergy, "
               "hospital and shelter staff",
        "summary": "A veteran is in a mental health or suicide "
                   "crisis, with or without a home, coverage, or papers.",
        "first_types": ["crisis_suicide_help", "veterans_services"],
        "backup_types": ["mental_health", "medical_care",
                         "emergency_shelter"],
        "tomorrow_types": ["veterans_services", "mental_health",
                           "public_benefits",
                           "permanent_affordable_housing",
                           "id_documents"],
        "tonight": [
            "Danger right now, a weapon, or a plan the person may "
            "act on means 911. Do not handle a weapon yourself; "
            "follow your agency's policy and stay only if it is safe.",
            "Call 988 together and press 1 for responders trained "
            "to help veterans. That help is for veterans whether or "
            "not they are enrolled in veterans health care.",
            "For a suicide crisis, the nearest emergency room is a "
            "real door, veterans facility or not. Tell staff as soon "
            "as possible that the person is a veteran and ask about "
            "emergency suicide-care coverage. Do not promise it will "
            "be free; service and medical rules decide.",
            "Check pain, sleep, medicine, alcohol or drugs, and "
            "whether the person has a safe place after the crisis. "
            "Do not make them retell their service or prove a "
            "discharge status to get crisis help.",
            "Papers if you have them: photo ID, discharge papers, "
            "coverage card, and a medicine list. No papers does not "
            "close 988 or an emergency room.",
        ],
        "tomorrow": [
            "A booked mental health appointment and a named person "
            "who will check in, not just a phone number.",
            "Veterans benefits, health care, housing, and discharge "
            "papers, in the order the veteran can face.",
        ],
        "notes": "Discharge and service rules differ by program, "
                 "and a crisis line is not a bed. Never decide "
                 "eligibility yourself or promise care will be paid for.",
    },
    "death-no-money": {
        "group": "Home, money, and food",
        "title": "Someone died and there is no money for burial or cremation",
        "who": "Hospital and hospice staff, clergy, police, county "
               "and case workers",
        "summary": "A death has happened, the family cannot pay a "
                   "funeral home, and nobody knows who is supposed to help.",
        "first_types": ["burial_funeral_help", "public_benefits"],
        "backup_types": ["emergency_financial_help", "veterans_services",
                         "information_referral", "legal_aid"],
        "tomorrow_types": ["legal_aid", "public_benefits",
                           "support_groups",
                           "family_support_case_management",
                           "id_documents"],
        "tonight": [
            "An unexpected death, or a person found dead, means 911 "
            "first. Follow law enforcement and the medical examiner; "
            "their release may have to come before any arrangements.",
            "Do not let grief sign a contract in a hurry. A family "
            "can ask funeral homes for prices by phone and for a "
            "written, itemized price list, and can compare direct "
            "cremation or immediate burial with only the goods and "
            "services they choose.",
            "Ask county social services or the local government "
            "where the person lived and where they died what help, "
            "if any, exists for a family who cannot pay, and ask "
            "before signing. County help and unclaimed-body rules "
            "are not the same thing, and they differ by place.",
            "Say the hard part plainly: an unclaimed-body process is "
            "not a free funeral grant. It may take away the family's "
            "choice of burial or cremation, the timing, or the "
            "return of ashes. Ask exactly what would happen, and by "
            "what deadline, before anyone decides not to claim.",
            "Papers if you have them: the person's ID, death "
            "certificate when it exists, discharge papers, marriage "
            "papers, insurance or prepaid-funeral papers, a will, "
            "and proof of income or estate. Keep originals safe.",
        ],
        "tomorrow": [
            "Ask benefits listings about survivor and veterans "
            "burial help; both have narrow rules and neither should "
            "be promised. Keep every receipt.",
            "Legal aid for the estate, debts, and who may make "
            "decisions, plus grief support and practical family help.",
        ],
        "notes": "Many counties publish no burial fund for a "
                 "claimed body, charity money runs out, and a listing "
                 "is not payment. Call before promising a cremation, "
                 "a grave, ashes, or a dollar amount.",
    },
    "suicide-loss": {
        "group": "Health and crisis",
        "title": "Family after a suicide",
        "who": "Police, EMS, clergy, hospital, school and case workers",
        "summary": "Someone has died by suicide and the people left "
                   "behind need safety, practical help, and no blame.",
        "first_types": ["crisis_suicide_help", "support_groups"],
        "backup_types": ["mental_health", "burial_funeral_help",
                         "family_support_case_management"],
        "tomorrow_types": ["mental_health", "support_groups",
                           "legal_aid", "public_benefits",
                           "food_pantry_groceries"],
        "tonight": [
            "If anyone else may act on thoughts of suicide, call 911 "
            "for danger right now and call or text 988 together. "
            "Follow your agency's policy and mandated reporting.",
            "Let law enforcement and the medical examiner lead the "
            "scene. Do not move or clean anything until they say the "
            "place is released, and warn the family before anyone "
            "goes back in.",
            "Do not guess why it happened, assign blame, or repeat "
            "method or scene details to family, school, work, or "
            "social media. Children need plain, age-right truth "
            "from a trusted adult, not details and not a lie that "
            "will break later.",
            "Do the practical things: one contact person, food, "
            "children cared for, medicine, a safe place to sleep, "
            "and help telling school or work only what they need.",
            "Papers if you have them: ID, insurance or prepaid-"
            "funeral papers, discharge papers, and a will. The death "
            "certificate and most paperwork can wait until tomorrow.",
        ],
        "tomorrow": [
            "Ask whether a grief group is really for suicide loss "
            "or for grief in general, and let the family choose. "
            "Book counseling for anyone who wants it.",
            "Funeral money, survivor benefits, legal aid, and a "
            "school or work contact, one step at a time.",
        ],
        "notes": "Suicide-specific support is scarce in many "
                 "counties and a general grief listing should not be "
                 "sold as the same thing. This page does not assess "
                 "anyone's risk.",
    },
    "missing-person": {
        "group": "Tonight and safety",
        "title": "Adult or child missing — the first hours",
        "who": "Police, dispatch, school and county staff, clergy, "
               "shelter and hospital staff",
        "summary": "Someone cannot be found. The first report and "
                   "the first facts matter more than a perfect search plan.",
        "first_types": ["family_support_case_management",
                        "youth_services"],
        "backup_types": ["human_trafficking", "crisis_suicide_help",
                         "seniors_aging_services",
                         "information_referral"],
        "tomorrow_types": ["family_support_case_management", "legal_aid",
                           "mental_health", "human_trafficking"],
        "tonight": [
            "Call 911 or local law enforcement now. Do not wait a "
            "day to report a child, an older person, or anyone who "
            "may be in danger, and do not assume an adult must be "
            "gone a set number of hours first.",
            "While one person calls, check the immediate dangerous "
            "places if it is safe: water, cars, closets, sheds, and "
            "the last place the person was seen. Then leave their "
            "room, devices, and belongings as law enforcement directs.",
            "Give exact facts: a recent photo, age, height, clothes, "
            "medicine or disability, phone and car, last time and "
            "place seen, and who they may be with. Say plainly about "
            "suicide, dementia, trafficking, or violence at home.",
            "Ask for the case number, the investigator's contact, "
            "whether the report has been entered in the missing-"
            "person databases, and whether an alert fits the rules. "
            "An alert is never promised; each kind has criteria.",
            "Papers if you have them: a recent clear photo, ID or "
            "school papers, medicine list, phone and car details, "
            "and custody papers for a child.",
        ],
        "tomorrow": [
            "One family contact, a written timeline, and updates "
            "through law enforcement before public posts. Ask what "
            "should and should not be shared.",
            "Family support, counseling, legal aid, and trafficking "
            "advocacy where the facts call for it.",
        ],
        "notes": "An adult may have left to be safe. If a person "
                 "is found, their location is not automatically the "
                 "reporter's to know, and no domestic violence "
                 "address is ever shown here.",
    },
    "sex-offender-housing": {
        "group": "Papers, records, and coming home",
        "title": "Housing with sex-offender registration and residency rules",
        "who": "Probation and reentry staff, police, clergy, case workers",
        "summary": "A person who must register needs a lawful "
                   "address, and a wrong address can be a new crime.",
        "first_types": ["reentry", "second_chance_housing"],
        "backup_types": ["transitional_housing", "emergency_shelter",
                         "legal_aid", "information_referral"],
        "tomorrow_types": ["legal_aid", "id_documents",
                           "fair_chance_employment", "public_benefits",
                           "family_support_case_management"],
        "tonight": [
            "Supervision and registration come before housing. Get "
            "the person's exact written conditions and reporting "
            "deadlines from the supervising officer or registry "
            "office; this page cannot read them from a charge name.",
            "Residency and presence rules depend on the state, the "
            "offense, its date, local rules, and supervision "
            "conditions, which may be stricter than state law. Have "
            "the officer or registry office clear the exact address "
            "before a lease, a deposit, or a move-in. A map guess "
            "about a school or child care center is not clearance.",
            "Never use another person's address, hide where the "
            "person sleeps, coach them to lie to a landlord or an "
            "officer, or help them evade registration or supervision. "
            "If there is no lawful bed tonight, tell supervision that "
            "plainly and ask what to do.",
            "Ask every shelter and program its registration rule out "
            "loud, including children on site and approved-address "
            "rules, before anyone travels. Subsidized housing may "
            "have strict bars; ask, do not assume either way.",
            "Papers if you have them: supervision conditions, "
            "registration proof, photo ID, income proof, and any "
            "written address approval.",
        ],
        "tomorrow": [
            "Reentry and second-chance housing with the written "
            "conditions in hand, and legal aid if a rule or record "
            "is unclear or wrong.",
            "ID, work that fits the conditions, benefits, and a "
            "reporting calendar so a deadline is not missed.",
        ],
        "notes": "This is not legal advice and Verified Aid cannot "
                 "clear an address. Lawful beds are scarce and many "
                 "programs say no; a listing is never approval.",
    },
    "record-eviction-big-dog": {
        "group": "Papers, records, and coming home",
        "title": "Record, eviction, and a big or banned-breed dog",
        "who": "Case workers, reentry and shelter staff, clergy, "
               "housing navigators",
        "summary": "Each barrier alone gets a no. Together, "
                   "application fees can drain the money before a door opens.",
        "first_types": ["second_chance_housing", "reentry",
                        "family_support_case_management"],
        "backup_types": ["emergency_shelter", "pet_help",
                         "rental_assistance", "legal_aid"],
        "tomorrow_types": ["legal_aid", "expungement", "pet_help",
                           "fair_chance_employment", "id_documents"],
        "tonight": [
            "Put all three barriers on the table before any fee is "
            "paid: which offense and how old, whether the eviction "
            "was a filing or a judgment and what is still owed, and "
            "the dog's real weight, breed, and behavior. Ask for "
            "the screening rules in writing.",
            "Do not pay a non-refundable application fee until the "
            "place says this record, this eviction, and this dog can "
            "pass. 'Pet friendly' often still means a weight cap, a "
            "breed list, or an insurance rule.",
            "Work two plans at once: housing that takes the dog, and "
            "short foster or boarding if a bed opens first. A service "
            "or assistance animal is not a pet; legal aid can explain "
            "the rules. Never fake papers for a dog.",
            "If tonight has no door, call shelters with the whole "
            "picture and call 211. Do not send the person to a place "
            "that will turn them or the dog away at intake.",
            "Papers if you have them: photo ID, income proof, court "
            "and eviction papers, proof of payment or completion, "
            "references, and the dog's vet and shot records.",
        ],
        "tomorrow": [
            "Legal aid for record errors, expungement or record "
            "clearing, and what an eviction record really shows.",
            "Second-chance landlords, rental help, vet help, and "
            "work, with fees spent only where the rules fit.",
        ],
        "notes": "There may be no verified place in the county "
                 "that takes all three. Say so plainly, widen the map "
                 "with the person, and never promise a landlord, a "
                 "breed exception, or a cleared record.",
    },
    "couple-pet-intoxicated": {
        "group": "Tonight and safety",
        "title": "Couple with a pet, one or both intoxicated",
        "who": "Police, EMS, outreach, shelter and hospital staff, clergy",
        "summary": "Two adults, a pet, and alcohol or drugs — the "
                   "hardest placement to make before intake closes.",
        "first_types": ["emergency_shelter", "winter_shelter",
                        "warming_station"],
        "backup_types": ["pet_help", "detox",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["family_support_case_management",
                           "addiction_treatment", "pet_help",
                           "rental_assistance", "hot_meals"],
        "tonight": [
            "Medical danger first for both people, and do not assume "
            "it is only alcohol or drugs. Head injury, diabetes, "
            "cold, and withdrawal can look the same. Follow protocol, "
            "call 911 where there is danger, and nobody intoxicated drives.",
            "Speak with each person alone if it is safe. A couple is "
            "not automatically safe together, and one person may want "
            "a different door. Violence or fear means a hotline and "
            "your agency's policy, not a shared placement.",
            "Ask every rule on one call before anyone travels: "
            "couples in the same room or building, pet size and crate, "
            "sobriety or intoxication rule, last intake, ID, and "
            "wheelchair or medical needs.",
            "If no place takes all three, work the backups in the "
            "order the people choose: warming place, emergency funds, "
            "short pet boarding or foster, detox if wanted, or "
            "separate beds only with real consent. Call 211 before "
            "the street or a car becomes the plan.",
            "Papers if you have them: photo ID for both, marriage "
            "papers only if a place asks, medicine lists, and the "
            "pet's vet and shot records.",
        ],
        "tomorrow": [
            "One case manager for the household, a meal, pet help, "
            "and treatment or detox if either person wants it.",
            "Rental help that takes the pet, started while last "
            "night's no answers are still written down.",
        ],
        "notes": "Many counties have no bed that takes a couple, a "
                 "pet, and intoxication together. No domestic "
                 "violence address is ever shown here, and no motel "
                 "or bed should be promised before the call.",
    },
    "psychosis-family": {
        "group": "Health and crisis",
        "title": "Family: a loved one is psychotic and refusing help",
        "who": "Police, EMS, crisis and case workers, clergy, "
               "hospital staff",
        "summary": "The family can see the person getting worse, "
                   "the person says nothing is wrong, and voluntary help is refused.",
        "first_types": ["crisis_suicide_help", "mental_health"],
        "backup_types": ["medical_care",
                         "family_support_case_management", "legal_aid"],
        "tomorrow_types": ["mental_health", "support_groups",
                           "pharmacy_prescription_help",
                           "family_support_case_management",
                           "public_benefits"],
        "tonight": [
            "Danger to anyone right now means 911. Call or text 988 "
            "and ask about mobile crisis even when suicide is not "
            "mentioned. Infection, head injury, missed medicine, and "
            "drugs can look like psychosis, so medical danger comes first.",
            "Keep it quiet and simple: one person talking, plain "
            "words, room to move, children somewhere safe. Do not "
            "argue about beliefs, corner, or restrain the person, "
            "and do not handle a weapon yourself.",
            "Try voluntary help first and say exactly what is being "
            "offered: a crisis worker, a clinic, or an emergency "
            "room, and who would go along. Refusing medicine or "
            "acting strangely, by itself, may not meet the legal "
            "test for forcing an examination.",
            "In North Carolina and Virginia, family can ask a "
            "magistrate, or a clerk in North Carolina, about a sworn "
            "petition for custody for an examination. The rules "
            "differ, but recent facts matter: danger to self or "
            "others, or serious harm from not meeting basic needs. "
            "An examiner then decides; release is possible. This is "
            "general information, not legal advice.",
            "Papers if you have them: a dated timeline with exact "
            "words and acts, medicine list, provider and hospital "
            "names the family already knows, insurance card, and any "
            "advance directive or guardianship papers.",
        ],
        "tomorrow": [
            "A booked appointment or crisis follow-up, medicine "
            "help, and a family support group, whether or not the "
            "person was held.",
            "Case management, benefits, and legal aid for "
            "guardianship or advance-directive questions, at a pace "
            "the family can keep.",
        ],
        "notes": "This page is not a diagnosis and cannot say "
                 "whether the legal test is met. Beds, examiners, and "
                 "mobile crisis hours differ by county, and a family "
                 "may be told no tonight. Write the facts down anyway.",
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
                         "emergency_financial_help", "medical_care",
                         "car_seat_help"],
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
    "school-supplies": {
        "group": "Children, family, and older people",
        "title": "Student needs school supplies or a uniform",
        "who": "School staff, counselors, social workers, "
               "clergy, family workers",
        "summary": "Term is starting, or the backpack is empty, "
                   "and the family cannot pay for supplies, a "
                   "backpack, or a required uniform.",
        "first_types": ["holiday_school_supplies", "clothing"],
        "backup_types": ["family_support_case_management",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["food_pantry_groceries",
                           "computers_to_keep", "clothing",
                           "family_support_case_management"],
        "tonight": [
            "Ask the school first. Counselors and school social "
            "workers keep supplies and uniform closets, and "
            "many schools quietly hold back a set for students "
            "whose families cannot pay. Nobody has to make a "
            "public case of it.",
            "Work the listings: back-to-school drives, church "
            "and civic giveaways, and clothing closets. Many "
            "run in late summer, and some run again in "
            "January. Call before sending a family — ask what "
            "is left, what sizes, and what to bring.",
            "A student who is homeless or in foster care "
            "should not be kept out of class over supplies or "
            "fees. Ask the school's homeless liaison or the "
            "child's social worker to step in.",
            "If the need is one exact thing — shoes that fit, "
            "a calculator, one uniform shirt — say so plainly "
            "when you call. Small exact asks get yes answers.",
        ],
        "tomorrow": [
            "Put the family on the list early for next term. "
            "Drives fill in the order people sign up, and "
            "schools often know the dates before they are "
            "posted anywhere.",
            "While you are at it, check the rest of the school "
            "list: glasses, a computer for homework, food for "
            "the weekend. The listings under this guide cover "
            "most of them.",
        ],
        "notes": "Giveaway dates and stock change every year "
                 "and run out fast. A listing is a lead, not a "
                 "promise — call and ask what is left before a "
                 "family makes the trip.",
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
    "bullying-school-refusal": {
        "group": "Children, family, and older people",
        "title": "Student is bullied, or will not go to school",
        "who": "School counselors, social workers, teachers, "
               "school nurses, family workers",
        "summary": "A student is being bullied, is scared to go "
                   "to school, or has stopped going. The two "
                   "often travel together, and both need a plan, "
                   "not a lecture.",
        "first_types": ["youth_services", "mental_health",
                        "crisis_suicide_help"],
        "backup_types": ["family_support_case_management",
                         "information_referral"],
        "tomorrow_types": ["legal_aid",
                           "family_support_case_management",
                           "youth_services"],
        "tonight": [
            "Safety first. If a student is in danger right now, "
            "call 911. If a student talks about suicide or "
            "hurting themselves, call or text 988 and follow "
            "your school's crisis policy the same day.",
            "Listen, and write it down. Dates, times, places, "
            "who was there, and what was said or done. Save "
            "messages and screenshots of online bullying, and "
            "tell the student and the family not to answer or "
            "forward them.",
            "Report it the way your school's policy says, in "
            "writing, and tell the family what happens next and "
            "when you will check back. Every state has an "
            "anti-bullying law, and schools must have a policy "
            "and a way to report.",
            "For a student who will not go: ask why before "
            "treating it as defiance. Bullying, worry and fear, "
            "a health problem, or trouble at home are common "
            "reasons. The school counselor is the first call, "
            "and the family belongs in the plan from the start.",
            "Agree on a safety and return plan: a named adult "
            "the student can go to, safer routes and times (the "
            "bus, lunch, the hallway), and a check-in date. "
            "Write it down and keep the date.",
        ],
        "tomorrow": [
            "If the school's steps do not stop it, the family "
            "can go up the line: principal, then the district "
            "office, then the state department of education. "
            "StopBullying.gov, the federal bullying site, lays "
            "out the steps and each state's law.",
            "Keep checking attendance and mood. A student who "
            "still will not go may need mental health help, a "
            "health check, or a different placement — and a "
            "homeless student's school liaison can take down "
            "barriers like rides and supplies.",
        ],
        "notes": "Do not promise a family an outcome, and do not "
                 "sit the students down together to work it out "
                 "— federal guidance says mediation can make "
                 "bullying worse. If the bullying is tied to "
                 "race, disability, sex, or another protected "
                 "class, civil rights duties may apply on top of "
                 "the school policy; the legal aid listings can "
                 "help a family ask. Nothing here is legal "
                 "advice.",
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
    "notary-fax-printing": {
        "group": "Papers, records, and coming home",
        "title": "Notary, fax, or printing for benefit paperwork",
        "who": "Library staff, case workers, clergy, aging and "
               "reentry workers",
        "summary": "The form is filled in, but it has to be "
                   "notarized, faxed, or printed — and the "
                   "person has no printer, no car, and no money "
                   "to spare.",
        "first_types": ["administrative_paperwork",
                        "wifi_computers_charging"],
        "backup_types": ["legal_aid", "mail_voicemail_help",
                         "information_referral"],
        "tomorrow_types": ["id_documents",
                           "administrative_paperwork"],
        "tonight": [
            "Call your own library first. Many public "
            "libraries print and copy cheap, some will fax, "
            "and some have a notary on certain days. Ask which "
            "of the three they do, what it costs, and the "
            "hours — before sending anyone.",
            "For a notary, ask around the offices the person "
            "already deals with. Banks often notarize free "
            "for their own customers, legal aid and social "
            "services offices often have a notary for their "
            "own clients' papers, and an office that needs "
            "the form sometimes notarizes it there. Ask.",
            "Tell the person: do not sign at home first. A "
            "notarized form is signed in front of the notary, "
            "with photo ID in hand. A form signed early often "
            "has to be done over.",
            "Faxes mostly belong to benefits and medical "
            "paperwork now. Keep the confirmation page — it "
            "is the proof the fax went through, with the date "
            "on it.",
        ],
        "tomorrow": [
            "Keep a copy of everything, every time: the "
            "signed form, the fax confirmation, and the name "
            "of the person who took it. Copies turn a "
            "lost-paper fight into one short phone call.",
            "If papers keep getting lost, set the person up "
            "with a mailing address or voicemail from the "
            "listings, so the next round of mail has "
            "somewhere to land.",
        ],
        "notes": "Costs are small but real, and each place sets "
                 "its own — nothing here is free unless the "
                 "place itself says so. Call and ask the price "
                 "first, so nobody is surprised at the counter.",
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
    "animal-control-call": {
        "group": "Rides, pets, and everyday needs",
        "title": "Animal control call — stray, loose, or "
                 "dangerous dog",
        "who": "Police, dispatch, animal control, EMS and fire "
               "crews, outreach workers",
        "summary": "The call is about the animal, not the "
                   "owner: a stray or loose dog, a bite, or an "
                   "animal that is in danger or causing it.",
        "first_types": ["pet_help", "information_referral"],
        "backup_types": ["medical_care", "emergency_shelter"],
        "tomorrow_types": ["pet_help", "legal_aid"],
        "tonight": [
            "Danger right now — a dog attacking, or loose in "
            "traffic — is a 911 call. A contained stray or a "
            "noise or nuisance call goes to animal control "
            "through dispatch or the non-emergency line, per "
            "your agency's policy.",
            "Do not chase or corner a scared dog. Note the "
            "place, the direction it went, its size and color, "
            "and whether it wears a collar, and give that to "
            "animal control. A good description finds more "
            "dogs than a chase does.",
            "A bite changes the call. The person bitten needs "
            "medical care, and the law in North Carolina and "
            "Virginia says animal bites are reported to the "
            "local health department, which sets the rabies "
            "watch with animal control. Ask if the dog's "
            "rabies shots are current, and write down what "
            "the owner says.",
            "If the dog's person is being arrested, taken to "
            "the hospital, or put out of a home, the dog "
            "still needs a plan tonight. See the pet "
            "safekeeping listings before the truck leaves.",
        ],
        "tomorrow": [
            "Loose-dog, cruelty, and neglect reports go to "
            "the county or city animal control office — keep "
            "the report number. Where there is no animal "
            "control office, dispatch or the sheriff's "
            "office will say who covers it.",
            "For the owner's side — pet food, vet bills, a "
            "place for the pet during a shelter stay — the "
            "pet help listings under this guide are the "
            "follow-up.",
        ],
        "notes": "Animal control is run by the county or the "
                 "city, so who answers and how fast is "
                 "different in every place, and some rural "
                 "areas have no animal control officer of their "
                 "own. Nothing here replaces your agency's "
                 "policy for animals at a scene.",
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
        "first_types": ["phone_internet_help",
                        "wifi_computers_charging"],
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

# Added Dec 19, 2026, from the job-categories gap audit: the needs
# each profession really meets that had no plan of their own. The
# audit, with its sources, is in the goal's hidden_files
# (job-categories-gap-audit-dec19.md). Every type named here exists
# in the directory; where a need is thin on the ground (storage,
# supervised visitation, medical respite), the plan says so instead
# of dressing up the nearest listing as the thing itself.
SITUATIONS.update({
    "deposit-and-fees": {
        "group": "Home, money, and food",
        "title": "Found a home — cannot pay the deposit, first "
                 "month, or fees",
        "who": "Case workers, housing navigators, clergy, county "
               "and shelter staff",
        "summary": "The hard part is done — a landlord said yes — "
                   "and the move-in money is the wall.",
        "first_types": ["rental_assistance",
                        "emergency_financial_help"],
        "backup_types": ["second_chance_housing",
                         "eviction_prevention",
                         "family_support_case_management"],
        "tomorrow_types": ["furniture_household_goods",
                           "power_bill_help",
                           "gas_heating_cooling_help",
                           "phone_internet_help"],
        "tonight": [
            "Get the real move-in total in writing: deposit, first "
            "month, application and background-check fees, utility "
            "deposits. Funders pay exact numbers, not guesses.",
            "Call rental and emergency-fund listings and ask what "
            "they cover, what papers they need, and how fast money "
            "moves — a lease start date can be lost in a slow week.",
            "Ask the landlord, in writing if possible, whether a "
            "pledge letter from an agency holds the unit while "
            "funds process.",
        ],
        "tomorrow": [
            "Furniture and household basics once the keys are in "
            "hand, and utility accounts in the person's own name.",
            "A budget plan for month two, when no one is helping "
            "with rent.",
        ],
        "notes": "Funds run out, and most programs pay the "
                 "landlord, not the person. Never promise a "
                 "deposit is covered until a funder says yes.",
    },
    "behind-on-rent": {
        "group": "Home, money, and food",
        "title": "Behind on rent or mortgage — home not lost yet",
        "who": "Case workers, clergy, county staff, housing "
               "navigators, legal aid",
        "summary": "No court date yet, or one is coming. Help now "
                   "costs a fraction of help after an eviction.",
        "first_types": ["rental_assistance", "mortgage_assistance",
                        "eviction_prevention"],
        "backup_types": ["legal_aid", "emergency_financial_help",
                         "public_benefits"],
        "tomorrow_types": ["budgeting_bills", "employment",
                           "family_support_case_management"],
        "tonight": [
            "Find out exactly where things stand: how much is "
            "owed, whether anything has been filed in court, and "
            "the next date on paper. Bring every letter.",
            "Call rental, mortgage, and eviction-prevention "
            "listings today — many funds only pay before a "
            "judgment, and some require the landlord's written "
            "agreement to accept.",
            "If court papers exist, legal aid goes on the call "
            "list tonight, not after the hearing.",
        ],
        "tomorrow": [
            "Benefits check: a missing benefit is often the hole "
            "in the budget.",
            "A written catch-up plan with the landlord, and budget "
            "help so next month is not the same call.",
        ],
        "notes": "Prevention funds have the strictest deadlines "
                 "in this directory. Call before the court date, "
                 "and never promise a landlord money an agency has "
                 "not approved.",
    },
    "benefits-denied-appeal": {
        "group": "Papers, records, and coming home",
        "title": "Benefits denied, cut, or billed back — the "
                 "appeal clock is running",
        "who": "Case workers, county staff, clinic and hospital "
               "staff, legal aid, clergy",
        "summary": "A denial letter, a cut notice, or an "
                   "overpayment bill. The paper has a deadline, "
                   "and the deadline is the emergency.",
        "first_types": ["public_benefits", "legal_aid"],
        "backup_types": ["health_advocacy",
                         "administrative_paperwork",
                         "information_referral"],
        "tomorrow_types": ["family_support_case_management",
                           "tax_help", "employment"],
        "tonight": [
            "Read the notice for three things: what changed, the "
            "appeal deadline, and whether benefits continue if "
            "the appeal is filed in time. Ask the agency to say "
            "all three out loud.",
            "File or start the appeal before the deadline even "
            "if papers are missing — a filed appeal can be "
            "fixed; a missed deadline usually cannot.",
            "Keep the envelope and write the date the letter "
            "arrived on it. Deadlines are counted from paper, "
            "not memory.",
        ],
        "tomorrow": [
            "Gather the proof the notice asks for, with "
            "case-management help, and keep copies of everything "
            "sent.",
            "Food, medicine, and power help while the appeal "
            "runs — an appeal does not pay this week's bills.",
        ],
        "notes": "This page is not legal or benefits advice, and "
                 "eligibility is always the agency's call. Legal "
                 "aid and the agency's own appeal line are the "
                 "authorities — call them.",
    },
    "guardianship-and-decisions": {
        "group": "Children, family, and older people",
        "title": "Adult who cannot make their own decisions — "
                 "guardianship, payee, and safety",
        "who": "Aging and adult protective staff, hospital and "
               "case workers, clergy, family callers",
        "summary": "Bills unpaid, medicine skipped, money "
                   "disappearing, or no one legally able to sign. "
                   "Someone has to be able to act.",
        "first_types": ["legal_aid", "seniors_aging_services"],
        "backup_types": ["disability_services", "public_benefits",
                         "family_support_case_management"],
        "tomorrow_types": ["health_advocacy", "caregiving_support",
                           "administrative_paperwork"],
        "tonight": [
            "Safety first: if the person is being harmed, "
            "exploited, or cannot be left alone, follow your "
            "mandated reporting duty and agency policy — adult "
            "protective services is the door.",
            "Ask what already exists before starting court: a "
            "power of attorney, a health care agent, a "
            "representative payee. The least restrictive working "
            "option is the goal.",
            "Call legal aid and aging listings and ask who "
            "petitions, what a doctor must document, and what "
            "happens while a case waits.",
        ],
        "tomorrow": [
            "Money management and payee help so rent and "
            "medicine are covered while legal steps run.",
            "A family meeting plan: who does what, in writing, "
            "so one person is not carrying everything.",
        ],
        "notes": "Court names, forms, and rules differ between "
                 "North Carolina and Virginia, and guardianship "
                 "is a last resort, not a first step. This page "
                 "is not legal advice.",
    },
    "kinship-caregiver": {
        "group": "Children, family, and older people",
        "title": "Kinship care — a relative or family friend "
                 "suddenly raising the children",
        "who": "Social workers, school staff, clergy, case "
               "workers, court and county staff",
        "summary": "The children arrived with a bag, not a plan. "
                   "A grandparent, an aunt, or a family friend is "
                   "now the parent, often overnight.",
        "first_types": ["kinship_care",
                        "family_support_case_management",
                        "childcare_subsidy"],
        "backup_types": ["food_pantry_groceries", "clothing",
                         "legal_aid"],
        "tomorrow_types": ["public_benefits", "childcare",
                           "support_groups", "education_ged"],
        "tonight": [
            "Cover tonight first: food, beds, diapers or "
            "formula, and medicine the children cannot skip.",
            "Call family-support listings and ask about kinship "
            "navigator help, child-only benefits, and childcare "
            "subsidy — many do not require a court order to "
            "start.",
            "Ask the children's school who the family liaison "
            "is — kinship children often qualify for immediate "
            "enrollment help — and ask legal aid what paper "
            "gives the caregiver standing for school and "
            "medical consent in this state.",
        ],
        "tomorrow": [
            "Benefits for the children in their own right, "
            "clothing in the right sizes, and a support group "
            "of other kinship caregivers.",
            "A longer plan with the case worker: how long this "
            "may last, and what help changes if it becomes "
            "permanent.",
        ],
        "notes": "Rules for kinship payments and consent differ "
                 "by state and by whether child welfare is "
                 "involved. Ask the county agency to say which "
                 "kind of kinship case this is.",
    },
    "aging-out-foster-care": {
        "group": "Children, family, and older people",
        "title": "Young person aging out of foster care or "
                 "leaving state custody",
        "who": "Social workers, school staff, youth workers, "
               "case workers, clergy",
        "summary": "Eighteen or twenty-one is coming, or already "
                   "passed, and the placement, the money, and the "
                   "adults all end at once.",
        "first_types": ["youth_services", "transitional_housing"],
        "backup_types": ["education_ged", "employment",
                         "id_documents"],
        "tomorrow_types": ["public_benefits",
                           "family_support_case_management",
                           "mental_health"],
        "tonight": [
            "Sleep tonight and this week first: ask youth and "
            "transitional-housing listings about age limits and "
            "whether former foster youth get priority — many "
            "programs hold beds for exactly this.",
            "Papers before anything: ID, Social Security card, "
            "birth certificate, education and medical records. "
            "Leaving custody without them makes every next step "
            "slower.",
            "Ask the county agency, before the case closes, "
            "what extended-care, aftercare, or education help "
            "this young person can still claim — some of it "
            "ends if nobody asks.",
        ],
        "tomorrow": [
            "School or GED re-enrollment, a first job, and "
            "benefits in the young person's own name.",
            "One steady adult or mentor program to call when "
            "the plan wobbles.",
        ],
        "notes": "Program names and age limits for extended "
                 "foster care differ by state and change. Ask "
                 "the agency to say what applies to this young "
                 "person, in writing.",
    },
    "caregiver-breaking-point": {
        "group": "Children, family, and older people",
        "title": "Caregiver at the breaking point — a break and "
                 "a backup plan now",
        "who": "Aging services, hospital and clinic staff, "
               "clergy, case workers, family callers",
        "summary": "The person holding everything together is "
                   "out of sleep, out of help, and close to "
                   "collapse — or already in a hospital bed "
                   "themselves.",
        "first_types": ["caregiver_respite", "caregiving_support"],
        "backup_types": ["seniors_aging_services", "support_groups",
                         "crisis_suicide_help"],
        "tomorrow_types": ["home_health", "hospice",
                           "family_support_case_management"],
        "tonight": [
            "Ask the caregiver what breaks first: tonight's "
            "hands-on care, sleep, or their own health. If the "
            "caregiver talks about harming themselves, that is "
            "a crisis call — 988.",
            "Call respite and caregiving listings and ask what "
            "can start in days, not months: a few aide hours, "
            "an adult day program, a short facility stay. Say "
            "plainly that it is urgent.",
            "Line up the emergency backup tonight: who takes "
            "over if the caregiver is hospitalized tomorrow. "
            "Write the name down.",
        ],
        "tomorrow": [
            "A standing weekly break, a caregiver support "
            "group, and a benefits check for programs that pay "
            "for respite.",
            "If care needs have outgrown home, an honest "
            "levels-of-care conversation with the aging agency.",
        ],
        "notes": "Respite waitlists are real and some help is "
                 "private-pay. Ask what is free, what has a wait, "
                 "and what starts fastest — all three answers "
                 "matter.",
    },
    "child-with-disability": {
        "group": "Children, family, and older people",
        "title": "Child with a disability — equipment, respite, "
                 "and school help for the family",
        "who": "School staff, clinic and hospital staff, social "
               "workers, case workers, clergy",
        "summary": "The family is managing a wheelchair, a "
                   "feeding tube, a behavior plan, or all three — "
                   "and the equipment, the money, or the parents' "
                   "sleep has run out.",
        "first_types": ["disability_services",
                        "family_support_case_management"],
        "backup_types": ["caregiver_respite", "medical_care",
                         "education_ged"],
        "tomorrow_types": ["public_benefits", "legal_aid",
                           "support_groups"],
        "tonight": [
            "Broken equipment that strands a child is tonight's "
            "problem: call disability and medical listings and "
            "ask about loan closets and emergency repair before "
            "anything else.",
            "Ask the school who the special-education contact "
            "is and what evaluation or plan paperwork the "
            "family should request in writing.",
            "If the parents are missing work to provide "
            "nursing-level care, ask case management about "
            "home-health and respite hours and what waitlists "
            "to join now, not later.",
        ],
        "tomorrow": [
            "Benefits the child may qualify for in their own "
            "right, and legal aid for school-plan or benefits "
            "denials.",
            "A parent support group of families carrying the "
            "same load.",
        ],
        "notes": "Waiver and waitlist rules differ sharply by "
                 "state, and waits can be years long. Getting on "
                 "the right list early is itself the help — ask "
                 "which list, and get proof of the date.",
    },
    "child-disability-first-steps": {
        "group": "Children, family, and older people",
        "title": "A child who may have a disability — the "
                 "first steps to a free evaluation and help",
        "who": "School staff, clinic and hospital staff, "
               "social workers, case workers, clergy, child "
               "care staff",
        "summary": "A baby is not meeting milestones, or a "
                   "child is struggling and nobody has tested "
                   "anything yet. The family does not need a "
                   "diagnosis to start — the evaluation is "
                   "free, and it is the door to everything "
                   "else.",
        "first_types": ["kids_with_disabilities",
                        "disability_services"],
        "backup_types": ["family_support_case_management",
                         "medical_care"],
        "tomorrow_types": ["public_benefits", "legal_aid",
                           "support_groups"],
        "tonight": [
            "Under 3: call the early intervention program "
            "for your state — the Help for Kids with "
            "Disabilities listings carry the local office "
            "for your county. The evaluation is free, and a "
            "parent, family member, doctor, or anyone who "
            "works with the child can make the referral. "
            "You do not need a doctor's referral first.",
            "Age 3 and up: ask the child's public school "
            "for a Child Find evaluation, in writing. "
            "Schools have to find and evaluate children who "
            "may have a disability, the evaluation is free, "
            "and it covers preschoolers who are not in "
            "school yet too.",
            "While the evaluation is being set up, write "
            "down what you are seeing — what the child can "
            "and cannot do yet, and when you noticed. Dates "
            "and examples are what the evaluation team "
            "works from.",
        ],
        "tomorrow": [
            "If the child qualifies, early intervention or "
            "the school writes a plan with the family — an "
            "IFSP under 3, an IEP at school age. Ask what "
            "happens if the family disagrees with the "
            "result; there is an appeal path, and legal aid "
            "can help with it.",
            "Ask about the longer lists while you are "
            "there: Medicaid waiver programs for kids, "
            "benefits the child may qualify for, and a "
            "parent group of families on the same road. "
            "Waiver waits can be long — getting on the list "
            "early is itself the help.",
        ],
        "notes": "Program names and age cutoffs differ by "
                 "state — early intervention is birth to 3 "
                 "everywhere, but each state runs its own. "
                 "Nothing here needs a diagnosis first, and "
                 "no family has to pay for the evaluation.",
    },
    "supervised-visitation": {
        "group": "Children, family, and older people",
        "title": "Custody exchanges or visits that must be "
                 "supervised",
        "who": "Victim advocates, court and county staff, social "
               "workers, clergy, case workers",
        "summary": "A judge, a case plan, or simple safety says "
                   "a parent cannot be alone with the children — "
                   "or the two parents cannot safely meet.",
        "first_types": ["family_support_case_management",
                        "domestic_violence"],
        "backup_types": ["legal_aid", "information_referral"],
        "tomorrow_types": ["support_groups", "mental_health",
                           "childcare"],
        "tonight": [
            "If a court order names the arrangement, the order "
            "rules — this page never replaces it. Ask what the "
            "order actually requires: supervised visits, a "
            "neutral exchange place, or both.",
            "Call family-support and domestic-violence "
            "listings and ask whether they run supervised "
            "visits or exchanges, what it costs, and how long "
            "the wait is. Verified centers are scarce in many "
            "counties; ask the court or the local DV program "
            "who they use.",
            "For exchanges only, the Safe Spaces page lists "
            "police and sheriff exchange zones published by "
            "the agencies themselves — a watched parking lot "
            "is not supervision, and the page says which is "
            "which.",
        ],
        "tomorrow": [
            "Legal aid for custody and visitation questions, "
            "and counseling or groups for the children if the "
            "case plan asks for them.",
            "A written exchange routine both sides can follow "
            "without contact.",
        ],
        "notes": "Supervised visitation centers are few and "
                 "often have waits and fees. Never send a family "
                 "to an exchange or visit arrangement a court "
                 "order forbids.",
    },
    "medical-respite": {
        "group": "Health and crisis",
        "title": "Too sick for a shelter mat, too well for a "
                 "hospital bed — medical respite",
        "who": "Hospital discharge and ER staff, social "
               "workers, EMS, shelter staff",
        "summary": "Wounds to dress, a leg that must stay up, "
                   "medicine that needs a fridge — and discharge "
                   "is today.",
        "first_types": ["medical_respite", "medical_care",
                        "home_health"],
        "backup_types": ["emergency_shelter", "hospice",
                         "emergency_financial_help"],
        "tomorrow_types": ["pharmacy_prescription_help",
                           "transportation",
                           "family_support_case_management"],
        "tonight": [
            "Say the medical picture plainly on every call: "
            "wounds, oxygen, mobility, medicine storage, "
            "follow-up dates. A shelter mat is not nursing "
            "care, and a respite bed is not a hospital.",
            "Call medical and home-health listings and ask "
            "about recuperative or respite beds, who must "
            "refer, and what medical limits they take. "
            "Hospital referral is often required — ask while "
            "the patient is still admitted.",
            "If no respite exists in this county, ask the "
            "nearest larger program whether it takes referrals "
            "from here, and use the Nationwide page for "
            "national respite directories.",
        ],
        "tomorrow": [
            "Pharmacy, follow-up transport, and a case manager "
            "who owns the plan after respite ends.",
            "Benefits and ID work during the respite stay, so "
            "discharge from respite is not discharge to the "
            "street.",
        ],
        "notes": "True medical respite programs are scarce "
                 "outside larger cities, and Verified Aid does "
                 "not label a shelter a respite program unless "
                 "the listing itself says so. Call and describe "
                 "the patient.",
    },
    "naloxone-and-supplies": {
        "group": "Health and crisis",
        "title": "Someone you serve uses opioids — naloxone and "
                 "harm-reduction supplies",
        "who": "Peer specialists, outreach, EMS and fire, "
               "librarians, clergy, addiction counselors, family "
               "callers",
        "summary": "The family, the front desk, or the outreach "
                   "team wants the overdose-reversal medicine in "
                   "hand before it is needed.",
        "first_types": ["addiction_treatment",
                        "pharmacy_prescription_help"],
        "backup_types": ["support_groups", "information_referral",
                         "crisis_suicide_help"],
        "tomorrow_types": ["detox", "mental_health",
                           "recovery_housing_support"],
        "tonight": [
            "Ask addiction and pharmacy listings where naloxone "
            "is handed out free, at what hours, and whether any "
            "paperwork is asked. Health departments and many "
            "pharmacies are the usual doors — call and confirm "
            "today's stock.",
            "Ask about fentanyl test strips and sharps disposal "
            "on the same call; programs that give one often "
            "give all three.",
            "Show the family how the medicine is used and when "
            "to call 911 — the medicine starts the rescue, it "
            "does not finish it. This page is not medical "
            "advice.",
        ],
        "tomorrow": [
            "A standing supply point the person will actually "
            "visit, and treatment doors left open without "
            "pressure: detox and medication-treatment listings "
            "for when they say yes.",
            "Support groups for the family — they are carrying "
            "this too.",
        ],
        "notes": "Free naloxone programs change with funding. "
                 "Never promise a program has stock today until "
                 "the call confirms it.",
    },
    "sober-living-fees": {
        "group": "Health and crisis",
        "title": "Sober living has a bed — cannot pay the "
                 "move-in fees",
        "who": "Peer specialists, addiction counselors, reentry "
               "and probation staff, case workers, clergy",
        "summary": "The house said yes. The deposit, first "
                   "weeks, or program fee might as well be a "
                   "locked door.",
        "first_types": ["recovery_housing_support",
                        "emergency_financial_help"],
        "backup_types": ["addiction_treatment", "reentry",
                         "clothing"],
        "tomorrow_types": ["employment", "transportation",
                           "support_groups"],
        "tonight": [
            "Get the exact amount and deadline from the house "
            "in writing: deposit, first payment, and what "
            "happens to the bed if the money is late.",
            "Call recovery-housing and emergency-fund listings "
            "and ask who pays sober-living fees, what proof of "
            "treatment or discharge they need, and how fast "
            "they pay.",
            "Ask the house about a payment plan or a "
            "work-exchange start while funds process — some "
            "will hold a bed for a signed plan, some will not.",
        ],
        "tomorrow": [
            "A job or day-labor start, a ride plan for "
            "meetings and dosing, and clothes fit for work.",
            "Benefits and ID if either is the thing slowing "
            "the paycheck.",
        ],
        "notes": "Sober-living houses set their own rules and "
                 "fees, and few publish them. Ask about curfews, "
                 "medication rules, and refund policy out loud "
                 "before money changes hands.",
    },
    "glasses-and-vision": {
        "group": "Health and crisis",
        "title": "Glasses broken or lost, or eyes never "
                 "checked — cannot work, drive, or read",
        "who": "Clinic and school staff, case workers, clergy, "
               "EMS, shelter staff",
        "summary": "No glasses means no job, no driving, no "
                   "medicine labels, no school board. It looks "
                   "small until it is the whole problem.",
        "first_types": ["vision_care"],
        "backup_types": ["emergency_financial_help",
                         "medical_care", "information_referral"],
        "tomorrow_types": ["employment", "education_ged",
                           "family_support_case_management"],
        "tonight": [
            "If the vision loss is sudden, one-sided, or comes "
            "with pain or injury, that is medical — an ER or "
            "urgent clinic tonight, not a glasses program.",
            "Call vision listings and ask what an exam and "
            "basic glasses cost, what proof they need, and how "
            "long glasses take — days matter to a person "
            "starting work.",
            "Ask schools about vision help for children; a "
            "school nurse often knows the fastest local door.",
        ],
        "tomorrow": [
            "A spare-pair plan if a program covers it, and "
            "reading glasses through hygiene or clothing "
            "listings for close work.",
            "Diabetes and general eye checks through clinic "
            "listings for people whose vision is slowly "
            "worsening.",
        ],
        "notes": "Vision programs are thin in rural counties "
                 "and waits are common. Say the real timeline "
                 "out loud so the person can plan around it.",
    },
    "car-broke-job-at-risk": {
        "group": "Rides, pets, and everyday needs",
        "title": "Car broke down and the job, dialysis, or "
                 "treatment depends on it",
        "who": "Case workers, dispatch, clergy, probation and "
               "reentry staff, clinic staff",
        "summary": "In car country, a dead car is a lost job "
                   "and a missed treatment in about a week.",
        "first_types": ["car_repair", "emergency_financial_help"],
        "backup_types": ["transportation", "employment"],
        "tomorrow_types": ["budgeting_bills",
                           "family_support_case_management",
                           "legal_aid"],
        "tonight": [
            "Name what the car must do and by when: shift "
            "start, dialysis days, dosing, probation "
            "reporting. The deadline decides whether repair, a "
            "borrowed car, or rides come first.",
            "Call car-repair and emergency-fund listings and "
            "ask what they fix, what proof of work or "
            "treatment they need, and whether the car must be "
            "in the person's name. Repair programs are scarce "
            "— also ask churches and the person's own "
            "congregation.",
            "Bridge the gap tonight: line up rides for the "
            "next three work or treatment days while repair "
            "money is decided.",
        ],
        "tomorrow": [
            "Insurance, inspection, and registration gaps that "
            "will strand the car again — legal aid and budget "
            "help can see them coming.",
            "A backup ride plan that does not depend on one "
            "vehicle.",
        ],
        "notes": "Verified car-repair help is among the "
                 "thinnest listings in this directory — most "
                 "counties have none. The honest answer may be "
                 "emergency funds plus rides; say so plainly.",
    },
    "starting-a-job": {
        "group": "Home, money, and food",
        "title": "Starting a job — needs clothes, boots, "
                 "tools, or a fee paid first",
        "who": "Case workers, probation and reentry staff, "
               "workforce staff, clergy, shelter staff",
        "summary": "The job is real and the start date is set. "
                   "Steel-toe boots, a uniform, a license fee, "
                   "or a background-check fee is standing in "
                   "the door.",
        "first_types": ["clothing", "employment"],
        "backup_types": ["emergency_financial_help",
                         "job_career_prep",
                         "fair_chance_employment"],
        "tomorrow_types": ["transportation", "childcare",
                           "budgeting_bills"],
        "tonight": [
            "Get the employer's exact list: boot type, uniform "
            "pieces, tools, fees, and the deadline. Funders "
            "and clothing programs shop from a list, not a "
            "guess.",
            "Call clothing and employment listings and ask "
            "about work clothes and boot vouchers, what sizes "
            "they hold, and what proof of the job offer they "
            "need — a written offer letter is the usual key.",
            "Plan the first-weeks gap: rides and food until "
            "the first paycheck. Never send a person to a "
            "payday lender for work gear.",
        ],
        "tomorrow": [
            "Childcare that matches the shift, and a ride "
            "backup for the first two weeks.",
            "A budget for the first paycheck before it lands.",
        ],
        "notes": "Work-clothing stock runs to common sizes and "
                 "runs out. Call with sizes in hand, and never "
                 "promise a fee is covered until a funder "
                 "confirms.",
    },
    "pet-safekeeping": {
        "group": "Rides, pets, and everyday needs",
        "title": "Pet needs a safe place while its person is "
                 "in the hospital, jail, or treatment",
        "who": "Hospital and shelter staff, jail and reentry "
               "staff, victim advocates, case workers, EMS",
        "summary": "The person will not go — or cannot stay — "
                   "unless the dog or cat is safe for days or "
                   "weeks. The pet is the missing piece of the "
                   "plan.",
        "first_types": ["pet_help"],
        "backup_types": ["family_support_case_management",
                         "emergency_financial_help",
                         "information_referral"],
        "tomorrow_types": ["legal_aid", "domestic_violence",
                           "disaster_relief"],
        "tonight": [
            "Ask how long the pet needs cover — a night, a "
            "hospital stay, a treatment program — and what "
            "the animal needs: food, medicine, a vet record. "
            "Length decides foster, boarding, or a family "
            "favor.",
            "Call pet listings and ask about temporary foster "
            "and boarding for exactly this: owners in a "
            "hospital, in custody, or in treatment. Ask cost, "
            "who can visit, and what proof of ownership "
            "protects the reunion.",
            "In domestic violence, ask the hotline about the "
            "pet in the same call, and never trade a safe "
            "location for a pet's return.",
        ],
        "tomorrow": [
            "A written agreement, even a simple one: whose "
            "pet, who is keeping it, until when, who pays for "
            "food and vet care.",
            "If the stay becomes permanent, legal aid for the "
            "ownership questions nobody wants to have later.",
        ],
        "notes": "Foster space for pets is scarce and fills "
                 "fast, and boarding money runs out. Confirm "
                 "the end date out loud — temporary means "
                 "different things to a program and to an owner.",
    },
    "veteran-benefits": {
        "group": "Papers, records, and coming home",
        "title": "Veteran who needs benefits, a claim, or the "
                 "right VA door",
        "who": "Veterans officers, case workers, clergy, "
               "hospital and county staff",
        "summary": "Not a crisis and not a bed — a claim never "
                   "filed, a benefit never started, or a "
                   "discharge paper standing in the way.",
        "first_types": ["veterans_services"],
        "backup_types": ["public_benefits", "legal_aid",
                         "health_advocacy"],
        "tomorrow_types": ["family_support_case_management",
                           "employment",
                           "permanent_affordable_housing"],
        "tonight": [
            "Ask what paper exists: discharge documents, prior "
            "claims, denial letters. A county veterans "
            "officer works from paper — and can often start "
            "without all of it.",
            "Call veterans listings and ask who files claims "
            "free. Accredited service officers file free; "
            "anyone charging a veteran to file an initial "
            "claim is a warning sign.",
            "If the veteran is in crisis while you talk, that "
            "plan comes first — the Veterans Crisis Line is "
            "reached through 988.",
        ],
        "tomorrow": [
            "State and county benefits stacked on the federal "
            "ones: tax, education, and housing doors the "
            "officer can open.",
            "A records request for missing discharge or "
            "service papers, started now because it is slow.",
        ],
        "notes": "Benefit rules turn on service history this "
                 "page cannot see. Never guess at eligibility — "
                 "the service officer's answer is the answer.",
    },
    "belongings-storage": {
        "group": "Rides, pets, and everyday needs",
        "title": "Nowhere to keep belongings — papers, "
                 "medicine, and furniture while between places",
        "who": "Outreach, shelter and hospital staff, jail and "
               "reentry staff, case workers, clergy",
        "summary": "The person is going to a shelter, a "
                   "hospital, treatment, or a cell — and "
                   "everything they own is in a car, a room, or "
                   "a yard.",
        "first_types": ["storage_help",
                        "emergency_financial_help",
                        "family_support_case_management"],
        "backup_types": ["information_referral",
                         "emergency_shelter", "moving_heavy_lifting"],
        "tomorrow_types": ["furniture_household_goods",
                           "id_documents",
                           "administrative_paperwork"],
        "tonight": [
            "Save the irreplaceable first: ID and papers, "
            "medicine, phone and charger, work tools, "
            "children's school things. Furniture can be "
            "replaced; documents take months.",
            "Ask the shelter, hospital, or program directly "
            "what it can hold and for how long — some keep a "
            "locker or a closet no directory lists. Then ask "
            "case-management and church listings the same "
            "question.",
            "Be honest about the gap: dedicated storage "
            "programs are rare in most counties, and a paid "
            "storage unit usually needs ID and a first month. "
            "Emergency funds sometimes cover one month — ask.",
        ],
        "tomorrow": [
            "One named place and one named person for the "
            "belongings, written on the handout, with the "
            "date access ends.",
            "Furniture and household listings for the next "
            "home, so stored things and new things are one "
            "plan.",
        ],
        "notes": "Never promise a person's things are safe in "
                 "a place that has not agreed to hold them. If "
                 "a landlord or motel holds property after a "
                 "lockout, legal aid knows the retrieval rules "
                 "— ask before the deadline in the notice.",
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

    _rule("disaster", "flood or storm disaster", "Disaster relief",
          ["disaster_relief", "emergency_shelter"],
          ["flood-storm-disaster", "disaster-with-pets"],
          ["flood", "flooded", "tornado", "hurricane", "storm damage",
           "tree fell", "evacuated", "evacuation", "disaster"]),
    _rule("extreme-weather", "dangerous heat or cold",
          "Warm or cool safe place",
          ["warming_station", "winter_shelter", "blankets_warm_gear"],
          ["extreme-heat-cold"],
          ["heat wave", "too hot", "freezing outside", "frostbite",
           "heat stroke", "cooling center", "dangerous cold"]),
    _rule("condemned", "condemned or unlivable home", "Housing and legal help",
          ["legal_aid", "emergency_shelter"], ["condemned-home"],
          ["condemned", "unlivable", "landlord locked", "locks changed",
           "code enforcement", "no running water or heat"]),
    _rule("towed", "car towed", "Towed car help",
          ["transportation", "emergency_financial_help"],
          ["car-towed-impounded"],
          ["towed", "impounded", "impound", "car was taken"]),
    _rule("scam", "scam or account emptied", "Scam and identity help",
          ["legal_aid", "public_benefits", "food_pantry_groceries"],
          ["scam-account-emptied"],
          ["scammed", "scam", "identity theft", "account emptied",
           "benefits stolen", "card stolen", "fraud"]),
    _rule("cps", "child removed", "Family and legal help",
          ["legal_aid", "family_support_case_management"],
          ["child-removed-cps"],
          ["child taken", "kids taken", "child removed", "cps took",
           "dss took", "foster care removal"]),
    _rule("dementia", "dementia or wandering", "Aging and safety help",
          ["seniors_aging_services", "caregiver_respite"],
          ["dementia-wandering"],
          ["dementia", "alzheimers", "wandering", "wandered off",
           "found confused"]),
    _rule("elder-abuse", "elder abuse", "Elder safety help",
          ["seniors_aging_services", "legal_aid"],
          ["elder-abuse-neglect"],
          ["elder abuse", "elder neglect", "stealing from grandma",
           "exploiting", "older person abused"]),
    _rule("oxygen", "oxygen or medical power", "Medical power help",
          ["medical_care", "home_health", "power_bill_help"],
          ["oxygen-power-outage"],
          ["oxygen", "ventilator", "medical equipment power",
           "power outage oxygen", "cpap"]),
    _rule("equipment-broke", "medical equipment broke",
          "Equipment help",
          ["disability_services", "home_health"],
          ["medical-equipment-broke"],
          ["wheelchair broke", "broken wheelchair", "equipment broke",
           "walker broke", "hospital bed broke"]),
    _rule("pregnant-no-care", "pregnant with no care",
          "Pregnancy care",
          ["pregnancy_maternal", "medical_care"], ["pregnant-no-care"],
          ["pregnant no doctor", "no prenatal", "pregnant no insurance",
           "havent seen a doctor pregnant"]),
    _rule("pregnancy-loss", "miscarriage or stillbirth",
          "Pregnancy loss help",
          ["medical_care", "support_groups"], ["miscarriage-stillbirth"],
          ["miscarriage", "stillbirth", "lost the baby", "baby died"]),
    _rule("cancer", "cancer with no insurance", "Cancer and coverage help",
          ["medical_care", "public_benefits", "emergency_financial_help"],
          ["cancer-no-insurance"],
          ["cancer", "chemo", "oncology", "tumor"]),
    _rule("communication", "deaf, blind, or no English",
          "Communication help",
          ["disability_services", "immigrant_refugee_services"],
          ["deaf-blind-crisis"],
          ["deaf", "blind", "sign language", "asl", "cant hear",
           "cannot hear", "low vision"]),
    _rule("safe-haven", "surrendering a newborn",
          "Safe Haven surrender help",
          ["pregnancy_maternal", "medical_care"],
          ["safe-haven-newborn"],
          ["safe haven", "surrender a baby", "surrender baby",
           "surrender newborn", "safe surrender", "give up the baby",
           "give up my baby", "newborn surrender"]),
    _rule("bullying", "bullying or school refusal",
          "Bullying and school help",
          ["youth_services", "mental_health"],
          ["bullying-school-refusal"],
          ["bullying", "bullied", "bullies", "wont go to school",
           "refuses to go to school", "school refusal",
           "afraid to go to school", "skips school"]),
    _rule("school-supplies", "school supplies or uniform",
          "School supplies help",
          ["holiday_school_supplies", "clothing"],
          ["school-supplies"],
          ["school supplies", "school uniform", "uniform for school",
           "backpack", "bookbag", "school clothes"]),
    _rule("notary", "notary, fax, or printing",
          "Notary, fax and printing help",
          ["administrative_paperwork", "wifi_computers_charging"],
          ["notary-fax-printing"],
          ["notary", "notarize", "fax", "need to fax", "printing",
           "need to print", "make copies", "photocopies"]),
    _rule("animal-control", "animal control call",
          "Animal control help",
          ["pet_help", "information_referral"],
          ["animal-control-call"],
          ["animal control", "stray dog", "loose dog", "dog bite",
           "dog bit", "dog running loose", "dangerous dog"]),
    _rule("court-date", "court date after release",
          "Court date help",
          ["legal_aid", "transportation"],
          ["court-date-after-release"],
          ["court date", "missed court", "clerk of court",
           "bond papers", "court papers lost"]),
    _rule("lift-assist", "lift assist",
          "Lift assist help",
          ["home_health", "seniors_aging_services"],
          ["lift-assist"],
          ["lift assist", "fell and cant get up", "cant get up",
           "fell at home", "found on the floor", "help getting up"]),
    _rule("interpreter", "interpreter needed",
          "Interpreter help",
          ["audio_translation_hearing", "immigrant_refugee_services"],
          ["interpreter-needed"],
          ["interpreter", "translator", "doesnt speak english",
           "language help", "language barrier"]),
    _rule("detox-full", "detox full tonight", "Detox help",
          ["detox", "addiction_treatment", "crisis_suicide_help"],
          ["detox-no-bed-tonight"],
          ["detox full", "no detox bed", "detox said no",
           "withdrawal tonight"]),
    _rule("death", "death with no money", "Burial and grief help",
          ["burial_funeral_help", "support_groups"], ["death-no-money"],
          ["someone died", "funeral money", "burial help", "cremation",
           "cant afford a funeral", "died no money"]),
    _rule("suicide-loss", "lost someone to suicide", "Grief help",
          ["support_groups", "crisis_suicide_help"], ["suicide-loss"],
          ["suicide loss", "killed himself", "killed herself",
           "died by suicide", "lost him to suicide"]),
    _rule("missing", "missing person", "Missing person help",
          ["information_referral", "crisis_suicide_help"],
          ["missing-person"],
          ["missing person", "missing child", "missing adult",
           "cant find my", "hasnt come home", "disappeared"]),
    _rule("psychosis", "loved one psychotic", "Mental health crisis help",
          ["crisis_suicide_help", "mental_health"], ["psychosis-family"],
          ["psychosis", "psychotic", "hearing voices", "voices telling",
           "refusing treatment", "wont take medicine"]),

    _rule("after_death", "after a death", "After a death", ["after_a_death","burial_funeral_help"], ["after-a-death"], ["someone died","after a death","death certificate","funeral help","burial help","probate","grief"]),
    _rule("no_insurance", "no insurance", "No insurance help", ["no_insurance_help","medical_care"], ["no-insurance"], ["no insurance","uninsured","free clinic","sliding scale"]),
    _rule("everyday", "everyday help", "Everyday help", ["household_maintenance_chores","errands_logistics","administrative_paperwork","companionship"], ["everyday-help"], ["chores","errands","paperwork","lonely","leaky faucet","mowing"]),
    _rule("sensory", "sensory needs", "Sensory and accessibility", ["noise_crowd_buffers","audio_translation_hearing","color_visual_checks"], ["sensory-accessibility"], ["sensory","hard of hearing","colorblind","low vision","loud store"]),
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
          ["phone_internet_help", "wifi_computers_charging"],
          ["no-phone"],
          ["no phone", "phone stolen", "dead phone", "lost phone",
           "lost his phone", "lost her phone", "no internet",
           "cell phone", "needs a phone", "phone help",
           "charging", "charge his phone", "charge her phone",
           "wifi", "wi fi", "computer"]),
    _rule("clothing", "clothes needed", "Clothing",
          ["clothing", "blankets_warm_gear", "street_outreach",
           "hygiene_showers_laundry"], ["homeless-at-2am"],
          ["no clothes", "clothes", "clothing", "shoes", "coat",
           "blanket", "no blanket", "tent", "tarp", "sleeping bag",
           "staying outside", "wont go to a shelter",
           "hygiene", "clean clothes"]),
    # Dec 19, 2026 job-categories audit: words for the new plans.
    _rule("deposit", "deposit or move-in fees", "Move-in money help",
          ["rental_assistance", "emergency_financial_help"],
          ["deposit-and-fees"],
          ["security deposit", "deposit", "application fee",
           "move-in fees", "move in fees", "first month and deposit"]),
    _rule("behind-rent", "behind on rent", "Rent and mortgage help",
          ["rental_assistance", "mortgage_assistance",
           "eviction_prevention"], ["behind-on-rent"],
          ["behind on rent", "behind on my rent",
           "behind on the mortgage", "foreclosure", "rent is due",
           "cant pay rent", "cannot pay rent"]),
    _rule("appeal", "benefits denied or appeal",
          "Benefits and appeal help",
          ["public_benefits", "legal_aid"], ["benefits-denied-appeal"],
          ["denied benefits", "benefits denied", "appeal deadline",
           "overpayment", "denial letter", "fair hearing"]),
    _rule("guardianship", "guardianship or decisions",
          "Decision and guardianship help",
          ["legal_aid", "seniors_aging_services"],
          ["guardianship-and-decisions"],
          ["guardianship", "power of attorney",
           "representative payee", "cant make decisions",
           "cannot make decisions"]),
    _rule("kinship", "raising relatives' children",
          "Kinship family help",
          ["family_support_case_management", "childcare_subsidy"],
          ["kinship-caregiver"],
          ["kinship", "raising my grandkids",
           "raising her grandkids", "raising his grandkids",
           "raising their grandkids", "grandkids moved in",
           "raising my niece", "raising my nephew"]),
    _rule("aging-out", "aging out of foster care",
          "Youth aging-out help",
          ["youth_services", "transitional_housing"],
          ["aging-out-foster-care"],
          ["aging out", "aged out of foster care",
           "leaving foster care"]),
    _rule("caregiver", "caregiver needs a break",
          "Caregiver respite help",
          ["caregiver_respite", "caregiving_support"],
          ["caregiver-breaking-point"],
          ["respite", "caregiver", "taking care of my mom",
           "taking care of my dad", "taking care of my husband",
           "taking care of my wife"]),
    _rule("disabled-child", "child with a disability",
          "Disability family help",
          ["disability_services", "family_support_case_management"],
          ["child-with-disability"],
          ["disabled child", "special needs child",
           "child with a disability", "autistic child"]),
    _rule("child-first-steps", "child may have a disability",
          "First steps for a child who may have a disability",
          ["kids_with_disabilities", "disability_services"],
          ["child-disability-first-steps"],
          ["early intervention", "child find",
           "baby not meeting milestones", "toddler not talking",
           "child may have a disability",
           "developmental delay",
           "special education evaluation"]),
    _rule("visitation", "supervised visits or exchange",
          "Supervised visit help",
          ["family_support_case_management", "domestic_violence"],
          ["supervised-visitation"],
          ["supervised visit", "supervised visitation",
           "custody exchange"]),
    _rule("respite-medical", "medical respite",
          "Medical respite help", ["medical_care", "home_health"],
          ["medical-respite"],
          ["medical respite", "recuperative care"]),
    _rule("naloxone", "naloxone or overdose supplies",
          "Naloxone and supplies",
          ["addiction_treatment", "pharmacy_prescription_help"],
          ["naloxone-and-supplies"],
          ["naloxone", "narcan", "test strips"]),
    _rule("sober-living", "sober living fees", "Sober living help",
          ["recovery_housing_support", "emergency_financial_help"],
          ["sober-living-fees"],
          ["sober living", "recovery house", "halfway house"]),
    _rule("glasses", "glasses or vision", "Vision help",
          ["vision_care"], ["glasses-and-vision"],
          ["glasses", "eyeglasses", "vision test", "eye exam"]),
    _rule("car-broke", "car broke down", "Car repair help",
          ["car_repair", "emergency_financial_help"],
          ["car-broke-job-at-risk"],
          ["car broke", "car broke down", "car repair",
           "car wont start", "transmission"]),
    _rule("work-start", "starting a job", "Work-start help",
          ["clothing", "employment", "emergency_financial_help"],
          ["starting-a-job"],
          ["work boots", "starting a job", "new job starts",
           "steel toe", "uniform for work"]),
    _rule("pet-keeping", "someone to keep my pet",
          "Pet safekeeping help", ["pet_help"], ["pet-safekeeping"],
          ["keep my dog", "watch my dog", "board my dog",
           "foster my dog", "keep my cat", "someone to take my dog"]),
    _rule("va-claim", "veteran benefits or claim",
          "Veterans benefits help", ["veterans_services"],
          ["veteran-benefits"],
          ["va claim", "veterans benefits", "file a claim",
           "service officer", "discharge papers"]),
    _rule("storage", "nowhere to keep belongings",
          "Storage and belongings help",
          ["emergency_financial_help",
           "family_support_case_management"], ["belongings-storage"],
          ["storage unit", "keep my stuff", "my belongings",
           "nowhere to put my things", "furniture storage"]),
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
