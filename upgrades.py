"""P0/P1 pure logic for Verified Aid.

This module deliberately contains no database, Flask, network,
email, or client-record code.  It works on the listing dicts used in
the seed and on sqlite3.Row / libsql-style rows (anything that can be
read with ``row[name]``), using only the Python standard library and
the repository's existing pure contracts in ``indepth.py`` and
``help_types.py``.

Real ``resources`` fields used here (checked against app.py, seed.py,
and seed_resources.json on 2026-12-10)::

    id, name, category, description, phone, website, city, county,
    state, zip, hours, verified_on, last_checked, status, source,
    is_national, hide_address, eligibility, intake_how,
    intake_hours, help_types, answers_24_7, last_intake,
    after_hours_phone, same_day, barriers, referral_accepts,
    drop_off, referral_phone, check_method, funding_status,
    season_dates, temp_threshold, check_in_time, pickup_points,
    season_status

Important data facts behind the conservative rules below:

* Most seed rows have no stored ``help_types``; the database
  backfills them and ``help_types.help_type_list`` derives them on
  read, so this module always asks that function.
* ``check_method`` is sparse and, in the seed checked, contains only
  blank/``website``.  A phone check is therefore counted only when
  ``check_method == "phone"`` is actually recorded.
* ``season_status`` values include ``2026-27 confirmed`` and
  several spellings of last-season/not-confirmed.
  ``indepth.season_confirmed`` remains the single authority.
* ``season_dates`` and ``temp_threshold`` are published free text,
  sometimes with several programs, old figures, or no exact number.
  Parsers here return ``None`` rather than inventing a clean value.
* There is no cooling-center or summer-meals help-type code.
  Those calendar sections are found only from explicit listing
  words and are always call-to-confirm.
* Street addresses are never copied into calendar, change-alert,
  proof, or phone-queue output.  That is stronger than the minimum
  domestic-violence rule and makes those outputs safe to print or
  log without another address check.

Nothing here claims a live bed, live funds, eligibility, distance,
or that a place is open tonight.  Published words are routing help;
the phone call is the real check.
"""

import datetime
import re

import help_types as htmod
import indepth as idmod


# ---------------------------------------------------------------------------
# Small row helpers
# ---------------------------------------------------------------------------

def _text(row, name):
    return str(idmod.field(row, name) or "").strip()


def _lower(row, *names):
    return " ".join(_text(row, name) for name in names).lower()


def _types(row):
    try:
        return set(htmod.help_type_list(row))
    except Exception:  # a partial test/admin row is not an error
        return set(htmod.valid_help_types(idmod.field(row, "help_types")))


def _today(today=None):
    if isinstance(today, datetime.datetime):
        return today.date()
    if isinstance(today, datetime.date):
        return today
    if isinstance(today, str) and today.strip():
        try:
            return datetime.date.fromisoformat(today.strip()[:10])
        except ValueError:
            pass
    return idmod.now_eastern().date()


def _checked_date(row):
    raw = _text(row, "last_checked")
    try:
        return datetime.date.fromisoformat(raw[:10])
    except ValueError:
        return None


def _is_dv(row):
    # Category only, exactly like app.can_show_address.  A derived
    # domestic_violence help type can come from a general door
    # merely telling victims to call a DV line first (DeKalb
    # Coordinated Entry in the real seed); that door is not a DV
    # listing, and address-free output here protects either way.
    return _text(row, "category") == "domestic_violence"


def _publicish(row):
    """Not explicitly removed.  Blank seed status is left alone:
    the database default is verified, and callers normally pass the
    already-public rows.  ``flagged`` stays visible in the app."""
    return _text(row, "status").lower() != "removed"


def _safe_listing(row):
    """The listing facts safe for alerts/calendars/queues.

    No street address for anybody, no client fields (there are none
    in the directory), and no invented contact information.
    """
    return {
        "id": idmod.field(row, "id"),
        "name": _text(row, "name"),
        "category": _text(row, "category"),
        "help_types": sorted(_types(row)),
        "phone": _text(row, "phone"),
        "after_hours_phone": _text(row, "after_hours_phone"),
        "referral_phone": _text(row, "referral_phone"),
        "website": _text(row, "website"),
        "city": _text(row, "city"),
        "county": _text(row, "county"),
        "state": _text(row, "state"),
        "zip": _text(row, "zip"),
        "hours": _text(row, "hours"),
        "status": _text(row, "status"),
        "source": _text(row, "source"),
        "last_checked": _text(row, "last_checked"),
        "check_method": _text(row, "check_method").lower(),
    }


# ---------------------------------------------------------------------------
# Coordinated Entry routing
# ---------------------------------------------------------------------------

HOMELESS_HELP_TYPES = frozenset({
    "emergency_shelter", "winter_shelter", "warming_station",
    "transitional_housing",
})

# Names that identify the system door itself.  This is intentionally
# much narrower than "mentions coordinated entry": in the real seed,
# 94 rows mention that phrase, and many are ordinary shelters whose
# intake goes *through* Coordinated Entry.  Calling one of those
# shelters the county door would send a professional to the wrong
# number.
_CE_NAME = re.compile(
    r"\bcoordinated (?:entry|assessment|access)\b"
    r"|\bcoordinated homeless intake\b"
    r"|\bentry point\b"
    r"|\bcentral(?:ized)? (?:housing |homeless(?:ness)? )?"
    r"(?:intake|entry|access)\b"
    r"|\bhomeless(?:ness)? (?:connection|information|help|crisis)? ?"
    r"(?:line|helpline|hotline)\b"
    r"|\bhousing crisis (?:hotline|helpline|line)\b"
    r"|\bhomeless connection\b"
    r"|\bcentral intake\b.*\b(?:homeless|housing)\b"
    r"|\b(?:homeless|housing)\b.*\bcentral intake\b")

# A description may identify the door even when the organization name
# does not ("Atlanta's coordinated entry point", "single front door
# for shelter placement").  Phrases such as "intake through
# Coordinated Entry" and "referral only" are deliberately absent.
# The verb must take the door as its own complement ("is the ...",
# "serves as a ...").  Real-seed traps this rejects: "intake is
# screened through Loudoun Coordinated Entry" (a shelter) and
# "working with People Incorporated, which provides centralized
# intake" (somebody else's door).
_CE_DESCRIPTION = re.compile(
    r"\b(?:is|serves as|serving as|acts as|operates|runs) "
    r"(?:the|a|an) (?:[a-z'-]+ ){0,4}?"
    r"(?:coordinated entry|centralized intake|central intake|"
    r"single (?:point of entry|front door))\b"
    r"|\bcoordinated entry (?:point|system|hotline|helpline|line|"
    r"access line) for\b"
    r"|\bsingle (?:point of entry|front door) for (?:people|shelter|"
    r"housing|homeless)\b"
    r"|\bfront door for (?:shelter|housing|homeless)")

# Home-health, legal-aid, and clinical "central intake" rows exist
# in the seed.  A Coordinated Entry door must also be about
# homelessness/housing/shelter, and never one of those categories.
_CE_CONTEXT = re.compile(
    r"\bhomeless(?:ness)?\b|\bhousing\b|\bshelter\b"
    r"|\bcontinuum of care\b")
