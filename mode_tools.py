"""Blank printable paper tools for the job categories in upgrades.MODES.

Everything here is blank paper.  Verified Aid stores none of it: there
is no submit button, no upload, and no client record.  The worker
prints a sheet, writes on it by hand, and follows their own agency
policy for where that paper goes.

Official links are the exact official-site URLs verified Dec 10, 2026.
EMS deliberately has no official link here: none current was verified,
and inventing one would be worse than saying so.  Official forms stay
on the official sites -- the sheets in this module are never a
substitute for them.
"""
import copy

DISCLAIMER = (
    "Blank paper only. Nothing you write here is stored in Verified "
    "Aid -- print it and fill it in by hand. Your agency policy comes "
    "first. This is not an official form and it does not promise a "
    "bed, money, benefits, or eligibility. Never write a "
    "domestic-violence shelter address on paper. Danger now: 911. "
    "Suicide crisis: 988.")


def _link(title, url, note):
    return {"title": title, "url": url, "note": note}


_VICTIM_LINKS = [
    _link("NC Victim Compensation Program",
          "https://www.ncdps.gov/dps-services/office-victim-compensation-services/victim-compensation-program",
          "North Carolina Department of Public Safety, the official "
          "program page. Check who qualifies and the deadlines there."),
    _link("Virginia Victims Fund -- victims",
          "https://vvf.virginia.gov/victims",
          "The official Virginia page for victims. Start here before "
          "filling in any claim form."),
    _link("Virginia Victims Fund claim form (PDF, English)",
          "https://vvf.virginia.gov/sites/default/files/Forms/VVF-Claim-Form-English-08122025.pdf",
          "The official claim form itself. Use the form from this "
          "link, never a Verified Aid sheet."),
    _link("NC Courts -- domestic violence resources",
          "https://www.nccourts.gov/help-topics/domestic-violence/domestic-violence-resources",
          "Official North Carolina court resources for domestic "
          "violence."),
    _link("Virginia Courts self-help -- protective orders",
          "https://selfhelp.vacourts.gov/page/12/protective-orders",
          "Official Virginia court self-help page on protective "
          "orders."),
    _link("NC Courts -- crime victims",
          "https://www.nccourts.gov/help-topics/criminal-law/crime-victims",
          "Official North Carolina court information for crime "
          "victims."),
]

_SCHOOL_LINKS = [
    _link("NC Homeless Education and McKinney-Vento Programs",
          "https://www.dpi.nc.gov/districts-schools/federal-program-monitoring/consolidated/title-i-part-improving-academic-achievement-disadvantaged/homeless-education-and-mckinney-vento-programs",
          "North Carolina Department of Public Instruction. Your "
          "district liaison is still the first call."),
    _link("Virginia ESEA Title IX -- homeless education",
          "https://www.doe.virginia.gov/programs-services/federal-programs/essa/esea-title-ix",
          "Virginia Department of Education page for homeless "
          "education."),
    _link("NC Child Protective Services -- abuse and neglect",
          "https://www.ncdhhs.gov/divisions/social-services/child-welfare-services/child-protective-services/about-child-abuse-and-child-neglect",
          "Official NC DHHS information. School policy and mandated "
          "reporting come first."),
    _link("Virginia Child Protective Services -- report abuse",
          "https://www.dss.virginia.gov/supporting-families/child-protective-services/report-abuse/",
          "Official Virginia DSS reporting page. School policy and "
          "mandated reporting come first."),
    _link("NC free or reduced price school meals eligibility",
          "https://www.dpi.nc.gov/news/press-releases/2026/07/01/eligibility-free-or-reduced-price-meals-national-school-lunch-program",
          "NC DPI release on meal eligibility. Check the school year "
          "and the current rules on the page itself."),
    _link("Virginia school nutrition programs",
          "https://www.doe.virginia.gov/programs-services/school-operations-support-services/school-nutrition/programs-promotions-and-initiatives",
          "Virginia Department of Education school nutrition "
          "programs and initiatives."),
]

