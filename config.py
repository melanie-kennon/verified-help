# Verified Aid — settings
# Change the brand name here and it changes everywhere in the app.
BRAND_NAME = "Verified Aid"

# The categories a resource can belong to. The short value is what
# is stored in the database; the display name is what people see.
# These exact values are part of the shared contract with the
# seed-data and checker workstreams — do not rename them.
CATEGORIES = {
    "food": "Food",
    "clothing": "Clothing",
    "shelter": "Shelter / Housing",
    "domestic_violence": "Domestic Violence Support",
    "mental_health": "Mental Health",
    "addiction": "Addiction Services",
    "medical": "Medical Care",
    "utility_help": "Utility Help",
    "childcare": "Childcare",
    "education": "Education",
    "legal_aid": "Legal Aid",
    "transport": "Transport",
    "jobs": "Employment / Jobs",
    "financial_help": "Financial Help",
    "home_health": "Home Health",
    "other": "Other",
}

# Who a resource serves. Stored in the database as a
# comma-separated list of these codes, in the `audience` field.
# "everyone" means the resource serves anyone — it matches every
# audience filter. Only tag a group the organization really
# serves; when nothing specific is stated, use "everyone".
AUDIENCES = {
    "everyone": "Everyone",
    "children": "Children & Youth",
    "adults": "Adults",
    "seniors": "Seniors / Elderly",
    "women_children": "Women & Children",
    "families": "Families",
    "veterans": "Veterans",
    "disabled": "People with Disabilities",
    "immigrants": "Immigrants",
    "home_health_patients": "Home Health Patients",
}