_CE_NEVER_CATEGORIES = frozenset({
    "legal_aid", "home_health", "mental_health", "addiction",
    "medical", "childcare", "education", "domestic_violence"})


def is_homeless_result(row):
    """True for a general homelessness result that should carry
    Coordinated Entry routing.

    Emergency/winter/warming/transitional help counts, as does the
    Coordinated Entry door itself.  Domestic-violence listings are
    excluded on purpose: their hotline and safety plan are the
    route, and a general-system banner must not steer a victim away
    from it or imply the general system controls a confidential DV
    placement.  Permanent housing and rental assistance alone do not
    count -- this is the tonight/homelessness layer, not every
    housing listing.
    """
    if row is None or _is_dv(row):
        return False
    return bool(_types(row) & HOMELESS_HELP_TYPES) \
        or is_coordinated_entry(row)


def is_coordinated_entry(row):
    """True only when the row itself is plainly the system door.

    A shelter that says intake is through Coordinated Entry is not
    Coordinated Entry.  A home-health central-intake line is not
    either.  No phone number is required for identification, but
    ``coordinated_entry_for`` ranks rows with a real phone first.
    """
    if row is None or _text(row, "category") in _CE_NEVER_CATEGORIES:
        return False
    name = _text(row, "name").lower()
    if re.search(r"\bvia [^)]*(?:central intake|coordinated entry)\b",
                 name):
        # "New River Family Shelter (via NRCA Central Intake)" is a
        # shelter reached through the door, not the door.  A plain
        # "(via A-NPDC)" operator note on a real Coordinated Entry
        # row (Accomack) is not this trap.
        return False
    description = _text(row, "description").lower()
    context = " ".join((name, description,
                        _text(row, "intake_how").lower(),
                        _text(row, "eligibility").lower()))
    if not _CE_CONTEXT.search(context):
        # "Guilford County Coordinated Entry Access Line" is plain
        # enough in the name even if a short description omits the
        # context words above.
        if not re.search(r"\bcoordinated (?:entry|assessment)\b"
                         r"|\bentry point\b", name):
            return False
    if _CE_NAME.search(name):
        return True
    return bool(_CE_DESCRIPTION.search(description))


def _place_key(value):
    text = re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()
    return re.sub(r"\s+(?:county|city)$", "", text)


def coordinated_entry_for(rows, state, county):
    """Best real Coordinated Entry rows for one county, or ``None``.

    Exact state + county only (county/city suffix and punctuation
    are ignored).  A neighbouring county's door, a statewide line,
    211, and an invented number are never substituted.  Rows with a
    published phone come first, then 24/7-answering rows, then the
    most recently checked, then name.  The original rows are
    returned so the app can render them through its normal, DV-safe
    card code.
    """
    wanted_state = str(state or "").strip().upper()
    wanted_county = _place_key(county)
    if not wanted_state or not wanted_county:
        return None
    found = [row for row in (rows or [])
             if _publicish(row)
             and _text(row, "state").upper() == wanted_state
             and _place_key(_text(row, "county")) == wanted_county
             and is_coordinated_entry(row)]
    if not found:
        return None

    def rank(row):
        checked = _checked_date(row)
        return (
            0 if _text(row, "phone") else 1,
            0 if idmod.clean_yes_no(
                idmod.field(row, "answers_24_7")) == "yes" else 1,
            -(checked.toordinal() if checked else 0),
            _text(row, "name").lower(),
        )

    return sorted(found, key=rank)


def coordinated_entry_missing_message(state, county):
    """Honest copy when the directory has no county door to show."""
    place = ", ".join(p for p in (str(county or "").strip(),
                                  str(state or "").strip()) if p)
    where = (" for " + place) if place else ""
    return (
        "Verified Aid does not have a verified Coordinated Entry "
        "listing" + where + " yet. That does not mean no system "
        "exists. Call the shelter listing and ask who controls "
        "intake there, or call 211 for a live referral specialist. "
        "Do not assume a neighbouring county's number covers this "
        "county.")


_SYSTEM_REQUIRED = re.compile(
    r"\bcoordinated entry (?:referral )?(?:only|required|is required)\b"
    r"|\b(?:intake|entry|admission|referrals?) only through\b"
    r"|\bonly through (?:the )?(?:coordinated entry|entry point|"
    r"homeless|housing|central)"
    r"|\bmust (?:be referred|go through|call .{0,40}coordinated entry)\b"
    r"|\bby referral only\b|\breferral only\b|\breferrals only\b"
    r"|\bno walk[- ]?ins?\b|\bwalk[- ]?ins? (?:are )?not accepted\b"
    r"|\bdoes not accept walk[- ]?ins?\b"
    r"|\bnot a walk[- ]?in\b")

_WALK_IN = re.compile(
    r"\bwalk[- ]?ins? (?:are )?(?:accepted|welcome)\b"
    r"|\bwalk in (?:during|at|after|before|for|to|any|when)\b"
    r"|\bwalk[- ]?in (?:intake|check[- ]?in|shelter|hours|welcome)\b"
    r"|\bcome in person\b|\bshow up (?:at|during|before)\b")


def routing_info(row):
    """``{code, label, basis}`` from explicit fields/words only.

    Codes: ``coordinated_entry``, ``system_required``, ``walk_in``,
    ``mixed``, ``unknown``.  "Walk-in published" never becomes
    "open tonight" or "a bed is waiting"; hours, season, weather,
    and capacity still need the call.
    """
    if is_coordinated_entry(row):
        return {
            "code": "coordinated_entry",
            "label": ("Coordinated Entry door — start here for the "
                      "system route; call for tonight's real options."),
            "basis": "listing identifies itself as the system door",
        }
    barriers = idmod.barriers_of(row)
    text = _lower(row, "intake_how", "description", "eligibility",
                  "intake_hours", "hours")
    system = (barriers.get("referral_required") == "yes"
              or barriers.get("walk_in") == "no"
              or bool(_SYSTEM_REQUIRED.search(text)))
    # A plain "no walk-in" must not also count as walk-in evidence.
    walk_text = re.sub(
        r"\bno walk[- ]?ins?\b|\bwalk[- ]?ins? (?:are )?not accepted\b"
        r"|\bdoes not accept walk[- ]?ins?\b|\bnot a walk[- ]?in\b",
        " ", text)
    walk = (barriers.get("walk_in") == "yes"
            or bool(_WALK_IN.search(walk_text)))
    if system and walk:
        return {
            "code": "mixed",
            "label": ("Mixed published route — a referral/system "
                      "route and a walk-in route are both published. "
                      "Read the intake words and call before going."),
            "basis": "explicit system and walk-in words/fields",
        }
    if system:
        return {
            "code": "system_required",
            "label": ("System/referral route published — do not just "
                      "show up. Use Coordinated Entry or the referral "
                      "route on this listing and call first."),
            "basis": "explicit referral/system words or barrier field",
        }
    if walk:
        return {
            "code": "walk_in",
            "label": ("Walk-in published — still call to confirm "
                      "tonight, last intake, and whether there is room."),
            "basis": "explicit walk-in words or barrier field",
        }
    return {
        "code": "unknown",
        "label": ("Route not published — call and ask whether "
                  "Coordinated Entry, a referral, or walk-in is "
                  "required."),
        "basis": "no explicit routing field or words",
    }


