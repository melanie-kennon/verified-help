"""Nationwide help -- works no matter what state you're in.

A small curated page of national programs, hotlines, and
finders that serve people anywhere in the United States, for the
client who has no insurance, no local listing, or is passing
through or moving between states.  Every entry was checked on
its official site on the date in ``CHECKED`` (see ``source`` on
each entry): name, what it does, phone, and official link.
Nothing is copied from any other directory's list or words.

Rules that shaped this data:
- National reach must be real and published.  Where a program's
  own pages state its reach, ``acceptance`` says so in plain
  words ("Works from any state", "Finder works for any ZIP").
  Where a detail is not published -- a local office's rules, a
  drug program's income limits -- the entry does not guess:
  ``ask`` carries the honest "call to ask" note.
- No street addresses at all, and no local domestic-violence
  shelter information: the national hotline only.
- This is a resource page, not listings: it does not change the
  directory's listing, help-type, or situation counts.
- Below the national entries sits a short STATE_ROUTES list:
  good tools other groups run, one state each, for two jobs
  this directory does not do itself -- comparing addiction
  treatment programs, and screening a person for benefits.
  Verified Aid did not build them and does not check their
  listings; each entry names the group that runs it, in plain
  words, so nobody mistakes them for Verified Aid's own work.
"""

CHECKED = "2026-12-19"

GROUPS = [
    ("start", "Start here — any need, any state",
     "One door that works for almost anything, from any phone "
     "in the country."),
    ("health", "No insurance, care, and medicine",
     "Care and medicine help that does not depend on the state "
     "or county a person lives in."),
    ("mental", "Mental health and addiction",
     "Crisis lines and treatment finders that answer from any "
     "state, day or night."),
    ("safety", "Safety — violence, abuse, and trafficking",
     "National hotlines only. No local shelter addresses are "
     "ever listed here or anywhere in Verified Aid."),
    ("food", "Food",
     "A finder that works for any ZIP code in the country."),
    ("housing", "Housing, shelter, and disasters",
     "Most shelter is local, and the directory search by ZIP "
     "is the first stop. These national doors help when local "
     "help does not fit, or after a disaster."),
    ("money", "Money and benefits",
     "Benefit checkers people miss because nobody told them. "
     "They screen and point — each program still decides."),
    ("veterans", "Veterans",
     "Crisis help that does not require VA enrollment."),
    ("kids", "Kids, teens, and families",
     "Lines for young people and for anyone worried about a "
     "child, from any state."),
    ("seniors", "Older adults and caregivers",
     "The national front door to local aging help, wherever "
     "the older person lives."),
]