# Every kind of help a resource can offer, in plain language.
# This is a SECOND, finer-grained tag list on top of CATEGORIES:
# a resource keeps exactly one broad primary category (that
# contract above is unchanged — do not rename or replace it), and
# it can also carry as many of these help types as it really
# offers. One Salvation Army office can be food, clothing, rental
# assistance and power bill help at the same time, and someone
# filtering for any one of those should find it. Stored in the
# database as a comma-separated list of these codes, in the
# `help_types` field, in the order they appear here.
#
# Contract for future research waves:
# - Check EVERY help type below for the county/area being
#   researched, not just the broad categories. Melanie wants
#   veterans services, rental assistance, power bill help and
#   anything else a person can get help for to be listed and
#   findable; a type nobody looked for is a gap, not a finding.
#   When a type truly has no verified provider in an area, record
#   that gap the usual way instead of inventing a listing.
# - A seed row MAY supply `help_types` as a list of these codes
#   (or a comma-separated string of them). Supplied codes win over
#   the automatic classifier in help_types.py, so use them when
#   the source says something the description alone would not make
#   clear — and list every type the place really offers, not only
#   the primary one.
# - Nothing unverified: only tag a help type the organization's
#   own published information (or a source of the same standing
#   the rest of the row relies on) actually supports. Never tag a
#   type because a similar organization elsewhere offers it, and
#   never tag a referral line with every topic it can refer to.
# - "other_help" is for real, verified help that fits nothing else
#   here. It is not a catch-all to add alongside real types.
# - These codes are stored in the database, so do not rename them;
#   adding a genuinely new kind of help is fine, with a classifier
#   rule in help_types.py to match.
HELP_TYPES = {
    "food_pantry_groceries": "Food Pantry / Groceries",
    "hot_meals": "Meals / Hot Meals / Bag Lunches",
    "food_benefits": "SNAP / WIC / Food Benefits",
    "clothing": "Clothing",
    # Added Dec 10, 2026 (Melanie: blankets to keep warm, and
    # people who do not want shelter and stay outside). Gear a
    # place really gives out -- blankets, sleeping bags, tents,
    # tarps, coats, hats/gloves/socks, hand warmers. A donation
    # appeal or a thrift store selling coats is not this; the
    # listing's own words must say the gear is given/provided.
    "blankets_warm_gear": "Blankets / Coats / Warm Gear",
    "emergency_shelter": "Emergency Shelter",
    # Added Dec 10, 2026 (Melanie: "it is cold and getting
    # colder"). Seasonal help is its own type so it can be found
    # fast and labeled honestly: season dates, temperature rule,
    # and whether this season is confirmed live on the listing
    # (see indepth.py). A last-season listing is never shown as
    # current.
    "winter_shelter": "Winter / Cold-Weather Shelter",
    "warming_station": "Warming Station / Center",
    # Street / homeless outreach teams: help that comes to the
    # person outside, no shelter stay required. Its own type so
    # a referral-only team is never tagged as giving out gear,
    # and a person who will not go to a shelter is not only
    # offered shelter.
    "street_outreach": "Street Outreach / Outreach Teams",
    "transitional_housing": "Transitional Housing",
    "permanent_affordable_housing": "Permanent / Affordable Housing",
    "rental_assistance": "Rental Assistance",
    "mortgage_assistance": "Mortgage Assistance",
    "eviction_prevention": "Eviction Prevention",
    "power_bill_help": "Power Bill Help",
    "gas_heating_cooling_help": "Gas / Heating / Cooling Help",
    "water_sewer_bill_help": "Water / Sewer Bill Help",
    "phone_internet_help": "Phone / Internet Help",
    # A place to get online or charge a device, as opposed to
    # help paying a phone/internet bill above. Only explicit
    # WiFi, public-computer, or charging words in the listing
    # earn this tag: most libraries publish WiFi/computers and
    # publish nothing about charging outlets, so the listing's
    # own words -- never this umbrella label -- say which of
    # the three a place really has.
    "wifi_computers_charging": "WiFi / Computers / Charging",
    "emergency_financial_help": "Emergency Financial Help",
    "public_benefits": "Public Benefits",
    "veterans_services": "Veterans Services",
    "seniors_aging_services": "Seniors / Aging Services",
    "disability_services": "Disability Services",
    "medical_care": "Medical Care",
    "dental_care": "Dental Care",
    "vision_care": "Vision Care",
    "pharmacy_prescription_help": "Pharmacy / Prescription Help",
    "pregnancy_maternal": "Pregnancy / Maternal Care",
    "home_health": "Home Health",
    "hospice": "Hospice",
    "mental_health": "Mental Health",
    "crisis_suicide_help": "Crisis / Suicide Help",
    "addiction_treatment": "Addiction Treatment",
    "detox": "Detox",
    "recovery_housing_support": "Recovery Housing / Support",
    "domestic_violence": "Domestic Violence",
    "sexual_assault": "Sexual Assault",
    "human_trafficking": "Human Trafficking",
    "legal_aid": "Legal Aid",
    "childcare": "Childcare",
    "diapers_baby_supplies": "Diapers / Baby Supplies",
    "education_ged": "Education / GED",
    "job_training": "Job Training",
    "employment": "Employment / Jobs",
    "transportation": "Transportation",
    "furniture_household_goods": "Furniture / Household Goods",
    "hygiene_showers_laundry": "Hygiene / Showers / Laundry",
    "home_repair_weatherization": "Home Repair / Weatherization",
    "car_repair": "Car Repair",
    "id_documents": "ID / Documents",
    "tax_help": "Tax Help",
    "reentry": "Reentry After Jail or Prison",
    "immigrant_refugee_services": "Immigrant / Refugee Services",
    "youth_services": "Youth Services",
    "family_support_case_management":
        "Family Support / Case Management",
    "disaster_relief": "Disaster Relief",
    "holiday_school_supplies": "Holiday / School Supplies",
    "pet_help": "Pet Help",
    "burial_funeral_help": "Burial / Funeral Help",
    "support_groups": "Support Groups",
    "information_referral": "Information / Referral",
    # Added Dec 10, 2026: hard-to-find help Melanie named.
    "second_chance_housing": "Second-Chance Housing",
    "grants_nonprofits_churches": "Grants for Nonprofits / Churches",
    "caregiver_respite": "Caregiver Respite",
    "expungement": "Expungement / Record Clearing",
    "childcare_subsidy": "Childcare Subsidy",
    "fair_chance_employment": "Fair-Chance Employment",
    # Everyday help, after a death, no insurance, sensory needs
    # (Melanie, Dec 11, 2026). Transportation above is hers too.
    # Free/low-cost nonprofit, government, library, church or
    # volunteer help only; never commercial paid placement.
    "household_maintenance_chores": "Household Maintenance / Chores",
    "errands_logistics": "Errands and Logistics",
    "moving_heavy_lifting": "Moving and Heavy Lifting",
    "caregiving_support": "Caregiving Support",
    "device_troubleshooting": "Device Troubleshooting",
    "online_navigation_scams": "Online Navigation / Scam Help",
    "administrative_paperwork": "Administrative Tasks / Paperwork",
    "job_career_prep": "Job and Career Prep",
    "budgeting_bills": "Budgeting and Bills",
    "meal_prep_nutrition": "Meal Prep and Nutrition",
    "health_advocacy": "Health Advocacy",
    "major_life_changes": "Major Life Changes",
    "companionship": "Companionship",
    "accountability_motivation": "Accountability and Motivation",
    "decision_making_support": "Decision Making Support",
    "after_a_death": "After a Death",
    "no_insurance_help": "No Insurance Help",
    "noise_crowd_buffers": "Noise and Crowd Buffers",
    "physical_stability_escort": "Physical Stability / Escort",
    "audio_translation_hearing": "Audio Translation / Hearing Help",
    "color_visual_checks": "Color and Visual Checks",
    "other_help": "Other Help",
}

