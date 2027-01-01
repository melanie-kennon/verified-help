# Verified Aid — settings
# Change the brand name here and it changes everywhere in the app.
BRAND_NAME = "Verified Aid"

# The categories a resource can belong to. The short value is what
# is stored in the database; the display name is what people see.
# These exact values are part of the shared contract with the
# seed-data and checker workstreams — do not rename them.
CATEGORIES = {
    "food": "Food",
    "clothing": "Clothes",
    "shelter": "Shelter & housing",
    "domestic_violence": "Domestic violence",
    "mental_health": "Mental health",
    "addiction": "Addiction help",
    "medical": "Doctors & clinics",
    "utility_help": "Power, water & phone bills",
    "childcare": "Child care",
    "education": "School & learning",
    "legal_aid": "Legal help",
    "transport": "Rides & transport",
    "jobs": "Jobs & work",
    "financial_help": "Money help",
    "home_health": "Help at home",
    "other": "Other help",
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
    # Added Dec 30, 2026 (Melanie: home-delivered meals is
    # its own kind now, split out of hot_meals above). A meal
    # brought to the home of a person who cannot get out --
    # Meals on Wheels and the county home-delivered meal
    # programs. A soup kitchen or congregate meal site is
    # hot_meals, not this; the listing's own words must say
    # the meal is delivered to the home. Rows keep hot_meals
    # too -- this is one more door to the same places, not a
    # move.
    "home_delivered_meals": "Home-Delivered Meals",
    "food_benefits": "SNAP / WIC / Food Benefits",
    "clothing": "Clothing",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): clothes and boots/tools for a job
    # you are starting -- interview clothes, a career closet,
    # work-boot help. Not a thrift store; the place's own words
    # must say the clothes or tools are for work.
    "work_clothes_tools": "Work Clothes / Tools Help",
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
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): a real mailing address or a
    # voicemail number for a person with no home, so mail, ID
    # papers and job callbacks have somewhere to land. Only a
    # place whose own words offer mail or voicemail counts --
    # an org's own address on its page is not this.
    "mail_voicemail_help": "Mailing Address / Voicemail Help",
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
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): a refurbished computer a person
    # can actually get and keep -- not a place to use one. The
    # program's own page must say the computer goes home with
    # the person, free or cheap for people who qualify.
    "computers_to_keep": "Computers to Keep / Refurbished Computers",
    "emergency_financial_help": "Emergency Financial Help",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). The small
    # paper that solves the 2 AM problem: a motel voucher
    # for tonight, a gas voucher, a bus pass. Only a place
    # whose own words say it gives vouchers or passes --
    # cash help is the type above, not this.
    "emergency_vouchers":
        "Emergency Vouchers / Motel, Gas, Bus",
    "public_benefits": "Public Benefits",
    # Added Dec 30, 2026 (Melanie, from the what's-missing
    # audit): the free Medicare counseling programs -- NC
    # SHIIP, Virginia VICAP, Tennessee SHIP -- and the Area
    # Agencies on Aging and senior centers that run the
    # counseling locally. Medicare questions land in public
    # benefits today and get lost; this is the trained person
    # who sits with someone and walks through their Medicare
    # choices, free. The listing's own words must offer the
    # counseling, not just mention Medicare.
    "medicare_counseling": "Medicare Counseling",
    # Added Dec 30, 2026 (Melanie, from the what's-missing
    # audit): a trained navigator or certified application
    # counselor who sits with a person and enrolls them in a
    # Marketplace or Medicaid plan, free -- the NC Navigator
    # Consortium, Enroll Virginia, and health-center
    # counselors. Not care while uninsured (that is
    # no_insurance_help) and not benefits in general; the
    # listing's own words must offer the enrollment help
    # itself.
    "health_insurance_enrollment":
        "Health Insurance Enrollment Help",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). An
    # organization that receives a person's Social Security
    # or VA check and pays their rent and bills from it --
    # for people Social Security requires to have a payee,
    # seniors with dementia, adults with disabilities.
    # Budgeting classes are a different type; this is the
    # payee service itself, in the org's own words.
    "representative_payee":
        "Representative Payee / Money Management",
    # Added Dec 30, 2026 (Melanie picked it from the
    # what's-missing audit): the nonprofit credit-counseling
    # agencies -- consumer credit counseling, debt
    # management plans, a counselor who goes through a
    # person's debts and makes a plan with them. Not
    # budgeting classes (that is budgeting_bills) and not
    # for-profit credit repair; the listing's own words must
    # offer the counseling or the debt plan itself.
    "credit_counseling": "Credit Counseling",
    "veterans_services": "Veterans Services",
    "seniors_aging_services": "Seniors / Aging Services",
    "disability_services": "Disability Services",
    # Added Dec 25, 2026 (Melanie: services for children
    # with disabilities get their own category). Early
    # intervention for babies and toddlers, Child Find
    # school evaluations, waiver programs for kids, and
    # the places that help disabled children and their
    # families. Disability Services above is the all-ages
    # door; this one is just for kids, so a professional
    # helping a family can tap straight to it.
    "kids_with_disabilities": "Help for Kids with Disabilities",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Trying out and
    # borrowing disability tech -- communication devices,
    # amplified phones, adaptive computer gear -- before a
    # family has to buy it. Not medical equipment lending
    # closets (wheelchairs and shower chairs); this is the
    # state AT Act programs and device-loan libraries.
    "assistive_technology":
        "Assistive Technology Loans / Try-It Help",
    "medical_care": "Medical Care",
    "dental_care": "Dental Care",
    "vision_care": "Vision Care",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): help paying for hearing aids, and
    # the state offices that serve deaf and hard-of-hearing
    # people. The everyday "audio_translation_hearing" type is
    # about asking someone to repeat things; this one is the
    # aids and the offices themselves.
    "hearing_help": "Hearing Help / Hearing Aids",
    "pharmacy_prescription_help": "Pharmacy / Prescription Help",
    "pregnancy_maternal": "Pregnancy / Maternal Care",
    "home_health": "Home Health",
    "hospice": "Hospice",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). A cheap or free
    # room near the hospital for the family of a child,
    # spouse, or veteran admitted far from home -- Ronald
    # McDonald Houses, Fisher Houses, hospitality houses.
    "hospital_lodging": "Hospital Lodging for Families",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): free short loans of wheelchairs,
    # walkers, shower chairs and hospital beds from a lending
    # closet. A store that sells or rents equipment is not
    # this; the place's own words must say it lends.
    "medical_equipment_loans": "Medical Equipment Loans / Lending Closets",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). A bed with
    # basic medical support for a person too sick for a
    # shelter mat and too well for a hospital bed. The
    # program's own words must say respite or recuperative
    # care -- a shelter with a nurse visiting is not this.
    "medical_respite": "Medical Respite / Recuperative Care",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). HIV testing,
    # Ryan White care, medicine help, and support for people
    # living with HIV. The place's own words must offer HIV
    # testing or care -- a clinic that only mentions HIV in
    # a long list of topics is not tagged from that alone
    # unless testing or care is really offered.
    "hiv_aids_services": "HIV / AIDS Testing and Care",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Birth
    # control, reproductive-health exams, and family
    # planning clinics -- health departments and Title X
    # clinics mostly. Pregnancy care is its own type above;
    # this is the not-pregnant-yet side.
    "family_planning": "Family Planning / Birth Control Help",
    "mental_health": "Mental Health",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Treatment
    # and support for anorexia, bulimia, and binge-eating
    # disorder. Its own type because the help is specialized
    # and hard to find inside general mental health.
    "eating_disorder_help": "Eating Disorder Help",
    "crisis_suicide_help": "Crisis / Suicide Help",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). A
    # non-crisis line staffed by trained peers -- someone to
    # talk to before it becomes a crisis. Not the 988 crisis
    # line; the listing's own words must say warm line or
    # peer line, and the listing says plainly it is not a
    # crisis line.
    "peer_warmline": "Peer Warm Lines / Talk Lines, Not Crisis",
    "addiction_treatment": "Addiction Treatment",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Free quit
    # coaching and often free patches or gum -- the state
    # quitlines and the national 1-800-QUIT-NOW routing
    # number. A treatment program that only lists tobacco
    # among substances is not this; the quit help itself
    # has to be offered.
    "quit_smoking_help": "Quit Smoking / Vaping Help",
    "detox": "Detox",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Problem
    # gambling helplines, counseling, and Gamblers
    # Anonymous. The state helplines and the national
    # 1-800-GAMBLER line.
    "gambling_help": "Gambling Help",
    "recovery_housing_support": "Recovery Housing / Support",
    "domestic_violence": "Domestic Violence",
    "sexual_assault": "Sexual Assault",
    "human_trafficking": "Human Trafficking",
    "legal_aid": "Legal Aid",
    # Added Dec 30, 2026 (Melanie, from the what's-missing
    # audit): community mediation -- a free or sliding-scale
    # mediator for landlord-tenant, neighbor, roommate,
    # small-money and family disputes, before they turn into
    # an eviction or a court case. North Carolina's mediation
    # centers cover every county and never refuse anyone for
    # inability to pay. The listing's own words must offer
    # mediation itself; a lawyer who mentions mediation
    # among court options is legal aid, not this.
    "mediation": "Mediation",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): the state Safe at Home style
    # programs -- a legal substitute address so a survivor's
    # real address stays out of mail, voting, school and court
    # records. One strong row per state that really runs one.
    # Never a street address on these rows.
    "address_confidentiality": "Address Confidentiality / Safe at Home",
    "childcare": "Childcare",
    "diapers_baby_supplies": "Diapers / Baby Supplies",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). A free or
    # cheap car seat for a family that cannot buy one, and
    # fitting stations that check a seat is in right. A
    # baby cannot legally ride without one, so this is its
    # own type, not a line inside baby supplies.
    "car_seat_help": "Free Car Seats / Seat Checks",
    "education_ged": "Education / GED",
    "job_training": "Job Training",
    "employment": "Employment / Jobs",
    "transportation": "Transportation",
    "furniture_household_goods": "Furniture / Household Goods",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). A charity
    # or church pays a storage-unit fee so a person between
    # places does not lose their papers, medicine, and
    # furniture. Rare and honestly thin -- many counties
    # publish nothing, and those stay gaps, not guesses.
    "storage_help": "Storage Help / Paying for a Storage Unit",
    "hygiene_showers_laundry": "Hygiene / Showers / Laundry",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): free pads and tampons. Diaper
    # banks and pantries give these out too -- the place's own
    # words must say period supplies are handed out, not just
    # that hygiene items exist.
    "period_supplies": "Period Supplies / Pads and Tampons",
    # Added Dec 30, 2026 (Melanie picked it from the
    # what's-missing audit): a free or cheap haircut -- the
    # barber and beauty-school clinics, the salon days at
    # shelters and missions, the stylists who come to a
    # program. A job interview, a court date, the first day
    # of school: a haircut is the small thing that changes
    # how a person walks in. The listing's own words must
    # offer the cut itself; a place that only hands out
    # shampoo is hygiene, not this.
    "haircuts": "Haircuts",
    "home_repair_weatherization": "Home Repair / Weatherization",
    "car_repair": "Car Repair",
    "id_documents": "ID / Documents",
    # Added Dec 30, 2026 (Melanie, from the what's-missing
    # audit): a notary who will stamp the paper free or
    # cheap -- most often the public library. Benefits
    # appeals, housing paperwork, school forms and powers
    # of attorney all stall on one notarized signature, and
    # the library does it free. The listing's own words must
    # offer notary service; a listing that only tells people
    # to BRING a notarized paper is not this.
    "notary_help": "Notary Help",
    "tax_help": "Tax Help",
    "reentry": "Reentry After Jail or Prison",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Help for
    # kids with a parent in jail or prison, and for
    # families keeping contact -- visiting help, support
    # groups, mentoring for those kids. Thin supply and
    # honest gaps; only published programs count.
    "incarcerated_families":
        "Kids and Families of People in Jail or Prison",
    "immigrant_refugee_services": "Immigrant / Refugee Services",
    "youth_services": "Youth Services",
    # Added Dec 30, 2026 (Melanie picked it from the
    # what's-missing audit): a matched adult mentor for a
    # young person -- Big Brothers Big Sisters and the
    # school and community mentoring programs. Youth
    # services in general is the type above; this is the
    # one-on-one mentor match itself, in the listing's own
    # words.
    "youth_mentoring": "Youth Mentoring",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): help for the young person leaving
    # foster care -- housing, money, tuition, a coach. Not
    # foster-parent recruiting and not the agency's own rows;
    # the help has to be for the youth aging out.
    "leaving_foster_care": "Leaving Foster Care / Aging Out Help",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Help for
    # grandparents and other relatives suddenly raising a
    # family member's kids outside foster care -- the
    # money they are owed, legal help, support groups,
    # kinship navigators. The kinship-caregiver situation
    # sends people here.
    "kinship_care": "Kinship Care / Relatives Raising Kids",
    "family_support_case_management":
        "Family Support / Case Management",
    "disaster_relief": "Disaster Relief",
    "holiday_school_supplies": "Holiday / School Supplies",
    "pet_help": "Pet Help",
    # Added Dec 23, 2026 (Melanie picked it from the
    # missing-services list): a safe short-term foster home or
    # boarding spot for a pet while the owner is in the
    # hospital, in treatment, in shelter, or fleeing violence.
    # Thinnest supply on the site -- only a program whose own
    # page publishes fostering or boarding counts. "Pets
    # welcome" at a shelter is not this.
    "pet_fostering_boarding": "Pet Fostering / Crisis Boarding",
    # Added Dec 25, 2026 (Melanie: anything missing gets
    # added -- the full missing-category audit). Getting,
    # keeping, and getting vet care for a service dog --
    # placement organizations and help when a working dog
    # is sick. Waits are long and every listing says so
    # plainly. A pet-friendly shelter is not this.
    "service_animal_help":
        "Service Dog / Service Animal Help",
    "burial_funeral_help": "Burial / Funeral Help",
    "support_groups": "Support Groups",
    "information_referral": "Information / Referral",
    # Added Dec 10, 2026: hard-to-find help Melanie named.
    "second_chance_housing": "Second-Chance Housing",
    "grants_nonprofits_churches": "Grants for Nonprofits / Churches",
    "caregiver_respite": "Caregiver Respite",
    "expungement": "Expungement / Record Clearing",
    # Added Dec 30, 2026 (Melanie picked it from the
    # what's-missing audit): a place where a person can
    # actually do court-ordered community service hours --
    # nonprofits and agencies that take court-ordered
    # volunteers and sign off on the hours. Not volunteering
    # in general; the listing's own words must say it takes
    # people doing community service for court or probation.
    "community_service_placement":
        "Court-Ordered Community Service",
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
# Melanie's pricing:
# - Individual: $15.00/month for one approved professional
#   (set Dec 10, 2026, unchanged).
# - Whole company: one flat package price a month, based on how
#   many people are in the group — up to 10 people $99/month,
#   11 to 25 people $199/month, 26 to 50 people $349/month, and
#   over 50 people Melanie prices the group herself. Published
#   Dec 26, 2026, when Melanie dropped the old per-person
#   organization price and put the package prices on the site
#   instead: not many individuals will purchase, but whole
#   companies will. One bill for the whole group, every person
#   still gets their own login, Melanie approves every account
#   by hand, and there is no contract.
#
# The Stripe Payment Links on the site:
# - STRIPE_INDIVIDUAL_PAYMENT_LINK: $15.00/month, quantity fixed
#   at 1, verified live Dec 10, 2026.
# - STRIPE_PACKAGE_PAYMENT_LINKS: one link for each package
#   tier, made in Stripe Dec 27, 2026 — $99, $199, and $349 a
#   month. A whole company pays its tier online with the button
#   by that tier, then each person signs up, and Melanie
#   approves every account by hand and marks the group paid.
#   Over 50 people there is no link and no button: Melanie
#   prices the group herself.
# The old per-person organization Stripe link was taken off the
# website Dec 26, 2026, along with its price — nothing inside
# Stripe itself was changed. That is why the two organization
# settings below stay empty on purpose: the per-person
# organization checkout is not coming back.
# If a link is ever emptied, its button simply does not show;
# if the individual link is emptied, the pages show the price
# and honestly say online subscription setup is being updated.
# They never show a fake or old checkout button.
#
# QR codes: each image in static/ was made from its matching link
# above and decode-verified to that exact URL. A QR is shown only
# when both its payment link and QR filename are set. Never reuse
# a QR made for a different price or payment link.
INDIVIDUAL_PRICE_LABEL = "$15.00/month for one person"
PACKAGE_PRICE_LABEL = "One flat price a month for your whole company"
PACKAGE_PRICE_LINES = (
    "Up to 10 people — $99/month",
    "11 to 25 people — $199/month",
    "26 to 50 people — $349/month",
    "Over 50 people — ask Melanie for a group price",
)
# These two lists line up with PACKAGE_PRICE_LINES, line by
# line: the pay button words and the Stripe link for each tier.
# The last line of each is empty on purpose — over 50 people
# Melanie prices the group herself, so there is no button.
PACKAGE_PAY_BUTTON_LABELS = (
    "Pay $99/month",
    "Pay $199/month",
    "Pay $349/month",
    "",
)
STRIPE_PACKAGE_PAYMENT_LINKS = (
    "https://buy.stripe.com/4gMbJ06154dYfpIeAp4Ni05",
    "https://buy.stripe.com/5kQ5kC7596m6gtMdwl4Ni06",
    "https://buy.stripe.com/bJe8wO0GL11M7Xg63T4Ni07",
    "",
)
STRIPE_INDIVIDUAL_PAYMENT_LINK = (
    "https://buy.stripe.com/00w14m0GL7qaa5ofEt4Ni02")
STRIPE_ORGANIZATION_PAYMENT_LINK = ""
STRIPE_INDIVIDUAL_QR_IMAGE = "qr-subscribe-individual.png"
STRIPE_ORGANIZATION_QR_IMAGE = ""