ENTRIES = [
    # --- Start here -------------------------------------------------
    {
        "name": "211",
        "group": "start",
        "what": "Free, confidential local help for almost any "
                "need — food, housing, bills, health, crisis. "
                "Trained specialists answer, in 180+ languages.",
        "who": "Anyone, about themselves or someone else.",
        "phone": "211",
        "extra": "You can also search by ZIP at 211.org.",
        "url": "https://www.211.org",
        "acceptance": "Works from any state — dialing 211 "
                      "connects you to the 211 where you are.",
        "ask": "211 reaches about 99% of the U.S. In the few "
               "places it does not reach, 211.org finds the "
               "local number to call instead.",
        "source": "211.org and United Way Worldwide, checked "
                  "Dec 19, 2026",
    },
    # --- Health -----------------------------------------------------
    {
        "name": "HRSA Find a Health Center",
        "group": "health",
        "what": "Federally funded community health centers. By "
                "federal rule they see everyone, with or without "
                "insurance, and fees slide by income and family "
                "size — at or below the poverty line a visit "
                "costs little or nothing, and no patient may be "
                "denied care for being unable to pay.",
        "who": "Anyone who needs a doctor, dentist, or clinic "
               "and has no insurance or cannot afford care.",
        "phone": "",
        "extra": "",
        "url": "https://findahealthcenter.hrsa.gov",
        "acceptance": "Finder works for any ZIP in the country.",
        "ask": "Call the center to ask about new patients, "
               "hours, and what proof of income it wants for "
               "the sliding fee.",
        "source": "HRSA (findahealthcenter.hrsa.gov), checked "
                  "Dec 19, 2026",
    },
    {
        "name": "NeedyMeds",
        "group": "health",
        "what": "Free nonprofit database of drug-company patient "
                "assistance programs, coupons, and free or "
                "low-cost clinics, plus a free drug discount "
                "card. Search by drug name.",
        "who": "Anyone who cannot afford a prescription, with "
               "or without insurance.",
        "phone": "1-800-503-6897",
        "extra": "",
        "url": "https://needymeds.org",
        "acceptance": "Works from any state — online and by "
                      "phone.",
        "ask": "Each drug program sets its own income rules — "
               "the listing for the drug says what they are.",
        "source": "NeedyMeds (needymeds.org), checked "
                  "Dec 19, 2026",
    },
    {
        "name": "RxAssist",
        "group": "health",
        "what": "Directory of free and low-cost medicine "
                "programs run by drug makers (patient "
                "assistance programs), with application details.",
        "who": "Patients, and the professionals helping them "
               "apply.",
        "phone": "",
        "extra": "",
        "url": "https://rxassist.org",
        "acceptance": "Works from any state — online.",
        "ask": "Each maker's program sets its own rules and "
               "forms — the program page says what they are.",
        "source": "RxAssist (rxassist.org), checked Dec 19, 2026",
    },
    {
        "name": "Poison Help",
        "group": "health",
        "what": "Free, confidential expert help for a possible "
                "poisoning — a swallowed medicine, chemical, or "
                "bite — 24/7. The online tool at poison.org "
                "answers the same way for people who cannot "
                "call.",
        "who": "Anyone, for a child, an adult, or themselves.",
        "phone": "1-800-222-1222",
        "extra": "",
        "url": "https://www.poison.org",
        "acceptance": "Works from any state — the number routes "
                      "to the poison center for your area.",
        "ask": "",
        "source": "Poison Control (poison.org) and MedlinePlus, "
                  "checked Dec 19, 2026",
    },
    # --- Mental health and addiction --------------------------------
    {
        "name": "988 Suicide & Crisis Lifeline",
        "group": "mental",
        "what": "Free, confidential crisis support for suicidal, "
                "mental health, and substance-use crises, 24/7. "
                "Call, text, or chat with a trained counselor.",
        "who": "Anyone in crisis, or worried about someone else.",
        "phone": "Call or text 988",
        "extra": "Spanish: call 988 and press 2, or text AYUDA "
                 "to 988. Chat at 988lifeline.org.",
        "url": "https://988lifeline.org",
        "acceptance": "Works from any state, 24/7.",
        "ask": "",
        "source": "FCC and the 988 Lifeline, checked Dec 19, 2026",
    },
    {
        "name": "Crisis Text Line",
        "group": "mental",
        "what": "Crisis support by text with a live, trained "
                "volunteer counselor, 24/7 — for any crisis, "
                "not only suicide.",
        "who": "Anyone who would rather text than talk.",
        "phone": "Text HOME to 741741",
        "extra": "Free on the big phone carriers. Also on web "
                 "chat and WhatsApp through crisistextline.org.",
        "url": "https://www.crisistextline.org",
        "acceptance": "Works from any state, 24/7.",
        "ask": "",
        "source": "Crisis Text Line (crisistextline.org), "
                  "checked Dec 19, 2026",
    },
    {
        "name": "SAMHSA National Helpline",
        "group": "mental",
        "what": "Free, confidential treatment referral and "
                "information service for mental health and "
                "substance use, 24/7, in English and Spanish. "
                "It gives referrals — it does not provide "
                "counseling; for a crisis, call 988.",
        "who": "People seeking treatment, and their families.",
        "phone": "1-800-662-4357",
        "extra": "TTY 1-800-487-4889. Or text your ZIP code to "
                 "435748 (HELP4U) for help near you.",
        "url": "https://www.samhsa.gov/find-help/helplines/"
               "national-helpline",
        "acceptance": "Works from any state, 24/7.",
        "ask": "",
        "source": "SAMHSA (samhsa.gov), checked Dec 19, 2026",
    },
    {
        "name": "FindTreatment.gov",
        "group": "mental",
        "what": "The federal search for substance-use and "
                "mental-health treatment facilities. Confidential "
                "and anonymous; filter by the kind of care and "
                "the payment a program takes.",
        "who": "Anyone looking for a treatment program, in any "
               "state.",
        "phone": "",
        "extra": "",
        "url": "https://findtreatment.gov",
        "acceptance": "Search works for any ZIP in the U.S. and "
                      "its territories.",
        "ask": "Call the program to confirm services, cost, and "
               "openings — the finder lists programs, it does "
               "not rank them.",
        "source": "SAMHSA FindTreatment.gov, checked Dec 19, 2026",
    },
    {
        "name": "Disaster Distress Helpline",
        "group": "mental",
        "what": "Crisis counseling for emotional distress tied "
                "to a disaster — a storm, flood, fire, or other "
                "traumatic event — 24/7, in 100+ languages.",
        "who": "Survivors, loved ones, first responders, and "
               "relief workers.",
        "phone": "Call or text 1-800-985-5990",
        "extra": "Spanish: call and press 2.",
        "url": "https://www.samhsa.gov/find-help/helplines/"
               "disaster-distress-helpline",
        "acceptance": "Works from any state and U.S. territory, "
                      "24/7.",
        "ask": "",
        "source": "SAMHSA (samhsa.gov), checked Dec 19, 2026",
    },
    # --- Safety -------------------------------------------------------
    {
        "name": "National Domestic Violence Hotline",
        "group": "safety",
        "what": "Free, confidential support, safety planning, "
                "and connections to local shelter and legal help, "
                "24/7, in 200+ languages.",
        "who": "Anyone affected by relationship abuse — and "
               "people worried about someone.",
        "phone": "1-800-799-7233",
        "extra": "TTY 1-800-787-3224. Text START to 88788. "
                 "Chat at thehotline.org.",
        "url": "https://www.thehotline.org",
        "acceptance": "Works from any state, 24/7.",
        "ask": "The Hotline connects people to local help; it "
               "does not itself give out cash, hotel, or ride "
               "vouchers.",
        "source": "The Hotline (thehotline.org), checked "
                  "Dec 19, 2026",
    },
    {
        "name": "RAINN National Sexual Assault Hotline",
        "group": "safety",
        "what": "Free, confidential support after sexual assault, "
                "24/7, in English and Spanish. It can also "
                "connect a caller to the local sexual-assault "
                "service provider.",
        "who": "Survivors, and the people who care about them.",
        "phone": "1-800-656-4673",
        "extra": "Text HOPE to 64673. Chat at rainn.org/hotline.",
        "url": "https://rainn.org",
        "acceptance": "Works from any state, 24/7.",
        "ask": "",
        "source": "RAINN (rainn.org), checked Dec 19, 2026",
    },
    {
        "name": "National Human Trafficking Hotline",
        "group": "safety",
        "what": "Reports of possible trafficking, safety "
                "planning, and connections to local "
                "anti-trafficking services, 24/7, in 200+ "
                "languages. It is not law enforcement or "
                "immigration, and reports can stay anonymous.",
        "who": "Survivors, and anyone who suspects trafficking.",
        "phone": "1-888-373-7888",
        "extra": "Text BEFREE to 233733. TTY: dial 711.",
        "url": "https://humantraffickinghotline.org",
        "acceptance": "Works from anywhere in the U.S. and its "
                      "territories, 24/7.",
        "ask": "",
        "source": "National Human Trafficking Hotline and the "
                  "U.S. Department of Labor, checked Dec 19, 2026",
    },
    # --- Food ---------------------------------------------------------
    {
        "name": "Feeding America — Find Your Local Food Bank",
        "group": "food",
        "what": "Enter any ZIP code to find the food bank for "
                "that area, and from there its food pantries and "
                "meal programs, with hours and services.",
        "who": "Anyone who needs food, in any state.",
        "phone": "",
        "extra": "",
        "url": "https://www.feedingamerica.org/"
               "find-your-local-foodbank",
        "acceptance": "Finder works for any ZIP in the country.",
        "ask": "Call the pantry before going — hours and what "
               "to bring change.",
        "source": "Feeding America (feedingamerica.org), "
                  "checked Dec 19, 2026",
    },
    # --- Housing, shelter, disasters ----------------------------------
    {
        "name": "The Salvation Army",
        "group": "housing",
        "what": "Local corps in towns across the country offer "
                "food, shelter, and help with bills in many "
                "places. Search by ZIP on their site for the "
                "nearest corps.",
        "who": "Anyone — help is given without a faith test.",
        "phone": "",
        "extra": "",
        "url": "https://www.salvationarmyusa.org",
        "acceptance": "Locations in every state — the site "
                      "search works for any ZIP.",
        "ask": "What each corps offers differs, and funds run "
               "out — call to ask before sending someone.",
        "source": "The Salvation Army (salvationarmyusa.org), "
                  "checked Dec 19, 2026",
    },
    {
        "name": "Catholic Charities USA — Agency Locator",
        "group": "housing",
        "what": "The locator finds the nearest of 170 Catholic "
                "Charities agencies, which help with rent and "
                "utility bills, food, shelter, and more.",
        "who": "All people in need, of every faith and none.",
        "phone": "",
        "extra": "",
        "url": "https://www.catholiccharitiesusa.org/about-us/"
               "find-a-local-agency",
        "acceptance": "Agencies across the country — the "
                      "locator works for any city or ZIP.",
        "ask": "The national office gives no direct help; the "
               "local agency decides under its own rules — call "
               "to ask.",
        "source": "Catholic Charities USA "
                  "(catholiccharitiesusa.org), checked Dec 19, 2026",
    },
    {
        "name": "FEMA Disaster Assistance",
        "group": "housing",
        "what": "Federal help with disaster damage — repairs, "
                "temporary housing, and other disaster needs — "
                "after a presidential disaster declaration for "
                "the county.",
        "who": "Homeowners and renters in a declared disaster "
               "county.",
        "phone": "1-800-621-3362",
        "extra": "Apply online at disasterassistance.gov, in "
                 "the FEMA app, by phone, or at a Disaster "
                 "Recovery Center.",
        "url": "https://www.disasterassistance.gov",
        "acceptance": "Federal — works in any state once a "
                      "disaster is declared there.",
        "ask": "Only after a declaration, and usually within "
               "60 days of it. File the insurance claim first — "
               "FEMA does not replace insurance.",
        "source": "FEMA and USAGov, checked Dec 19, 2026",
    },
    # --- Money and benefits -------------------------------------------
    {
        "name": "USAGov Benefit Finder",
        "group": "money",
        "what": "The federal government's benefit screener: "
                "answer plain questions and get a list of "
                "benefits you may qualify for and how to apply. "
                "It estimates — it does not approve anyone.",
        "who": "Anyone, in any state.",
        "phone": "",
        "extra": "This replaced Benefits.gov, which was retired "
                 "in September 2024 — update old bookmarks.",
        "url": "https://www.usa.gov/benefit-finder",
        "acceptance": "Works for any state — online.",
        "ask": "",
        "source": "USAGov and the U.S. Department of Labor, "
                  "checked Dec 19, 2026",
    },
    {
        "name": "BenefitsCheckUp (National Council on Aging)",
        "group": "money",
        "what": "A free, confidential check of about 2,000 "
                "benefit programs that can help pay for food, "
                "medicine, utilities, and health care. No "
                "registration and no Social Security number "
                "needed to see matches.",
        "who": "Made for older adults and people with "
               "disabilities; anyone can run the check.",
        "phone": "1-800-794-6559",
        "extra": "The help line answers Monday–Friday, "
                 "8 a.m.–7 p.m. Eastern.",
        "url": "https://benefitscheckup.org",
        "acceptance": "Works for any state — online or by phone.",
        "ask": "It screens and points — it does not enroll. "
               "Each program still decides.",
        "source": "National Council on Aging (ncoa.org) and "
                  "the Congressional Research Service, checked "
                  "Dec 19, 2026",
    },
    # --- Veterans -------------------------------------------------------
    {
        "name": "Veterans Crisis Line",
        "group": "veterans",
        "what": "Free, confidential crisis support from VA "
                "responders, 24/7 — and the veteran does NOT "
                "have to be enrolled in VA health care or VA "
                "benefits to use it.",
        "who": "Veterans, service members, National Guard and "
               "Reserve, and the people who support them.",
        "phone": "Dial 988, then press 1",
        "extra": "Text 838255. Chat at veteranscrisisline.net.",
        "url": "https://www.veteranscrisisline.net",
        "acceptance": "Works from any state, 24/7.",
        "ask": "",
        "source": "U.S. Department of Veterans Affairs and "
                  "Military OneSource, checked Dec 19, 2026",
    },
    # --- Kids, teens, families ------------------------------------------
    {
        "name": "National Runaway Safeline",
        "group": "kids",
        "what": "Crisis help, listening, and referrals to local "
                "shelter, food, and counseling for runaway, "
                "homeless, and at-risk youth, 24/7. Free and "
                "confidential.",
        "who": "Youth up to age 24, and their families.",
        "phone": "1-800-786-2929",
        "extra": "Ask about Home Free: a free Greyhound bus "
                 "ticket home, or to a safe place, for youth "
                 "ages 12–21 who qualify.",
        "url": "https://www.1800runaway.org",
        "acceptance": "Works from any state and U.S. territory, "
                      "24/7.",
        "ask": "",
        "source": "National Runaway Safeline (1800runaway.org), "
                  "checked Dec 19, 2026",
    },
    {
        "name": "Childhelp National Child Abuse Hotline",
        "group": "kids",
        "what": "Professional crisis counselors for child abuse "
                "and neglect — crisis help, information, and "
                "referrals — 24/7, in 170+ languages. All calls, "
                "texts, and chats are confidential.",
        "who": "Children, parents, and anyone worried about a "
               "child.",
        "phone": "Call or text 1-800-422-4453",
        "extra": "Chat at childhelphotline.org.",
        "url": "https://www.childhelp.org",
        "acceptance": "Works across the U.S., its territories, "
                      "and Canada, 24/7.",
        "ask": "",
        "source": "Childhelp (childhelp.org), checked "
                  "Dec 19, 2026",
    },
    # --- Older adults -----------------------------------------------------
    {
        "name": "Eldercare Locator",
        "group": "seniors",
        "what": "The federal front door to local aging help: it "
                "connects an older person to their Area Agency "
                "on Aging — meals, rides, in-home help, and help "
                "paying for care.",
        "who": "Older adults, people with disabilities, "
               "families, and caregivers.",
        "phone": "Call or text 1-800-677-1116",
        "extra": "",
        "url": "https://eldercare.acl.gov",
        "acceptance": "Works from any state.",
        "ask": "Specialists answer Monday–Friday, 8 a.m.–"
               "9 p.m. Eastern. The website search works any "
               "time.",
        "source": "U.S. Administration for Community Living "
                  "(acl.gov), checked Dec 19, 2026",
    },
]