# Melanie's everyday headings, for grouped dropdowns/pages.
EVERYDAY_HELP_GROUPS = {
    "Home and everyday tasks": ["household_maintenance_chores","errands_logistics","transportation","moving_heavy_lifting","caregiving_support"],
    "Technology and paperwork": ["device_troubleshooting","online_navigation_scams","administrative_paperwork","job_career_prep"],
    "Health, finances, and life transitions": ["budgeting_bills","meal_prep_nutrition","health_advocacy","major_life_changes","after_a_death","no_insurance_help"],
    "Social and emotional support": ["companionship","accountability_motivation","decision_making_support"],
    "Sensory and accessibility needs": ["noise_crowd_buffers","physical_stability_escort","audio_translation_hearing","color_visual_checks"],
}

# US state names, for the browse-by-state pages.
STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut",
    "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida",
    "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky",
    "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire",
    "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
    "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
    "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
    "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming",
}

# ---------------------------------------------------------------------------
# Paid access — Verified Aid is a paid product
# ---------------------------------------------------------------------------
# Only a professional account Melanie has approved AND marked paid
# can see the directory. There is no free access.
#
# Melanie's pricing, set Dec 10, 2026:
# - Individual: $15.00/month for one approved professional.
# - Organization: $12.00 per person/month when 2 or more people
#   will use Verified Aid. The total is based on the number of
#   people using it (for example, 10 people = $120/month).
# Big organizations, whole departments, whole businesses, and major
# government agencies can ask Melanie about one monthly package deal.
# There is no set package price — she works it out with them.
#
# Two separate Stripe Payment Links, verified live Dec 10, 2026:
# - STRIPE_INDIVIDUAL_PAYMENT_LINK: $15.00/month, quantity fixed
#   at 1.
# - STRIPE_ORGANIZATION_PAYMENT_LINK: $12.00 per person/month,
#   starts at 2 people, adjustable quantity (minimum 2, maximum
#   500), and asks for the organization name.
# If a link is ever emptied, the pages show the price and honestly
# say online subscription setup is being updated; they never show
# a fake or old checkout button.
#
# QR codes: each image in static/ was made from its matching link
# above and decode-verified to that exact URL. A QR is shown only
# when both its payment link and QR filename are set. Never reuse
# a QR made for a different price or payment link.
INDIVIDUAL_PRICE_LABEL = "$15.00/month for one person"
ORGANIZATION_PRICE_LABEL = (
    "$12.00 per person/month for organizations with 2 or more people")
STRIPE_INDIVIDUAL_PAYMENT_LINK = (
    "https://buy.stripe.com/00w14m0GL7qaa5ofEt4Ni02")
STRIPE_ORGANIZATION_PAYMENT_LINK = (
    "https://buy.stripe.com/fZucN42OT5i24L44ZP4Ni03")
STRIPE_INDIVIDUAL_QR_IMAGE = "qr-subscribe-individual.png"
STRIPE_ORGANIZATION_QR_IMAGE = "qr-subscribe-organization.png"