def routing_label(row):
    return routing_info(row)["label"]


# ---------------------------------------------------------------------------
# Benefits door-finder (official doors only; routing, not eligibility)
# ---------------------------------------------------------------------------

# Every URL below was opened from an official NC/VA page on
# 2026-12-10.  No deep application URL was guessed: portals are the
# doors the states themselves publish.  Re-check these by hand when
# a state redesigns a site; do not add a URL from memory.
BENEFITS_URLS_VERIFIED_ON = "2026-12-10"

_BENEFITS_CAUTION = (
    "Verified Aid only routes to the official door. The state or "
    "local agency decides eligibility, dates, and documents; "
    "nothing here promises approval or money.")

_GENERAL_BRING = (
    "If available: photo ID, Social Security numbers or immigration "
    "document numbers for applicants, address, household members, "
    "income papers, and rent/utility bills. Do not delay applying "
    "just because a paper is missing — check the official page or "
    "ask the agency what it really needs.")
_ENERGY_BRING = (
    "If available: the heating/cooling bill or fuel account, any "
    "cut-off notice, address, household members, and income papers. "
    "Check the official page for the current application window and "
    "exact documents before going.")

BENEFITS_DOORS = (
    {
        "slug": "nc-epass", "state": "NC",
        "name": "NC ePASS — apply online",
        "url": "https://epass.nc.gov/",
        "topics": ("snap", "food", "medicaid", "health", "energy",
                   "cash", "tanf", "benefits"),
        "routing": ("North Carolina's online door for Medical "
                    "Assistance (Medicaid), Food and Nutrition "
                    "Services (SNAP), Energy Assistance, and Work "
                    "First/TANF. The portal also publishes a Food "
                    "and Nutrition Services route without an account."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "nc-local-dss", "state": "NC",
        "name": "NC county Department of Social Services directory",
        "url": "https://www.ncdhhs.gov/localDSS",
        "topics": ("snap", "food", "medicaid", "health", "energy",
                   "cash", "tanf", "benefits", "dss", "local"),
        "routing": ("Find the county DSS by county, city, or ZIP. "
                    "Use the local office for in-person or paper "
                    "applications, case questions, and when the "
                    "online door is not workable."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "nc-energy", "state": "NC",
        "name": "NC Energy Assistance — LIEAP and CIP",
        "url": ("https://www.ncdhhs.gov/divisions/social-services/"
                "energy-assistance"),
        "topics": ("energy", "heating", "cooling", "power", "utility",
                   "lieap", "cip"),
        "routing": ("The state page for Low Income Energy Assistance "
                    "(LIEAP, heating) and the Crisis Intervention "
                    "Program (CIP, heating or cooling crisis). It "
                    "directs applicants to their county DSS; ePASS "
                    "is the online benefits door."),
        "what_to_bring": _ENERGY_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "nc-medicaid-apply", "state": "NC",
        "name": "How to apply for NC Medicaid",
        "url": "https://medicaid.ncdhhs.gov/apply",
        "topics": ("medicaid", "health", "medical"),
        "routing": ("Official NC Medicaid application routes: ePASS "
                    "(called Medical Assistance there), local DSS, "
                    "phone, and paper, with the state's own document "
                    "list."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "va-commonhelp", "state": "VA",
        "name": "Virginia CommonHelp — apply online",
        "url": "https://commonhelp.virginia.gov/",
        "topics": ("snap", "food", "medicaid", "health", "energy",
                   "cash", "tanf", "childcare", "benefits"),
        "routing": ("Virginia's online benefits door, publishing "
                    "SNAP, energy assistance, health coverage, TANF, "
                    "and child-care routes. The local department "
                    "remains the case contact."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "va-local-dss", "state": "VA",
        "name": "Virginia local Department of Social Services directory",
        "url": "https://www.dss.virginia.gov/localagency/",
        "topics": ("snap", "food", "medicaid", "health", "energy",
                   "cash", "tanf", "childcare", "benefits", "dss",
                   "local"),
        "routing": ("Find the city or county department that can "
                    "help apply, check a case, report changes, and "
                    "connect local services."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "va-energy", "state": "VA",
        "name": "Virginia Energy Assistance Program",
        "url": "https://www.dss.virginia.gov/relief/ea/",
        "topics": ("energy", "heating", "cooling", "power", "utility",
                   "fuel", "crisis"),
        "routing": ("Official Fuel, Crisis, Cooling, and "
                    "Weatherization page, including the application "
                    "windows the state currently publishes and the "
                    "CommonHelp, phone, paper, and local-DSS routes."),
        "what_to_bring": _ENERGY_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
    {
        "slug": "va-coverva", "state": "VA",
        "name": "Cover Virginia — how to apply for Medicaid/FAMIS",
        "url": "https://coverva.dmas.virginia.gov/apply/how-to-apply/",
        "topics": ("medicaid", "health", "medical", "famis"),
        "routing": ("Official health-coverage application routes: "
                    "CommonHelp, Cover Virginia phone, mail, or a "
                    "paper application at the local DSS."),
        "what_to_bring": _GENERAL_BRING,
        "caution": _BENEFITS_CAUTION,
        "verified_on": BENEFITS_URLS_VERIFIED_ON,
    },
)

_TOPIC_ALIASES = {
    "food_stamps": "snap", "fns": "snap", "groceries": "food",
    "power_bill": "energy", "utility_help": "energy",
    "heat": "heating", "medical_assistance": "medicaid",
    "child_care": "childcare", "work_first": "tanf",
}


def doors_for(state, topic=None):
    """Official doors for NC/VA, optionally one plain topic.

    Unknown states/topics return ``[]`` rather than a nearby state's
    door.  Copies are returned so a template cannot mutate the
    module's verified records.
    """
    wanted_state = str(state or "").strip().upper()
    wanted_topic = re.sub(r"[^a-z0-9]+", "_",
                          str(topic or "").strip().lower()).strip("_")
    wanted_topic = _TOPIC_ALIASES.get(wanted_topic, wanted_topic)
    out = []
    for door in BENEFITS_DOORS:
        if door["state"] != wanted_state:
            continue
        if wanted_topic and wanted_topic not in door["topics"]:
            continue
        copy = dict(door)
        copy["topics"] = list(door["topics"])
        out.append(copy)
    return out


# ---------------------------------------------------------------------------
# Season calendar
# ---------------------------------------------------------------------------

_MONTHS = {name: number for number, names in enumerate((
    ("jan", "january"), ("feb", "february"), ("mar", "march"),
    ("apr", "april"), ("may",), ("jun", "june"), ("jul", "july"),
    ("aug", "august"), ("sep", "sept", "september"),
    ("oct", "october"), ("nov", "november"), ("dec", "december")),
    start=1) for name in names}
_FULL_DATE = re.compile(
    r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?)\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?"
    r"\s+(\d{4})\b", re.I)


def parse_season_dates(text):
    """``(start, end)`` dates only for one unambiguous full range.

    Exactly two valid full dates, in order, are required.  "November
    -March", "through March 2027", an opening date with no published
    end, and text describing several programs all return ``None``.
    The original published text should always be shown beside any
    parsed dates.
    """
    found = []
    for match in _FULL_DATE.finditer(str(text or "")):
        try:
            found.append(datetime.date(
                int(match.group(3)),
                _MONTHS[match.group(1).lower().rstrip(".")],
                int(match.group(2))))
        except (KeyError, ValueError):
            return None
    if len(found) != 2 or found[1] < found[0]:
        return None
    return found[0], found[1]


def temp_thresholds_f(row_or_text):
    """Explicit Fahrenheit figures in ``temp_threshold``, in order.

    Only numbers tied to F/degrees count.  Text after words such as
    "supersedes older" is ignored, so an old figure in a research
    note cannot become this season's trigger.  "Exact threshold not
    published", "nightly", and "below freezing" with no number give
    ``[]`` -- freezing is not silently converted to a published 32.
    """
    text = (row_or_text if isinstance(row_or_text, str)
            else _text(row_or_text, "temp_threshold"))
    text = re.split(r"\b(?:supersedes|older|previously|last season's|"
                    r"old figure)", str(text or ""), flags=re.I)[0]
    values = []
    # Ranges such as 33-40F first, then ordinary 32F / 32 degrees.
    pattern = re.compile(
        r"(-?\d{1,3})\s*[-–]\s*(-?\d{1,3})\s*(?:°\s*)?f\b"
        r"|(-?\d{1,3})\s*(?:°\s*f\b|f\b|degrees?\b)", re.I)
    for match in pattern.finditer(text):
        for value in match.groups():
            if value is not None and int(value) not in values:
                values.append(int(value))
    return values


def temp_threshold_f(row_or_text):
    """First explicit Fahrenheit figure, or ``None``.

    Complex rules keep all figures in ``temp_thresholds_f`` and the
    published text remains authoritative; this convenience value is
    for sorting/filter hints, never an activation promise.
    """
    values = temp_thresholds_f(row_or_text)
    return values[0] if values else None


def _is_winter(row):
    return bool(_types(row) & {"winter_shelter", "warming_station"}) \
        or bool(_text(row, "season_status")
                or _text(row, "season_dates"))


_COOLING = re.compile(
    r"\bcooling (?:center|centre|station|site|room|shelter)s?\b"
    r"|\bcool(?:ing)? (?:center|station) (?:opens|open|hours)\b")
_SUMMER_MEALS = re.compile(
    r"\bsummer (?:meals?|food|nutrition|feeding|lunch|breakfast)"
    r"(?: program| site| service|s)?\b|\bsummer food service program\b")


def _calendar_entry(row, today, kind):
    entry = _safe_listing(row)
    dates = parse_season_dates(_text(row, "season_dates"))
    if dates and today < dates[0]:
        window = "before published dates"
    elif dates and today > dates[1]:
        window = "after published dates"
    elif dates:
        window = "within published dates"
    else:
        window = "dates not machine-readable — read the published words"
    entry.update({
        "kind": kind,
        "confirmed": bool(kind.startswith("winter")
                          and idmod.season_confirmed(row)),
        "season_status": _text(row, "season_status"),
        "season_dates": _text(row, "season_dates"),
        "season_start": dates[0].isoformat() if dates else None,
        "season_end": dates[1].isoformat() if dates else None,
        "window": window,
        "temp_threshold": _text(row, "temp_threshold"),
        "temp_threshold_f": temp_threshold_f(row),
        "temp_thresholds_f": temp_thresholds_f(row),
        "check_in_time": _text(row, "check_in_time"),
        "last_intake": _text(row, "last_intake"),
        "pickup_points": _text(row, "pickup_points"),
        "season_label": idmod.season_label(row),
        "routing": routing_info(row),
        "call_first": True,
    })
    return entry


def calendar_entries(rows, today=None):
    """Season calendar groups from real rows only.

    Returns ``winter_confirmed``, ``winter_call_to_confirm``,
    ``cooling``, and ``summer_meals``.  Winter confirmation uses
    ``indepth.season_confirmed`` and nothing else.  There are no
    cooling/summer-meal help-type codes in config.py, so those
    sections require explicit words, exclude cooling-bill help, and
    are never marked confirmed.  Even a confirmed winter row has
    ``call_first=True``: weather and capacity are not in this data.
    """
    day = _today(today)
    groups = {"winter_confirmed": [], "winter_call_to_confirm": [],
               "cooling": [], "summer_meals": []}
    for row in rows or []:
        if not _publicish(row):
            continue
        if _is_winter(row):
            key = ("winter_confirmed" if idmod.season_confirmed(row)
                   else "winter_call_to_confirm")
            groups[key].append(_calendar_entry(row, day, key))
        text = _lower(row, "name", "description", "eligibility",
                      "hours", "season_dates", "season_status")
        if _COOLING.search(text):
            groups["cooling"].append(
                _calendar_entry(row, day, "cooling"))
        if _SUMMER_MEALS.search(text):
            groups["summer_meals"].append(
                _calendar_entry(row, day, "summer_meals"))
    for entries in groups.values():
        entries.sort(key=lambda e: (e["state"], e["county"],
                                    e["name"].lower()))
    return {
        "as_of": day.isoformat(),
        "groups": groups,
        "counts": {key: len(value) for key, value in groups.items()},
        "note": ("Published season words only — not live beds, "
                 "weather activation, or a promise a site is open. "
                 "Call before sending anyone. Cooling and summer "
                 "meals have no directory help-type code yet, so "
                 "only explicit listing words are shown and every "
                 "one is call-to-confirm."),
    }


def season_groups(rows, today=None):
    """Alias-shaped convenience for callers that only need groups."""
    return calendar_entries(rows, today)["groups"]


# ---------------------------------------------------------------------------
# 60-second frontline modes
# ---------------------------------------------------------------------------

_FILTER_WARNING = (
    "Suggested filters are optional narrowing, not the default "
    "search: referral and barrier fields are sparse, and unknown "
    "must never hide a real listing from a frontline worker.")

# Situation slugs are the real keys in situations.py; help types and
# referral codes are the real config.py / indepth.py codes.  Tests
# import those modules and fail if a slug/code drifts.
MODES = {
    "patrol": {
        "slug": "patrol", "title": "Patrol / sheriff",
        "who": "Police, sheriff, dispatch",
        "situation_slugs": ["homeless-at-2am",
                            "dv-fleeing-tonight",
                            "dv-wont-go-to-shelter",
                            "sexual-assault",
                            "human-trafficking",
                            "mental-health-crisis",
                            "suicidal-adult",
                            "suicidal-teen",
                            "child-left-at-scene",
                            "dementia-wandering",
                            "missing-person",
                            "intoxicated-tonight",
                            "living-in-car",
                            "stranded-traveler",
                            "stranded-no-phone-id",
                            "couple-pet-intoxicated",
                            "veteran-homeless",
                            "extreme-heat-cold",
                            "evicted-today",
                            "house-fire",
                            "flood-storm-disaster",
                            "older-person-no-heat"],
        "help_types": ["emergency_shelter", "winter_shelter",
                       "warming_station", "domestic_violence",
                       "crisis_suicide_help",
                       "emergency_financial_help", "transportation"],
        "suggested_filters": {"referral": "police", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger or medical trouble first: 911 and agency policy.",
            "Check Coordinated Entry and the listing's published "
            "route before driving anywhere.",
            "Call and ask last intake, ID, record, couples, pets, "
            "wheelchair access, and whether an officer may bring "
            "the person in.",
            "Print or write the plan down; do not put a domestic-"
            "violence address on paper.",
        ],
    },
    "ems": {
        "slug": "ems", "title": "EMS / fire",
        "who": "EMS, fire, community paramedicine",
        "situation_slugs": ["overdose-survivor",
                            "homeless-at-2am",
                            "older-person-no-heat",
                            "suicidal-teen",
                            "suicidal-adult",
                            "mental-health-crisis",
                            "detox-wanted-now",
                            "detox-no-bed-tonight",
                            "oxygen-power-outage",
                            "medical-equipment-broke",
                            "extreme-heat-cold",
                            "dementia-wandering",
                            "elder-abuse-neglect",
                            "no-medicine",
                            "intoxicated-tonight",
                            "medical-respite"],
        "help_types": ["detox", "addiction_treatment",
                       "crisis_suicide_help",
                       "gas_heating_cooling_help", "power_bill_help",
                       "warming_station", "emergency_shelter",
                       "medical_care"],
        "suggested_filters": {"referral": "ems", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Clinical protocol and medical danger come first; this "
            "directory is not medical advice.",
            "Call intake with the real medical picture before "
            "promising a shelter, detox, or warming place.",
            "Ask about after-hours intake, wheelchair/medical "
            "limits, medicine, and drop-off.",
            "Leave a printed next step where policy allows.",
        ],
    },
    "jail-release": {
        "slug": "jail-release", "title": "Jail release / reentry",
        "who": "Jail, reentry, probation",
        "situation_slugs": ["jail-release-nothing",
                            "homeless-at-2am",
                            "criminal-record",
                            "reentry-housing-denied",
                            "sex-offender-housing",
                            "no-id-documents",
                            "no-medicine",
                            "no-phone",
                            "benefits-cut-no-income",
                            "benefits-denied-appeal",
                            "pet-safekeeping",
                            "sober-living-fees",
                            "starting-a-job"],
        "help_types": ["reentry", "emergency_shelter",
                       "winter_shelter", "clothing", "hot_meals",
                       "transportation", "id_documents",
                       "public_benefits", "employment"],
        "suggested_filters": {"referral": "jail", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Sleep tonight first; call and ask record, ID, sobriety, "
            "and last-intake rules out loud.",
            "Use Coordinated Entry where the listing says the system "
            "controls intake.",
            "Print food, clothes, ride, ID, benefits, and work steps "
            "for a person who may have no phone.",
            "Do not record client details in Verified Aid.",
        ],
    },
    "er-discharge": {
        "slug": "er-discharge", "title": "ER / hospital discharge",
        "who": "ER and discharge staff, social workers",
        "situation_slugs": ["hospital-discharge-no-home",
                            "overdose-survivor",
                            "older-person-no-heat",
                            "no-medicine",
                            "medical-equipment-broke",
                            "oxygen-power-outage",
                            "disabled-wheelchair",
                            "cancer-no-insurance",
                            "no-insurance",
                            "pregnant-no-care",
                            "medical-respite",
                            "pet-safekeeping",
                            "caregiver-breaking-point",
                            "guardianship-and-decisions",
                            "senior-alone"],
        "help_types": ["emergency_shelter", "home_health",
                       "medical_care", "pharmacy_prescription_help",
                       "transportation", "public_benefits",
                       "family_support_case_management"],
        "suggested_filters": {"referral": "hospital", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Call with oxygen, wounds, wheelchair, medicine, and "
            "follow-up needs; a shelter mat is not medical respite.",
            "Ask who accepts hospital referrals and what papers must "
            "travel with the patient.",
            "Arrange the ride and pharmacy stop before discharge.",
            "Clinical judgment and hospital policy decide whether "
            "discharge to that place is safe.",
        ],
    },
    "school": {
        "slug": "school", "title": "Teachers / school",
        "who": "Teachers, school social workers, counselors, "
               "school nurses, family liaisons",
        "situation_slugs": ["suicidal-teen",
                            "child-left-at-scene",
                            "homeless-at-2am",
                            "school-kid-homeless",
                            "family-with-kids",
                            "baby-supplies",
                            "teen-runaway",
                            "lgbtq-youth",
                            "child-removed-cps",
                            "pregnant-no-care",
                            "no-food-today",
                            "mental-health-crisis",
                            "child-with-disability",
                            "kinship-caregiver",
                            "glasses-and-vision",
                            "aging-out-foster-care",
                            "immigrant-refugee-family"],
        "help_types": ["crisis_suicide_help", "youth_services",
                       "family_support_case_management",
                       "food_pantry_groceries", "clothing",
                       "childcare", "diapers_baby_supplies",
                       "holiday_school_supplies", "public_benefits"],
        "suggested_filters": {"referral": "school", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "School policy, guardian rules, and mandated reporting "
            "come first; danger now means 911, crisis means 988.",
            "Call local youth/family listings and ask age, guardian, "
            "and referral rules.",
            "Cover tonight's food, sleep, clothes, and ride before "
            "longer paperwork.",
            "Give the family a printed plan with no client record "
            "stored in Verified Aid.",
        ],
    },
    "library": {
        "slug": "library", "title": "Library / front desk",
        "who": "Librarians, clerks, churches, small nonprofits",
        "situation_slugs": ["homeless-at-2am",
                            "stranded-traveler",
                            "older-person-no-heat",
                            "jail-release-nothing",
                            "no-phone",
                            "no-food-today",
                            "benefits-cut-no-income",
                            "everyday-help",
                            "scam-account-emptied",
                            "no-id-documents",
                            "benefits-denied-appeal",
                            "naloxone-and-supplies"],
        "help_types": ["emergency_shelter", "warming_station",
                       "hot_meals", "food_pantry_groceries",
                       "public_benefits", "id_documents",
                       "phone_internet_help", "employment",
                       "information_referral"],
        # indepth.REFERRAL_SOURCES has no library code.  Blank is
        # honest; inventing a filter code would match nothing.
        "suggested_filters": {"referral": "", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Ask what is needed first: sleep, food, warmth, a ride, "
            "benefits, ID, or a phone.",
            "Call the listing together if the person agrees; do not "
            "promise a bed, funds, or eligibility.",
            "Route benefits to the official NC/VA door and local DSS.",
            "Print the plan so it survives a dead phone.",
        ],
    },
    "peer-support": {
        "slug": "peer-support", "title": "Peer support / recovery",
        "who": "Certified peer support specialists, recovery coaches, "
               "outreach workers",
        "situation_slugs": ["overdose-survivor",
                            "detox-wanted-now",
                            "detox-no-bed-tonight",
                            "mental-health-crisis",
                            "suicidal-adult",
                            "homeless-at-2am",
                            "no-medicine",
                            "living-in-car",
                            "person-with-dog",
                            "naloxone-and-supplies",
                            "sober-living-fees",
                            "veteran-crisis"],
        "help_types": ["detox", "addiction_treatment",
                       "recovery_housing_support",
                       "crisis_suicide_help", "mental_health",
                       "support_groups", "emergency_shelter"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger or an overdose now means 911; a suicide crisis "
            "means 988 and your agency policy.",
            "Call first and ask about a bed today, intake hours, "
            "withdrawal care, medicine, ID, and cost.",
            "Do not promise a bed, a ride, or that a program will "
            "say yes; write down what the place actually said.",
            "Give a printed next step with no domestic-violence "
            "address on it, and store no client record in Verified Aid.",
        ],
    },
    "social-worker": {
        "slug": "social-worker", "title": "Social worker / case manager",
        "who": "DSS and nonprofit social workers, case managers, "
               "family support workers",
        "situation_slugs": ["family-with-kids",
                            "evicted-today",
                            "benefits-cut-no-income",
                            "senior-alone",
                            "no-id-documents",
                            "utility-cut-off",
                            "no-food-today",
                            "no-water",
                            "condemned-home",
                            "child-removed-cps",
                            "elder-abuse-neglect",
                            "dementia-wandering",
                            "pregnant-no-care",
                            "immigrant-refugee-family",
                            "criminal-record",
                            "hospital-discharge-no-home",
                            "death-no-money",
                            "after-a-death",
                            "deposit-and-fees",
                            "behind-on-rent",
                            "benefits-denied-appeal",
                            "guardianship-and-decisions",
                            "kinship-caregiver",
                            "aging-out-foster-care",
                            "caregiver-breaking-point",
                            "child-with-disability",
                            "supervised-visitation",
                            "veteran-benefits",
                            "belongings-storage",
                            "medical-respite"],
        "help_types": ["family_support_case_management",
                       "public_benefits", "rental_assistance",
                       "power_bill_help", "id_documents",
                       "emergency_shelter", "legal_aid",
                       "food_benefits"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger now means 911; a suicide crisis means 988, "
            "along with mandated reporting and agency policy.",
            "Cover tonight first, then call each place and ask who "
            "qualifies, what papers are needed, and the deadline.",
            "Do not promise money, housing, benefits, or eligibility; "
            "the place that runs the program decides.",
            "Hand over a printed plan with no domestic-violence "
            "address on it, and store no client record in Verified Aid.",
        ],
    },
    "victim-advocate": {
        "slug": "victim-advocate", "title": "Victim advocate",
        "who": "Domestic-violence, sexual-assault, and court-based "
               "victim advocates",
        "situation_slugs": ["dv-fleeing-tonight",
                            "dv-wont-go-to-shelter",
                            "sexual-assault",
                            "human-trafficking",
                            "stranded-no-phone-id",
                            "no-id-documents",
                            "benefits-cut-no-income",
                            "pet-in-crisis",
                            "person-with-dog",
                            "pet-safekeeping",
                            "supervised-visitation",
                            "deposit-and-fees"],
        "help_types": ["domestic_violence", "sexual_assault",
                       "human_trafficking", "legal_aid",
                       "emergency_shelter", "crisis_suicide_help",
                       "emergency_financial_help"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger now means 911; a suicide crisis means 988. Ask "
            "what contact is safe before calling or texting anyone.",
            "Call the hotline or program first and let them say how "
            "intake, transport, and a safe meeting place work.",
            "Do not promise a bed, a protective order, compensation, "
            "or a court outcome.",
            "Never write a domestic-violence shelter address on "
            "paper, and store no client record in Verified Aid.",
        ],
    },
    "clergy": {
        "slug": "clergy", "title": "Clergy / church office",
        "who": "Pastors, clergy, church offices, benevolence teams",
        "situation_slugs": ["homeless-at-2am",
                            "stranded-traveler",
                            "utility-cut-off",
                            "no-food-today",
                            "house-fire",
                            "after-a-death",
                            "death-no-money",
                            "suicide-loss",
                            "miscarriage-stillbirth",
                            "no-medicine",
                            "stranded-no-phone-id",
                            "family-with-kids",
                            "senior-alone",
                            "benefits-cut-no-income",
                            "deposit-and-fees",
                            "behind-on-rent",
                            "caregiver-breaking-point"],
        "help_types": ["emergency_financial_help",
                       "food_pantry_groceries", "hot_meals",
                       "power_bill_help", "rental_assistance",
                       "emergency_shelter", "clothing",
                       "burial_funeral_help"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger now means 911; a suicide crisis means 988, even "
            "when the person came in asking only for a bill or food.",
            "Call the listing first, with the person there if they "
            "agree, and ask what help is left and what papers to bring.",
            "Do not promise church funds or another agency's money; "
            "say who decides and when they will answer.",
            "Give a printed plan with no domestic-violence address "
            "on it, and store no client record in Verified Aid.",
        ],
    },
    "veterans": {
        "slug": "veterans", "title": "Veterans services",
        "who": "County veteran service officers, veteran housing "
               "and outreach workers",
        "situation_slugs": ["veteran-homeless",
                            "veteran-crisis",
                            "homeless-at-2am",
                            "mental-health-crisis",
                            "benefits-cut-no-income",
                            "criminal-record",
                            "reentry-housing-denied",
                            "no-id-documents",
                            "veteran-benefits",
                            "deposit-and-fees",
                            "sober-living-fees",
                            "naloxone-and-supplies"],
        "help_types": ["veterans_services", "emergency_shelter",
                       "transitional_housing", "rental_assistance",
                       "mental_health", "public_benefits",
                       "employment", "legal_aid"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger now means 911; a suicide crisis means 988 and "
            "your agency policy.",
            "Sleep tonight first: call and ask about veteran beds, "
            "discharge papers, ID, record, and last intake.",
            "Do not promise VA benefits, a voucher, or housing; "
            "the VA and the housing program decide.",
            "Print the plan with no domestic-violence address on it, "
            "and store no client record in Verified Aid.",
        ],
    },
    "aging-disability": {
        "slug": "aging-disability", "title": "Aging / disability",
        "who": "Area agency on aging, senior center, disability, "
               "and caregiver support workers",
        "situation_slugs": ["older-person-no-heat",
                            "senior-alone",
                            "disabled-wheelchair",
                            "no-medicine",
                            "no-ride",
                            "elder-abuse-neglect",
                            "dementia-wandering",
                            "everyday-help",
                            "sensory-accessibility",
                            "deaf-blind-crisis",
                            "medical-equipment-broke",
                            "oxygen-power-outage",
                            "guardianship-and-decisions",
                            "caregiver-breaking-point",
                            "child-with-disability",
                            "benefits-denied-appeal"],
        "help_types": ["seniors_aging_services",
                       "disability_services", "home_health",
                       "caregiver_respite", "transportation",
                       "pharmacy_prescription_help",
                       "home_repair_weatherization", "medical_care"],
        "suggested_filters": {"referral": "agency", "barriers": [],
                              "answers_24_7": False, "drop_off": False},
        "filter_warning": _FILTER_WARNING,
        "steps": [
            "Danger, no heat in dangerous cold, or a medical "
            "emergency means 911; a suicide crisis means 988.",
            "Call first and ask about wheelchair access, home visits, "
            "rides, medicine, meals, and how long the wait is.",
            "Do not promise home care, repairs, a ride, or benefits; "
            "write down what each place actually said.",
            "Leave a large-print plan with no domestic-violence "
            "address on it, and store no client record in Verified Aid.",
        ],
    },
}


def mode_by_slug(slug):
    """A copy of one mode, or ``None`` for an unknown slug."""
    mode = MODES.get(str(slug or "").strip().lower())
    if mode is None:
        return None
    copy = dict(mode)
    copy["situation_slugs"] = list(mode["situation_slugs"])
    copy["help_types"] = list(mode["help_types"])
    copy["steps"] = list(mode["steps"])
    copy["suggested_filters"] = dict(mode["suggested_filters"])
    copy["suggested_filters"]["barriers"] = list(
        mode["suggested_filters"]["barriers"])
    return copy


# ---------------------------------------------------------------------------
# Change alerts (listing facts only; no client info, no sending)
# ---------------------------------------------------------------------------

CHANGE_FIELDS = (
    "name", "phone", "after_hours_phone", "referral_phone", "hours",
    "intake_hours", "status", "season_status", "season_dates",
    "temp_threshold", "check_in_time", "last_intake",
    "funding_status", "website",
)
_CHANGE_LABELS = {
    "name": "name", "phone": "phone",
    "after_hours_phone": "after-hours phone",
    "referral_phone": "referral phone", "hours": "hours",
    "intake_hours": "intake hours", "status": "listing status",
    "season_status": "season status", "season_dates": "season dates",
    "temp_threshold": "temperature rule",
    "check_in_time": "check-in time", "last_intake": "last intake",
    "funding_status": "dated funding note", "website": "website",
}


def listing_key(row):
    """Stable snapshot key.

    Database ``id`` wins, which is what makes name/phone changes
    detectable.  Seed rows without an id fall back to the seed's
    name+phone+county+state identity; with that fallback a name or
    phone change honestly appears as one removed and one added row,
    because there is no stable identity to prove they are the same.
    """
    row_id = idmod.field(row, "id")
    if row_id not in (None, ""):
        return "id:%s" % row_id
    return "seed:%s|%s|%s|%s" % (
        _text(row, "name").lower(), _text(row, "phone"),
        _text(row, "county").lower(), _text(row, "state").upper())


def snapshot_listing(row):
    """One address-free, JSON-friendly listing snapshot."""
    snap = _safe_listing(row)
    snap["key"] = listing_key(row)
    for field in CHANGE_FIELDS:
        snap[field] = _text(row, field)
    snap["category"] = _text(row, "category")
    return snap


def snapshot_listings(rows):
    """``{key: snapshot}``; later duplicate keys do not overwrite."""
    out = {}
    for row in rows or []:
        snap = snapshot_listing(row)
        out.setdefault(snap["key"], snap)
    return out


def _change_entry(kind, snap, field=None, old=None, new=None):
    place = ", ".join(p for p in (snap.get("county"), snap.get("state"))
                      if p)
    if kind == "changed":
        summary = "%s (%s): %s changed from %r to %r." % (
            snap.get("name") or "Listing", place,
            _CHANGE_LABELS.get(field, field), old or "", new or "")
    elif kind == "added":
        summary = "%s (%s): new listing." % (
            snap.get("name") or "Listing", place)
    else:
        summary = "%s (%s): listing no longer in the snapshot." % (
            snap.get("name") or "Listing", place)
    return {
        "kind": kind, "key": snap.get("key"), "id": snap.get("id"),
        "name": snap.get("name", ""), "county": snap.get("county", ""),
        "state": snap.get("state", ""), "category": snap.get("category", ""),
        "field": field, "old": old, "new": new, "summary": summary,
    }


def diff_snapshots(old, new):
    """County change entries between two ``snapshot_listings`` maps.

    Whitespace-only edits are not changes (snapshots strip text).
    ``last_checked`` and ``source`` are intentionally not alert
    fields: re-checking a listing should not spam a county feed.
    """
    old, new = old or {}, new or {}
    entries = []
    for key in sorted(set(old) | set(new)):
        if key not in old:
            entries.append(_change_entry("added", new[key]))
        elif key not in new:
            entries.append(_change_entry("removed", old[key]))
        else:
            for field in CHANGE_FIELDS:
                before = str(old[key].get(field) or "").strip()
                after = str(new[key].get(field) or "").strip()
                if before != after:
                    entries.append(_change_entry(
                        "changed", new[key], field, before, after))
    entries.sort(key=lambda e: (e["state"], e["county"],
                                e["name"].lower(), e["kind"],
                                e["field"] or ""))
    return entries


def change_alerts(old_rows, new_rows, state=None, county=None):
    """Diff two row sets, optionally keeping one state/county.

    This only produces entries.  Who subscribes, and any email or
    other sending, belongs to the app and needs its own consent and
    storage design; no client information exists here to send.
    """
    entries = diff_snapshots(snapshot_listings(old_rows),
                             snapshot_listings(new_rows))
    if state:
        entries = [e for e in entries
                   if e["state"].upper() == str(state).strip().upper()]
    if county:
        entries = [e for e in entries
                   if _place_key(e["county"]) == _place_key(county)]
    return entries


# ---------------------------------------------------------------------------
# Proof stats and trust
# ---------------------------------------------------------------------------

STALE_AFTER_DAYS = 90  # the threshold the listing cards already use

NO_PAID_PLACEMENT = (
    "No paid placement: no organization can buy ranking, a badge, "
    "or a better position in Verified Aid. Subscriptions pay for "
    "professional access to the directory; they do not buy where a "
    "listing appears. Listings are ordered by place, fit, published "
    "right-now facts, and the sort the professional chooses.")

CORRECTION_SLA = (
    "Correction promise: Verified Aid aims to review a reported "
    "listing correction within 48 hours of receiving it. Review "
    "means a person checks the report against the organization or "
    "its published source; a change is published only when it can "
    "be verified, and an unsafe or unverifiable change is not "
    "published just to meet the clock. If a listing may send "
    "someone to a locked door tonight, call the organization first "
    "and report it right away.")


def is_stale(row, today=None, after_days=STALE_AFTER_DAYS):
    """True only for a valid ``last_checked`` older than the limit.

    A missing/invalid date is unknown, not proven stale; use
    ``freshness_status`` when that difference must be shown.
    """
    days = idmod.stale_days(row, _today(today))
    return days is not None and days > after_days


def freshness_status(row, today=None, after_days=STALE_AFTER_DAYS):
    days = idmod.stale_days(row, _today(today))
    if days is None:
        return "date_not_recorded"
    if days < 0:
        return "future_date_check_this"
    return "stale" if days > after_days else "current"


def source_date_label(row, today=None):
    """Source + check record in plain words, missing parts named.

    The recorded source is shown as recorded.  A check method is
    never assumed from a website or phone number merely existing.
    """
    source = _text(row, "source")
    checked = _text(row, "last_checked")
    method = idmod.CHECK_METHODS.get(_text(row, "check_method").lower())
    parts = ["Source: " + source if source else "Source not recorded"]
    if method and checked:
        parts.append("%s, last checked %s" % (method, checked))
    elif method:
        parts.append(method + ", check date not recorded")
    elif checked:
        parts.append("Last checked %s (check method not recorded)"
                     % checked)
    else:
        parts.append("Check date and method not recorded")
    status = freshness_status(row, today)
    if status == "stale":
        parts.append("older than %d days — call first" % STALE_AFTER_DAYS)
    elif status == "future_date_check_this":
        parts.append("check date is in the future — verify this record")
    return ". ".join(parts) + "."


def county_proof(rows, today=None):
    """Verifiable counts for the rows a caller says are one county.

    Removed rows are excluded and counted separately.  Every other
    number is a direct count of recorded fields in the supplied
    rows -- no competitor comparison, no hand-check claim, no live
    beds/funds, and no phone check unless method *and* a valid date
    are recorded.  The caller is responsible for passing one
    county's public rows; state/county values found are echoed so a
    mixed input is visible instead of silently mislabeled.
    """
    day = _today(today)
    rows = list(rows or [])
    kept = [row for row in rows if _publicish(row)]
    winter = [row for row in kept if _is_winter(row)]
    barriers = [idmod.barriers_of(row) for row in kept]

    def method_count(method, require_date=False):
        return sum(1 for row in kept
                   if _text(row, "check_method").lower() == method
                   and (not require_date or _checked_date(row)))

    total = len(kept)

    def coverage(count):
        return {"count": count,
                "percent": round(100.0 * count / total, 1) if total else 0.0}

    source = sum(1 for row in kept if _text(row, "source"))
    dated = sum(1 for row in kept if _checked_date(row))
    both = sum(1 for row in kept
               if _text(row, "source") and _checked_date(row))
    return {
        "as_of": day.isoformat(),
        "states": sorted({_text(r, "state") for r in kept
                          if _text(r, "state")}),
        "counties": sorted({_text(r, "county") for r in kept
                            if _text(r, "county")}),
        "total": total,
        "excluded_removed": len(rows) - total,
        "phone_checked_with_date": method_count("phone", True),
        "phone_checked_this_month": sum(
            1 for row in kept
            if _text(row, "check_method").lower() == "phone"
            and _checked_date(row)
            and (_checked_date(row).year, _checked_date(row).month)
            == (day.year, day.month)),
        "website_checked_with_date": method_count("website", True),
        "check_method_not_recorded": sum(
            1 for row in kept
            if _text(row, "check_method").lower()
            not in idmod.CHECK_METHODS),
        "winter_total": len(winter),
        "winter_confirmed": sum(1 for r in winter
                                if idmod.season_confirmed(r)),
        "winter_call_to_confirm": sum(
            1 for r in winter if not idmod.season_confirmed(r)),
        "barriers_filled_listings": sum(1 for b in barriers if b),
        "barrier_fields_filled": sum(len(b) for b in barriers),
        "referral_accepts_filled": sum(
            1 for r in kept if idmod.referral_accepts_of(r)),
        "stale_over_90_days": sum(1 for r in kept if is_stale(r, day)),
        "check_date_missing_or_invalid": total - dated,
        "source_coverage": coverage(source),
        "last_checked_coverage": coverage(dated),
        "source_and_date_coverage": coverage(both),
        "definitions": {
            "phone_checked": ("check_method is recorded as phone and "
                              "last_checked is a valid date"),
            "winter_confirmed": ("season_status plainly confirms this "
                                 "season under indepth.season_confirmed"),
            "stale": "valid last_checked more than 90 days before as_of",
            "scope": ("direct counts of the supplied non-removed "
                      "rows only; no competitor or live-availability "
                      "claim"),
        },
    }


# ---------------------------------------------------------------------------
# Phone-check queue: tonight layer first, oldest first
# ---------------------------------------------------------------------------

def tonight_layer(row):
    """``(tier, reason)`` or ``None`` for the urgent phone-check set.

    Tier 0 winter/warming, 1 emergency shelter, 2 domestic violence
    or 24/7 crisis, 3 hot meals.  A crisis listing counts as 24/7
    only from the explicit field or plain always-open hours, using
    the existing conservative hours parser.
    """
    types = _types(row)
    if types & {"winter_shelter", "warming_station"} or _is_winter(row):
        return 0, "winter shelter / warming"
    if "emergency_shelter" in types and not _is_dv(row):
        return 1, "emergency shelter"
    if _is_dv(row):
        return 2, "domestic violence"
    if "crisis_suicide_help" in types and (
            idmod.clean_yes_no(idmod.field(row, "answers_24_7")) == "yes"
            or idmod.parse_hours(_text(row, "hours")) == "always"):
        return 2, "24/7 crisis"
    if "hot_meals" in types:
        return 3, "hot meals"
    return None


def phone_check_queue(rows, today=None, limit=None,
                      include_recent_phone_checks=False):
    """Address-free phone-check work list, tonight layer first.

    Within a tier: no valid check date first, then oldest
    ``last_checked``, then name.  Non-urgent rows follow as tier 4.
    By default a row already phone-checked within 30 days is left
    out; pass ``include_recent_phone_checks=True`` for a full audit
    order.  Rows with no phone stay in the queue and are flagged
    ``needs_phone_number`` -- hiding them would hide the data gap.
    """
    day = _today(today)
    entries = []
    for row in rows or []:
        if not _publicish(row):
            continue
        checked = _checked_date(row)
        if (not include_recent_phone_checks
                and _text(row, "check_method").lower() == "phone"
                and checked and 0 <= (day - checked).days <= 30):
            continue
        layer = tonight_layer(row)
        tier, reason = layer if layer else (4, "rest of directory")
        entry = _safe_listing(row)
        entry.update({
            "priority_tier": tier,
            "priority_reason": reason,
            "tonight_layer": layer is not None,
            "freshness": freshness_status(row, day),
            "days_since_checked": idmod.stale_days(row, day),
            "needs_phone_number": not bool(_text(row, "phone")),
            "source_date_label": source_date_label(row, day),
        })
        entries.append(entry)
    entries.sort(key=lambda e: (
        e["priority_tier"],
        0 if e["days_since_checked"] is None else 1,
        -(e["days_since_checked"] or 0),
        e["state"], e["county"], e["name"].lower()))
    return entries[:limit] if limit is not None else entries