_JAIL_LINKS = [
    _link("NC Local Reentry Councils",
          "https://www.dac.nc.gov/local-reentry-councils",
          "North Carolina Department of Adult Correction list of "
          "local reentry councils."),
    _link("Virginia DOC reentry resources",
          "https://vadoc.virginia.gov/inmates-and-supervisees/reentry-resources/",
          "Official Virginia Department of Corrections reentry "
          "resources."),
    _link("NC DMV -- identification cards",
          "https://www.ncdot.gov/dmv/license-id/identification/Pages/default.aspx",
          "What papers North Carolina asks for and what an ID card "
          "costs, from NCDOT itself."),
    _link("Virginia DMV -- get an ID card",
          "https://www.dmv.virginia.gov/licenses-ids/id-cards/get-id",
          "What papers Virginia asks for and what an ID card costs, "
          "from the DMV itself."),
]

_MEDICAID_LINKS = [
    _link("NC Medicaid -- apply",
          "https://medicaid.ncdhhs.gov/apply",
          "The official North Carolina Medicaid application door."),
    _link("Virginia Medicaid -- applying",
          "https://www.dmas.virginia.gov/for-applicants/applying-for-medicaid/",
          "The official Virginia Medicaid application door."),
    _link("Virginia DSS -- contact us",
          "https://www.dss.virginia.gov/general-info/contact-us/",
          "Find the local Virginia department of social services."),
]

_SUPPORT_LINKS = [
    _link("Virginia support resources (DSS)",
          "https://www.dss.virginia.gov/empowering-families/virginia-support-resources/",
          "Official Virginia DSS support resources. In North "
          "Carolina, dial 211 for the statewide referral line."),
]

_PEER_LINKS = [
    _link("NC Certified Peer Support Specialists -- community members",
          "https://www.ncdhhs.gov/divisions/mental-health-developmental-disabilities-and-substance-use-services/certified-peer-support-specialists/information-community-members",
          "Official NC DHHS information about certified peer support "
          "specialists."),
    _link("Virginia DBHDS -- recovery support",
          "https://dbhds.virginia.gov/recovery-support/",
          "Official Virginia recovery support page."),
]

_VETERANS_LINKS = [
    _link("NC Veterans Service Centers",
          "https://www.milvets.nc.gov/divisions/veterans-affairs/veterans-service-centers",
          "North Carolina Department of Military and Veterans "
          "Affairs service centers."),
    _link("Virginia Department of Veterans Services -- benefits",
          "https://www.dvs.virginia.gov/benefits-services",
          "Official Virginia veterans benefits and services."),
]

_AGING_LINKS = [
    _link("Virginia Department for Aging -- home and community services",
          "https://vda.virginia.gov/homecbs.htm",
          "The Virginia page for home and community based services. "
          "For North Carolina, use the local listings or dial 211."),
]