# --- One state each: tools run by other groups ------------------
# Two jobs this directory does not do itself.  Other groups built
# good tools for them, and the honest thing is to point at those
# tools -- not to copy their listings or act like we checked them.
STATE_ROUTES_HEADING = (
    "One state each — tools run by other groups",
    "Two jobs this directory does not do itself: comparing "
    "addiction treatment programs, and screening a person for "
    "benefits. Other groups built good tools for those jobs. "
    "Treatment Atlas covers Virginia, North Carolina, "
    "Pennsylvania, and West Virginia for treatment. "
    "MyFriendBen-NC covers North Carolina for "
    "benefits. Verified Aid did not build them and does not "
    "check their listings — each group keeps its own tool. "
    "Each entry names its source and the date it was checked.")

STATE_ROUTES = [
    {
        "name": "Treatment Atlas",
        "state": "Virginia",
        "what": "A free, confidential finder for addiction "
                "treatment in Virginia. Put in a place, then "
                "compare programs side by side: the care they "
                "offer, the insurance they take, whether they "
                "offer medicines for opioid use disorder, the "
                "people they are set up to serve, and help "
                "with rides. It lists every site licensed to "
                "give addiction treatment in Virginia.",
        "who": "Anyone looking for addiction treatment in "
               "Virginia — the person, their family, or the "
               "professional helping them.",
        "phone": "",
        "extra": "Run by Shatterproof, a national nonprofit, "
                 "with the Virginia Department of Social "
                 "Services and 211 Virginia. In Virginia you "
                 "can also dial 211 and ask a specialist to "
                 "search it with you.",
        "url": "https://treatmentatlas.org",
        "acceptance": "Virginia only — licensed addiction "
                      "treatment sites across Virginia.",
        "ask": "Call the program to ask about openings, cost, "
               "and what to bring.",
        "source": "Shatterproof (shatterproof.org) and "
                  "Treatment Atlas (treatmentatlas.org), "
                  "checked Dec 21, 2026",
    },
    {
        "name": "Treatment Atlas",
        "state": "North Carolina",
        "what": "A free, confidential finder for addiction "
                "treatment in North Carolina. Put in a place, "
                "then compare programs side by side: the care "
                "they offer, the insurance they take, whether "
                "they offer medicines for opioid use disorder, "
                "the people they are set up to serve, and help "
                "with rides. It lists every site licensed to "
                "give addiction treatment in North Carolina.",
        "who": "Anyone looking for addiction treatment in "
               "North Carolina — the person, their family, or "
               "the professional helping them.",
        "phone": "",
        "extra": "Run by Shatterproof, a national nonprofit. "
                 "It takes no money from treatment sites, and "
                 "a person can search it free, with no login "
                 "and no name given.",
        "url": "https://treatmentatlas.org",
        "acceptance": "North Carolina only — licensed "
                      "addiction treatment sites across "
                      "North Carolina.",
        "ask": "Call the program to ask about openings, cost, "
               "and what to bring.",
        "source": "Treatment Atlas (treatmentatlas.org), "
                  "checked Dec 22, 2026",
    },
    {
        "name": "Treatment Atlas",
        "state": "Pennsylvania",
        "what": "A free, confidential finder for addiction "
                "treatment in Pennsylvania. Put in a place, "
                "then compare programs side by side: the care "
                "they offer, the insurance they take, whether "
                "they offer medicines for opioid use disorder, "
                "the people they are set up to serve, and help "
                "with rides. It lists every site licensed to "
                "give addiction treatment in Pennsylvania.",
        "who": "Anyone looking for addiction treatment in "
               "Pennsylvania — the person, their family, or "
               "the professional helping them.",
        "phone": "",
        "extra": "Run by Shatterproof, a national nonprofit. "
                 "It takes no money from treatment sites, and "
                 "a person can search it free, with no login "
                 "and no name given.",
        "url": "https://treatmentatlas.org",
        "acceptance": "Pennsylvania only — licensed "
                      "addiction treatment sites across "
                      "Pennsylvania.",
        "ask": "Call the program to ask about openings, cost, "
               "and what to bring.",
        "source": "Treatment Atlas (treatmentatlas.org), "
                  "checked Dec 23, 2026",
    },
    {
        "name": "Treatment Atlas",
        "state": "West Virginia",
        "what": "A free, confidential finder for addiction "
                "treatment in West Virginia. Put in a place, "
                "then compare programs side by side: the care "
                "they offer, the insurance they take, whether "
                "they offer medicines for opioid use disorder, "
                "the people they are set up to serve, and help "
                "with rides. It lists every site licensed to "
                "give addiction treatment in West Virginia.",
        "who": "Anyone looking for addiction treatment in "
               "West Virginia — the person, their family, or "
               "the professional helping them.",
        "phone": "",
        "extra": "Run by Shatterproof, a national nonprofit. "
                 "It takes no money from treatment sites, and "
                 "a person can search it free, with no login "
                 "and no name given.",
        "url": "https://treatmentatlas.org",
        "acceptance": "West Virginia only — licensed "
                      "addiction treatment sites across "
                      "West Virginia.",
        "ask": "Call the program to ask about openings, cost, "
               "and what to bring.",
        "source": "Treatment Atlas (treatmentatlas.org), "
                  "checked Dec 23, 2026",
    },
    {
        "name": "MyFriendBen-NC",
        "state": "North Carolina",
        "what": "A free screener for North Carolina benefits. "
                "In about six minutes of plain questions, it "
                "checks a person against 18+ benefits, tax "
                "credits, and nonprofit programs — food help, "
                "health insurance, child care help, and more — "
                "and shows what they likely qualify for, about "
                "what each is worth, and how to apply. It asks "
                "for no name and no Social Security number, "
                "and a person can stay anonymous.",
        "who": "Anyone in North Carolina who wants to know "
               "what benefits they may qualify for — and the "
               "professionals helping them.",
        "phone": "",
        "extra": "Run in North Carolina by Code the Dream, a "
                 "Durham nonprofit, with MyFriendBen and "
                 "NC 211. The survey is in 12 languages.",
        "url": "https://bennc.org",
        "acceptance": "North Carolina only — the screener is "
                      "built on North Carolina's programs.",
        "ask": "The report says likely — it does not approve "
               "anyone. Each program still decides under its "
               "own rules.",
        "source": "NC 211 (nc211.org) and MyFriendBen-NC "
                  "(bennc.org), checked Dec 21, 2026",
    },
]


def groups():
    """[(group_id, title, blurb)] in display order."""
    return list(GROUPS)


def entries_for(group_id):
    return [e for e in ENTRIES if e["group"] == group_id]


def state_routes():
    return list(STATE_ROUTES)


def counts():
    return {"entries": len(ENTRIES), "groups": len(GROUPS),
            "state_routes": len(STATE_ROUTES)}