TOOLS = {
    "patrol": {
        "call_questions": [
            "Is there a bed or a warm place tonight, and what is the "
            "last intake time?",
            "May an officer bring the person in, and where should we "
            "come to?",
            "What rules could turn this person away -- ID, record, "
            "sobriety, couples, pets, wheelchair access?",
            "Who answers after hours, and at what number?",
            "For a victim: how does your hotline want intake and a "
            "safe meeting place handled?",
            "If you are full, who should I call next?",
        ],
        "special_title": "Victim handout checklist",
        "fields": [
            "Date and time",
            "Agency and officer name, if policy allows giving it",
            "Agency phone number the victim can call back",
            "Report or case number, if policy allows giving it",
            "Hotline number given (no shelter address, ever)",
            "Safe way to contact the victim, only if they agree",
            "Next step the victim chose",
            "Backup number if the first call does not answer",
        ],
        "checks": [
            "Danger and medical trouble handled first (911 / agency "
            "policy)",
            "I called the hotline or listing first",
            "Official victim-compensation and court links offered",
            "No domestic-violence shelter address written anywhere",
            "No promise made about a bed, an order, or a court outcome",
            "Copy handled the way agency policy says",
        ],
        "official_links": _VICTIM_LINKS,
    },
    "ems": {
        "call_questions": [
            "Can you take this person tonight with the medical picture "
            "I just described?",
            "What medical limits do you have -- oxygen, wounds, "
            "wheelchair, medicine, withdrawal?",
            "What are intake hours, and who answers after hours?",
            "May a crew drop the person off, and where?",
            "What papers or medicine should travel with them?",
            "If you cannot take them, who should I call next?",
        ],
        "special_title": "Community paramedicine follow-up sheet",
        "fields": [
            "Date",
            "Follow-up reason, in general words only",
            "Safe callback number, only if the person agrees",
            "Need at home (heat, food, medicine, ride, falls)",
            "Places called and what each one said",
            "Follow-up visit or call window the person agreed to",
            "Backup plan if nobody answers",
        ],
        "checks": [
            "Clinical protocol and medical danger came first",
            "The person agreed to a follow-up",
            "I called each place first and wrote what it said",
            "No promise made about a bed, care, or a ride",
            "No domestic-violence shelter address written anywhere",
            "Paper kept the way agency policy says, not in Verified Aid",
        ],
        # No current official EMS form link was verified Dec 10, 2026.
        "official_links": [],
    },
    "jail-release": {
        "call_questions": [
            "Is there a bed tonight for someone released today, and "
            "what is the last intake time?",
            "What record, ID, or sobriety rules could turn them away?",
            "Does Coordinated Entry control intake here, and at what "
            "number?",
            "Where can they get food, clothes, and a shower today?",
            "Who helps with an ID card, benefits, and work this week?",
            "If you are full, who should I call next?",
        ],
        "special_title": "Release packet checklist",
        "fields": [
            "Release date and time",
            "Sleep tonight -- place, phone, last intake",
            "Food today -- place and hours",
            "Clothes, shower, and laundry",
            "Ride plan, written for a person with no phone",
            "ID and documents next step",
            "Benefits and work next step",
            "Backup place if the first one says no",
        ],
        "checks": [
            "I called the sleep place first and asked the record and "
            "ID rules out loud",
            "Coordinated Entry route checked where the listing says so",
            "Packet printed -- it works with a dead phone",
            "No promise made about a bed, housing, or a job",
            "No domestic-violence shelter address written anywhere",
            "No client details recorded in Verified Aid",
        ],
        "official_links": _JAIL_LINKS,
    },
    "er-discharge": {
        "call_questions": [
            "Can you take this patient tonight with the medical needs "
            "I just described?",
            "Is this medical respite, or a shelter mat with no medical "
            "care?",
            "What papers must travel with the patient?",
            "Who accepts hospital referrals, and at what number?",
            "What about oxygen, wounds, wheelchair, and medicine?",
            "If you cannot take them, who should I call next?",
        ],
        "special_title": "Hospital discharge checklist",
        "fields": [
            "Discharge date and time",
            "Place going to -- name and phone",
            "Person I spoke to there and what they said",
            "Ride plan and pickup time",
            "Pharmacy stop and medicine in hand",
            "Follow-up appointment or clinic, if one was made",
            "Papers traveling with the patient",
            "Backup plan if the place says no on arrival",
        ],
        "checks": [
            "Clinical judgment and hospital policy say this discharge "
            "is safe",
            "I called the place first with the real medical picture",
            "Ride and pharmacy stop arranged before discharge",
            "No promise made about a bed or medical care there",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _MEDICAID_LINKS,
    },
    "school": {
        "call_questions": [
            "Who is our district McKinney-Vento liaison, and what can "
            "start today even if papers are missing?",
            "How does school transport work while the family has no "
            "fixed address?",
            "How do school meals start for this child?",
            "Where can the family sleep tonight, and what are the age "
            "and guardian rules?",
            "Who has food, clothes, diapers, and school supplies today?",
            "If you cannot help, who should I call next?",
        ],
        "special_title": "McKinney-Vento / family help checklist",
        "fields": [
            "Date",
            "District liaison name and phone",
            "Tonight -- sleep, food, clothes, ride",
            "School transport plan the liaison described",
            "School meals next step",
            "Papers the family still needs, and who helps get them",
            "Safe way to contact the family, only if they agree",
            "Backup place if the first one says no",
        ],
        "checks": [
            "School policy, guardian rules, and mandated reporting "
            "came first (911 danger, 988 crisis)",
            "Liaison called, not just a listing printed",
            "Tonight covered before longer paperwork",
            "No promise made about housing, money, or eligibility",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _SCHOOL_LINKS,
    },
    "library": {
        "call_questions": [
            "What is needed first -- sleep, food, warmth, a ride, "
            "benefits, ID, or a phone?",
            "Is there room today or tonight, and what are the hours?",
            "What papers, if any, should the person bring?",
            "How does someone with no phone or car actually get to you?",
            "Who answers after hours?",
            "If you cannot help, who should we call next?",
        ],
        "special_title": "Front desk plan",
        "fields": [
            "Date",
            "Need first, in the person's own words",
            "First place -- name, phone, hours",
            "What the place said when we called",
            "How to get there",
            "Food and warmth today",
            "Benefits, ID, or phone next step",
            "Backup place and the 211 number",
        ],
        "checks": [
            "Danger means 911 and a suicide crisis means 988",
            "We called together, because the person agreed",
            "Plan printed so it survives a dead phone",
            "No promise made about a bed, funds, or eligibility",
            "No domestic-violence shelter address written anywhere",
            "Nothing about this person stored in Verified Aid",
        ],
        "official_links": _SUPPORT_LINKS,
    },
    "peer-support": {
        "call_questions": [
            "Is there a detox or treatment bed today, and what is the "
            "last intake time?",
            "What withdrawal care and medicine can you handle?",
            "What about ID, cost, insurance, and a record?",
            "May I bring the person in, and where?",
            "What recovery housing or meetings come after this step?",
            "If you are full, who should I call next?",
        ],
        "special_title": "Recovery next-step sheet",
        "fields": [
            "Date",
            "Next step the person chose",
            "Place -- name, phone, intake time",
            "Person I spoke to and what they said",
            "Ride plan",
            "What to bring, and what not to bring",
            "Safe callback, only if the person agrees",
            "Backup place and crisis numbers (988, 911)",
        ],
        "checks": [
            "Overdose or danger handled first (911); crisis means 988",
            "I called first and wrote what the place actually said",
            "The person's own choice leads this sheet",
            "No promise made about a bed, a ride, or acceptance",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _PEER_LINKS,
    },
    "social-worker": {
        "call_questions": [
            "Who qualifies, and is any money or room left right now?",
            "What papers exactly do you need, and by what deadline?",
            "How does the person apply -- in person, phone, or online?",
            "What happens after the application, and how long does it "
            "take?",
            "What covers tonight while paperwork is pending?",
            "If you cannot help, who should I call next?",
        ],
        "special_title": "Documents checklist",
        "fields": [
            "Photo ID -- have it, or where to get it",
            "Birth certificates -- have them, or where to order them",
            "Social Security cards (never write the full number here)",
            "Proof of income or benefits letters",
            "Lease, eviction papers, or landlord letter",
            "Utility bill or cut-off notice",
            "Deadlines, written as real dates",
            "Who is helping with each missing paper",
        ],
        "checks": [
            "Tonight covered before longer paperwork",
            "Each place called first; papers list came from them",
            "No full Social Security number written on this sheet",
            "No promise made about money, housing, or benefits",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _MEDICAID_LINKS,
    },
    "victim-advocate": {
        "call_questions": [
            "What contact is safe -- call, text, or neither, and at "
            "what times?",
            "How does your hotline want intake and a safe meeting "
            "place handled?",
            "Is there room tonight, including for children or pets?",
            "Who helps with protective orders and court dates?",
            "What victim-compensation papers and deadlines apply?",
            "If you are full, which hotline should I call next?",
        ],
        "special_title": "Safety plan worksheet",
        "fields": [
            "Safe way to contact me, and safe times",
            "Hotline numbers (no shelter address, ever)",
            "People I trust and how to reach them",
            "Papers and medicine to take if I leave fast",
            "Ride plan the hotline described",
            "Court or advocate next step and date",
            "What I will do if danger comes back (911 first)",
            "Backup hotline if the first call does not answer",
        ],
        "checks": [
            "Danger means 911; a suicide crisis means 988",
            "Safe contact asked before any call or text",
            "Hotline called first; intake follows their instructions",
            "No promise made about a bed, an order, or compensation",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _VICTIM_LINKS,
    },
    "clergy": {
        "call_questions": [
            "Is any help left this month for this kind of need?",
            "What papers do you need -- bill, lease, ID, cut-off notice?",
            "Who decides, and when will they answer?",
            "Do you pay the vendor directly, and how?",
            "What food, warmth, or sleep covers tonight?",
            "If you cannot help, who should we call next?",
        ],
        "special_title": "Benevolence request worksheet",
        "fields": [
            "Date",
            "Need, in plain words (rent, power, food, ride, funeral)",
            "Vendor or landlord, and amount on the bill",
            "Due date or cut-off date",
            "Papers in hand",
            "Other agencies called and what each one said",
            "Who decides here, and when they will answer",
            "Backup plan if the answer is no",
        ],
        "checks": [
            "Danger means 911 and a suicide crisis means 988",
            "Listings called first, with the person there if they agreed",
            "Decision follows church policy, and the person knows who "
            "decides",
            "No promise made about church funds or another agency's "
            "money",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _SUPPORT_LINKS,
    },
    "veterans": {
        "call_questions": [
            "Is there a veteran bed tonight, and what is the last "
            "intake time?",
            "What discharge papers, ID, or record rules apply?",
            "Does Coordinated Entry or a veteran program control "
            "intake here?",
            "Who helps with VA enrollment, benefits, and an ID card?",
            "What transitional or permanent housing comes next, and "
            "how long is the wait?",
            "If you are full, who should I call next?",
        ],
        "special_title": "Veterans housing checklist",
        "fields": [
            "Date",
            "Sleep tonight -- place, phone, last intake",
            "Discharge papers (DD214) -- in hand, or where to request "
            "them; never write a full Social Security number here",
            "Photo ID -- in hand, or next step",
            "VA enrollment and benefits next step",
            "Housing program called and what it said",
            "Ride plan",
            "Backup place if the first one says no",
        ],
        "checks": [
            "Danger means 911; a suicide crisis means 988",
            "Sleep place called first, record and ID rules asked out "
            "loud",
            "No full Social Security number written on this sheet",
            "No promise made about VA benefits, a voucher, or housing",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _VETERANS_LINKS,
    },
    "aging-disability": {
        "call_questions": [
            "Can you help at home, and how long is the wait?",
            "Is the place wheelchair accessible, and is transport "
            "included?",
            "Who helps with heat, meals, medicine, and rides this week?",
            "What caregiver respite is real right now, not just listed?",
            "What papers or assessments come first?",
            "If you cannot help, who should I call next?",
        ],
        "special_title": "Home safety checklist",
        "fields": [
            "Date",
            "Heat and cooling -- working, and who was called if not",
            "Food in the house and meals next step",
            "Medicine in hand and pharmacy plan",
            "Falls, stairs, bathroom, and lighting worries",
            "Ride plan for appointments and groceries",
            "Caregiver and respite next step",
            "Who checks in, and how often",
        ],
        "checks": [
            "Danger, dangerous cold, or a medical emergency means "
            "911; crisis means 988",
            "Each place called first; waits written down honestly",
            "Large-print copy left with the person",
            "No promise made about home care, repairs, or benefits",
            "No domestic-violence shelter address written anywhere",
            "No client record stored in Verified Aid",
        ],
        "official_links": _AGING_LINKS,
    },
}


def official_links_for(slug):
    """Copies of the official links for one job category (may be [])."""
    tool = TOOLS.get(str(slug or "").strip().lower())
    return copy.deepcopy(tool["official_links"]) if tool else []


def _form(slug, title, intro, fields, checks, questions=()):
    return {"slug": slug, "title": title, "intro": intro,
            "questions": list(questions), "fields": list(fields),
            "checks": list(checks)}


def forms_for(slug):
    """The five blank paper forms for one job category, or [].

    The referral comes first on purpose: any job category can give
    it, to any place, after calling that place first.
    """
    tool = TOOLS.get(str(slug or "").strip().lower())
    if tool is None:
        return []
    return [
        _form(
            "referral",
            "Referral form",
            "Any job category can give this referral. Call the place "
            "first and write down what it actually said -- a referral "
            "sheet is not a promise that the place will say yes.",
            ["Date",
             "Referred by (name and agency)",
             "Callback number for the referring worker",
             "Place being referred to",
             "Phone number of that place",
             "Person I spoke to there",
             "Person's name -- only if they agree to have it written",
             "Safe way to contact the person",
             "Need tonight",
             "What the place said",
             "Ride plan",
             "Backup plan if the first place says no"],
            ["I called the place first",
             "I wrote what the place said, not a promise",
             "The person agreed to any name or contact written here",
             "No domestic-violence shelter address written anywhere",
             "Ride and backup plan both checked",
             "Copy given to the person; any agency copy follows "
             "agency policy"]),
        _form(
            "job-checklist",
            tool["special_title"],
            "The checklist built for this job. Blank paper: print "
            "it, write on it by hand, and follow agency policy for "
            "where it goes.",
            tool["fields"], tool["checks"]),
        _form(
            "call-checklist",
            "Call checklist",
            "Ask these out loud before sending anyone anywhere, and "
            "write down the real answers.",
            ["Place called",
             "Phone number",
             "Date and time called",
             "Person I spoke to",
             "What they said",
             "Papers or items to bring",
             "Last intake or deadline",
             "Backup place to call next"],
            ["I called first instead of guessing",
             "Rules that could turn this person away were asked out "
             "loud",
             "No promise made to the person or the place",
             "No domestic-violence shelter address written anywhere",
             "Nothing about this person stored in Verified Aid"],
            questions=tool["call_questions"]),
        _form(
            "consent",
            "Blank consent-to-share template",
            "A blank template only, not legal advice and not an "
            "official form. If your agency has an approved consent "
            "form, use that one instead.",
            ["Person's name, only if they agree to have it written",
             "Agency that may share",
             "Agency or place that may receive it",
             "What may be shared, in plain words",
             "What must NOT be shared",
             "Why it is being shared",
             "Date this consent ends",
             "Person's signature and date",
             "Worker name and date"],
            ["Agency policy and any approved agency form came first",
             "The person was told they can say no, and can change "
             "their mind",
             "The sheet was read aloud if the person wanted that",
             "A copy was offered to the person",
             "No domestic-violence shelter address written anywhere",
             "Nothing from this sheet stored in Verified Aid"]),
        _form(
            "handoff",
            "Shift handoff notes",
            "Blank shift notes. Write only what the next worker "
            "needs, keep the paper the way agency policy says, and "
            "store none of it in Verified Aid.",
            ["Date and shift",
             "From",
             "To",
             "Urgent tonight",
             "Calls made and who said what",
             "Still waiting on",
             "Rides or pickups planned",
             "Safety notes, with no domestic-violence address",
             "First call for the next shift"],
            ["Danger means 911 and a suicide crisis means 988, on "
             "every shift",
             "Only what the next worker needs is written here",
             "No domestic-violence shelter address written anywhere",
             "No promise passed along as if a place had said yes",
             "Paper stored the way agency policy says, not in "
             "Verified Aid"]),
    ]


def form_by_slug(slug, form_slug):
    """One blank form for one job category, or None if unknown."""
    wanted = str(form_slug or "").strip().lower()
    for form in forms_for(slug):
        if form["slug"] == wanted:
            return form
    return None
