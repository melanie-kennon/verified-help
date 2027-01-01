"""Fine-grained "what help does this place offer?" tags.

The broad primary category in config.CATEGORIES stays exactly as
it was. This module adds the second layer Melanie asked for:
every type of help in config.HELP_TYPES, tagged per resource, so
veterans services, rental assistance, power bill help, diapers,
detox and the rest are each listable and filterable even when one
office offers several of them at once.

Tags come from, in order:

1. Codes a research wave supplied and verified itself
   (the stored ``help_types`` field). Those always win.
2. ``derive_help_types`` below: careful phrase rules over the
   row's own name, description and eligibility, plus its primary
   category and audience. Nothing is tagged from outside
   knowledge of an organization, and the rules are deliberately
   conservative -- a phrase has to say the help is offered, not
   merely mention a topic. That means some real services a vague
   description never names will be missed; the fix for those is a
   wave supplying verified codes, not a looser guess here.

Decisions worth knowing before changing a rule:

- Negation is checked per match, so "utilities only, no rental
  assistance", "does not provide rent", "not a food pantry",
  "besides clothes" and "no shelter" do not tag the thing being
  ruled out, while a second, positive mention in the same row
  still counts. Benign negations ("no cost", "no ID needed",
  "no referral required", "cannot afford rent") are stripped
  first so they never suppress a real service.
- 211-style referral lines are tagged information/referral ONLY.
  They list food, rent, utilities, shelter and more because they
  refer to all of it; tagging them with every topic would put a
  phone line at the top of every filter and claim help it does
  not itself give.
- Generic utility/energy bill help IS tagged power bill help,
  unless the text shows the utility is only water/sewer or only
  gas. "Utility assistance", "energy help", LIEAP/LIHEAP and the
  NC Crisis Intervention Program all commonly pay an electric
  bill (LIEAP pays the household's heating source, electric heat
  included), and Melanie wants power bill help findable, so
  hiding those rows behind a generic word would fail the person
  searching. LIEAP/LIHEAP/CIP also get gas/heating/cooling, since
  heating and cooling is what they are for. Weatherization alone
  is home repair/weatherization, never power bill help: sealing a
  house does not pay the bill that is due.
- Audience alone only tags the two selective audiences,
  veterans and immigrants, which researchers mark deliberately
  (a career center with veterans staff, an office serving
  immigrants). Seniors, families, children and disabled are
  tagged on thousands of general rows, so those help types need
  words in the text (senior center, area agency on aging,
  independent living, youth program...) or the filter would be
  useless.
- "VA" is read as Veterans Affairs only in a veterans context
  (VA clinic, VA benefits, VA claims...). In this directory a
  bare VA is far more often Virginia ("Danville, VA") or a payer
  an agency accepts.
- A primary-category default fills in only when the text named
  nothing in that family (a vague food row is a food pantry, a
  dental-only medical row is not also medical care, a hospice is
  not also home health), and never against an explicit "not a
  food pantry" style statement.
- ``other_help`` is used only when nothing else fits, never
  alongside a real type.
- The Dec 30, 2026 kinds (from Melanie's what's-missing
  audit) follow the same rule as every kind above: a phrase
  has to say the help is offered. Two worth knowing.
  Home-delivered meals is a split, not a move: a Meals on
  Wheels row carries ``hot_meals`` AND
  ``home_delivered_meals``, because the person who cannot
  leave home and the person walking to a soup kitchen are
  searching differently for some of the same places. And
  credit counseling is matched on the prepared text's
  "credit advice" / "debt advice" -- the masking above
  rewrites the counseling words so they never tag mental
  health, and the credit rule reads what is really there.

Standard library plus config only; no new dependencies.
"""

import re

from config import HELP_TYPES

# ---------------------------------------------------------------------------
# Small shared helpers
# ---------------------------------------------------------------------------


def _ordered(codes):
    """Codes deduplicated, in config.HELP_TYPES order."""
    wanted = set(codes)
    return [code for code in HELP_TYPES if code in wanted]


def _field(resource, name):
    """resource[name] for a dict or a database row, else None.

    sqlite3.Row and the libsql wrapper in db.py raise IndexError
    for a column that was not selected; a dict raises KeyError.
    A missing field is simply no information, never an error.
    """
    if resource is None:
        return None
    try:
        return resource[name]
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def valid_help_types(raw):
    """Validated help-type codes from a list or comma string.

    Accepts a list/tuple/set of codes, a comma-separated string,
    or None. Unknown codes are dropped, duplicates removed, and
    the result is in config.HELP_TYPES order.
    """
    if raw is None:
        return []
    if isinstance(raw, str):
        parts = raw.split(",")
    elif isinstance(raw, (list, tuple, set)):
        parts = list(raw)
    else:
        return []
    codes = []
    for part in parts:
        if isinstance(part, str):
            code = part.strip().lower()
            if code in HELP_TYPES:
                codes.append(code)
    return _ordered(codes)


# Direct-meal phrases only (not "supplies partner meal
# programs"), used to rescue stored rows whose meal lives in
# intake text or in words the old rules missed ("a meal",
# "bag lunch"). Melanie Dec 10, 2026.
_MEAL_DIRECT = re.compile(
    r"\b(?:bag|sack|boxed|brown[- ]bag|grab[- ]and[- ]go|"
    r"grab[- ]go|to[- ]go|take[- ]?out|carry[- ]?out|packaged)"
    r"\s+(?:lunches|lunch|meals?|dinners?|breakfasts?|"
    r"sandwich\w*)\b|\b(?:soup|meal)\s+(?:truck|van|bus)\b|"
    r"\bmobile\s+(?:meals?|kitchen|soup|lunch|dinner)\b|"
    r"\bsandwich\s+(?:ministry|program|distribution|outreach)\b|"
    r"\b(?:a|an|one|free|hot|evening|morning|daily|nightly|"
    r"fellowship|community)\s+(?:hot\s+)?meal\b|"
    r"\bmeal\s+(?:is\s+)?(?:served|provided|offered|included|"
    r"distribution|ministry)\b|\bhot\s+meals?\b|"
    r"\bsoup\s+kitchen\b|\bcommunity\s+(?:meals?|table|"
    r"kitchen|dining|lunch|dinner)\b|"
    r"\b(?:free\s+)?(?:hot\s+)?(?:lunch|dinner|supper|"
    r"breakfast)\s+(?:is\s+)?(?:served|provided|offered|daily|"
    r"every|monday|tuesday|wednesday|thursday|friday|saturday|"
    r"sunday|at \d)\b|\bserv\w+\s+(?:a\s+|the\s+)?"
    r"(?:free\s+)?(?:hot\s+)?(?:monday\s+|tuesday\s+|"
    r"wednesday\s+|thursday\s+|friday\s+|saturday\s+|"
    r"sunday\s+)?(?:lunch|dinner|supper|breakfast|meal)\b|"
    r"\b(?:lunch|dinner|breakfast)\s+(?:service|ministry|"
    r"program)\b|\bfree\s+(?:meals|lunch|dinner|breakfast)\b")


def _direct_meal(resource):
    if _211_NAME.search(str(_field(resource, "name") or "")):
        return False
    text = " ".join(str(_field(resource, f) or "") for f in
                    ("name", "description", "eligibility",
                     "intake_how", "intake_process")).lower()
    return bool(text) and _has(_prepare(text), _MEAL_DIRECT)


# help_type_list is a pure read of eight of a listing's own
# fields: between them, the stored-tag path, the trigger-word
# scans, _direct_meal and derive_help_types read nothing else
# (help_types, name, category, description, audience,
# eligibility, intake_how, intake_process). A page that renders
# a whole county asks for the same listing's types again and
# again -- is it winter, what help does it offer, does it match
# this need -- and each fresh answer used to re-run the whole
# rule engine, which is most of why big pages were slow. So
# answers are remembered by the exact field values they were
# read from: same values, same answer, always. When the daily
# checker (or any edit) changes one of those fields, the key
# changes with it and the listing is read fresh -- a stale
# answer can never outlive the words it came from. The cache
# holds only the site's own public listing data, never anything
# about a user, and it is capped so it cannot grow forever.
_LIST_KEY_FIELDS = ("help_types", "name", "category",
                    "description", "audience", "eligibility",
                    "intake_how", "intake_process")
_LIST_CACHE = {}
_LIST_CACHE_LIMIT = 50000


def help_type_list(resource):
    """The help types to show for a resource.

    Remembered per exact listing content -- see the note above
    _LIST_KEY_FIELDS. Callers get their own copy of the list,
    so nobody can change the remembered answer by accident.
    """
    try:
        key = tuple(_field(resource, name)
                    for name in _LIST_KEY_FIELDS)
        hash(key)
    except Exception:  # noqa: BLE001 - odd input: just compute
        return _help_type_list_fresh(resource)
    cached = _LIST_CACHE.get(key)
    if cached is not None:
        return list(cached)
    result = _help_type_list_fresh(resource)
    if len(_LIST_CACHE) >= _LIST_CACHE_LIMIT:
        _LIST_CACHE.clear()
    _LIST_CACHE[key] = result
    return list(result)


def _help_type_list_fresh(resource):
    """The help types to show for a resource, worked out fresh.

    Stored (wave-supplied or backfilled) codes win when they are
    present and valid; otherwise the tags are derived from the
    row itself, so a row nobody has backfilled yet is still
    tagged correctly on the page.
    """
    stored = valid_help_types(_field(resource, "help_types"))
    if stored:
        # Winter, hard-to-find, and Dec 10 blanket/outreach/WiFi
        # codes are newer than many stored tags. A stored row
        # whose own words plainly carry one gains it on read, so
        # that help is findable before any re-tag runs. No other
        # stored tag is changed.
        text = " ".join(str(_field(resource, f) or "") for f in
                        ("name", "description", "eligibility",
                         "intake_how")).lower()
        if any(w in text for w in (
                "winter", "warming", "white flag", "code blue",
                "overflow", "cold", "hypothermia", "seasonal",
                "second chance", "second-chance", "expungement",
                "respite", "child care subsidy", "childcare subsidy",
                "fair chance", "fair-chance", "nonprofit", "churches",
                "blanket", "sleeping bag", "tent", "tarp", "coat",
                "hats", "gloves", "mittens", "scarves", "socks",
                "hand warmer", "warm gear", "outreach",
                "wi-fi", "wifi", "wireless internet", "computer",
                "charging", "outlet")):
            extra = [c for c in derive_help_types(resource)
                     if c in ("winter_shelter", "warming_station",
                              "second_chance_housing",
                              "grants_nonprofits_churches",
                              "caregiver_respite", "expungement",
                              "childcare_subsidy",
                              "fair_chance_employment",
                              "blankets_warm_gear", "street_outreach",
                              "wifi_computers_charging")]
            if extra:
                stored = _ordered(set(stored) | set(extra))
        # The Dec 25, 2026 add-everything types are newer than
        # the stored tags too. Same deal: a stored row whose own
        # words plainly carry one of them gains it on read. The
        # trigger words only open the door -- the tight
        # derivation rules above still decide.
        if any(w in text for w in (
                "medical respite", "recuperative care",
                "warm line", "warmline", "quitline",
                "quit smoking", "smoking cessation",
                "gambling", "family planning", "birth control",
                "eating disorder", "car seat",
                "ronald mcdonald", "fisher house",
                "hospitality house", "representative payee",
                "kinship", "assistive technology",
                "hiv testing", "hiv test", "ryan white",
                "service dog", "service animal",
                "storage unit", "hotel voucher", "motel voucher",
                "gas voucher", "incarcerated parent")):
            extra = [c for c in derive_help_types(resource)
                     if c in ("medical_respite", "peer_warmline",
                              "quit_smoking_help", "gambling_help",
                              "family_planning",
                              "eating_disorder_help", "car_seat_help",
                              "hospital_lodging",
                              "representative_payee", "kinship_care",
                              "assistive_technology",
                              "hiv_aids_services",
                              "service_animal_help", "storage_help",
                              "emergency_vouchers",
                              "incarcerated_families")]
            if extra:
                stored = _ordered(set(stored) | set(extra))
        # The kids-with-disabilities type (added Dec 25,
        # 2026) is newer than the stored tags too. Same
        # deal: trigger words open the door, and the tight
        # derivation rules decide -- the row's own words
        # must say the help is for disabled children.
        if any(w in text for w in (
                "early intervention", "children with disabilities",
                "child find", "special needs",
                "special education", "disabled child",
                "infant & toddler", "infant and toddler",
                "babynet", "birth to three")):
            extra = [c for c in derive_help_types(resource)
                     if c in ("kids_with_disabilities",)]
            if extra:
                stored = _ordered(set(stored) | set(extra))
        # The Dec 30, 2026 kinds (Melanie, from the
        # what's-missing audit) are newer than the stored
        # tags too. Same deal: trigger words open the door,
        # the tight derivation rules decide -- a library
        # whose own words offer a notary, an aging agency
        # whose own words offer Medicare counseling, a
        # Meals on Wheels row gaining its delivered-meals
        # tag while keeping its meals tag.
        if any(w in text for w in (
                "notary", "shiip", "vicap",
                "medicare counsel", "health insurance counsel",
                "senior health insurance",
                "meals on wheels", "meals-on-wheels",
                "home-delivered", "delivered meal",
                "meal delivery", "haircut", "barber",
                "mediation", "mediator",
                "credit counsel", "credit advice",
                "debt advice", "debt management",
                "mentor", "community service",
                "navigator", "marketplace enroll",
                "certified application counselor")):
            extra = [c for c in derive_help_types(resource)
                     if c in ("home_delivered_meals",
                              "medicare_counseling",
                              "health_insurance_enrollment",
                              "credit_counseling", "mediation",
                              "community_service_placement",
                              "youth_mentoring", "notary_help",
                              "haircuts")]
            if extra:
                stored = _ordered(set(stored) | set(extra))
        extra = set()
        if "hot_meals" not in stored and _direct_meal(resource):
            extra.add("hot_meals")
        # A domestic-violence row is always findable as domestic
        # violence, even if stored tags only said sexual assault.
        if (_field(resource, "category") or "") == "domestic_violence":
            extra.add("domestic_violence")
        return _ordered(set(stored) | extra) if extra else stored
    return derive_help_types(resource)


# ---------------------------------------------------------------------------
# Text preparation: benign negations and known false friends
# ---------------------------------------------------------------------------

# "No cost / no ID needed / cannot afford rent" must not read as
# ruling a service out. Each substitution keeps the meaning the
# rules below need ("cannot afford" becomes a request for help).
_BENIGN = [
    (r"\bnot[- ]for[- ]profit\b", "nonprofit"),
    (r"\b(?:cannot|can't|can not|couldn't|unable to|not able to|"
     r"struggling to|having trouble|trouble)\s+"
     r"(?:afford|pay|cover|meet)\b",
     "needs help paying"),
    (r"\bno[- ](?:cost|charge|fee|fees|id|appointment|referral|"
     r"insurance|income|questions|walk[- ]?ins?|paperwork|"
     r"documentation|proof|one turned away|place to sleep|home)\b",
     "free"),
    (r"\bwithout\s+(?:charge|cost|insurance|an appointment|"
     r"a referral|regard)\b", "free"),
    (r"\b(?:is|are|was|were)?\s*not\s+(?:required|needed|"
     r"necessary|just|only|always)\b", " "),
    (r"\b(?:does|do|did)\s+not\s+(?:require|need|charge)\b", " "),
    (r"\bno\s+(?:referral|appointment|id|insurance)\s+"
     r"(?:is\s+)?(?:needed|required)\b", "free"),
    (r"\bnever\s+turned\s+away\b", "welcome"),
    (r"\bexcept\s+(?:on\s+)?holidays\b|\bclosed\s+(?:on\s+)?"
     r"holidays\b", " "),
    (r"\bregardless\s+of\b[^.;]{0,40}", " "),
]

# Phrases whose keywords mean something else. The replacement
# keeps the honest part (housing advice, pet supplies) and drops
# the word that would mistag the row (clinical counseling, a
# shelter for people, a food pantry).
_MASKED = [
    (r"\b(housing|credit|career|debt|financial|nutrition|"
     r"mobility|options|benefits|employment|job|college|"
     r"academic|guidance|homebuyer|pre[- ]purchase)\s+counseling\b",
     r"\1 advice"),
    (r"\b(physical|occupational|speech|respiratory|massage|"
     r"recreational)\s+therapy\b", r"\1 rehab"),
    (r"\bmedication\s+(?:management|reminders?)\b", "medication"),
    (r"\b(?:animal|pet)\s+shelter\b", "pet help facility"),
    (r"\bshelter\s+(?:pets|animals|in[- ]place)\b", "pet help"),
    (r"\btax\s+shelter\b", " "),
    (r"\b(necessity|necessities|diaper|pet|hygiene|baby|"
     r"clothing)\s+pantry\b", r"\1 supplies"),
    (r"\bveterans?\s+(?:day|park|memorial)\b", " "),
    (r"\bgas\s+(?:vouchers?|cards?|money)\b", "transport fuel voucher"),
    (r"\bmeal\s+(?:preparation|planning|prep)\b", "cooking"),
    (r"\bfood\s+(?:for\s+thought|insecurity|desert)\b", "need"),
    (r"\bclothing\s+optional\b", " "),
    # A child-care subsidy rulebook line ("children with
    # special needs under 18" get the subsidy longer) is
    # an age limit, not a disability service. Masking it
    # keeps subsidy desks out of the kids-with-disabilities
    # type while leaving their subsidy tags alone.
    (r"\bchildren\s+with\s+special\s+needs\s+under\s+"
     r"(?:age\s+)?18\b", "children under 18"),
    (r"\bchildren\s+with\s+special\s+needs\s+at\s+or\s+"
     r"below\b", "children at or below"),
    (r"\blegal\s+(?:name|residents?|guardian)\b", " "),
    (r"\bjob\s+(?:title|description|openings?\s+at)\b", " "),
    (r"\bcrisis\s+(?:pregnancy)\b", "pregnancy"),
    # Mentoring for grown men or women (a fathers' group, a
    # women's shelter program) is real mentoring, but it is
    # not youth mentoring; masking it here keeps those rows
    # out of the youth type while leaving the words readable
    # for every other rule.
    (r"\b(?:men's|mens|women's|womens)\s+mentoring\b",
     "adult guidance"),
]

_BENIGN_RE = [(re.compile(p), r) for p, r in _BENIGN]
_MASKED_RE = [(re.compile(p), r) for p, r in _MASKED]


def _prepare(text):
    text = text.lower().replace("’", "'").replace("‘", "'")
    text = text.replace("–", "-").replace("—", "-")
    for pattern, replacement in _BENIGN_RE + _MASKED_RE:
        text = pattern.sub(replacement, text)
    return text


# A negation close before a match, in the same clause, rules that
# one mention out. Commas do not end the clause, so "does not
# provide rent, utilities or food" rules out the whole list; a
# full stop, semicolon or "but" does, so "no walk-ins; rental
# assistance by phone" still counts.
_NEGATION = re.compile(
    r"\b(?:no|not|never|without|besides|except|excluding|"
    r"doesn't|don't|didn't|isn't|aren't|wasn't|cannot|can't|"
    r"unable|neither|nor|instead of|rather than|"
    r"no longer)\b")
_CLAUSE_BREAK = re.compile(r"[.;]|\bbut\b|\bhowever\b")
# "... is not available / not offered" after the match. "Not
# always available" was already stripped above: a fund that runs
# out is still a real service.
_NEGATED_AFTER = re.compile(
    r"^\s*(?:is|are|was|were)?\s*(?:not|no longer|never)\s+"
    r"(?:available|offered|provided|accepted|open)\b"
    r"|^\s*(?:is|are)\s+(?:unavailable|closed|discontinued)\b")


def _negated(text, match):
    """True when this one match is ruled out by its own clause."""
    before = text[max(0, match.start() - 55):match.start()]
    breaks = list(_CLAUSE_BREAK.finditer(before))
    if breaks:
        before = before[breaks[-1].end():]
    if _NEGATION.search(before):
        return True
    return bool(_NEGATED_AFTER.search(
        text[match.end():match.end() + 35]))


def _has(text, pattern):
    """True when pattern matches text at least once, un-negated."""
    return any(not _negated(text, m) for m in pattern.finditer(text))

# ---------------------------------------------------------------------------
# Phrase rules, one entry per help type
# ---------------------------------------------------------------------------
# Patterns run over lowercased, prepared text. Prefer a phrase
# that says help is offered ("rental assistance", "help with
# rent, power and water bills") over a bare topic word, except
# where the bare word is itself the service (shelter, hospice,
# eviction, diapers).

_HELP = r"(?:help|assistance|aid|support|funds?|funding|payments?|grants?|vouchers?|relief)"
_LIST = r"\s*(?:,|and|&|/|or)\s*"

_RULES = {
    "food_pantry_groceries": (
        r"\bfood\s+(?:pantry|pantries|bank|box|boxes|distribution|"
        r"closet|shelf|assistance|help|aid|program|ministry|"
        r"services|pantry and)\b",
        r"\b(?:pantry|pantries)\b[^.;]{0,25}\bfood\b",
        r"\bgroceries\b|\bgrocery\s+(?:program|distribution|help|"
        r"assistance|store|ministry)\b",
        r"\b(?:emergency|free|fresh)\s+food\b",
        r"\bdistribut\w+\s+food\b|\bfood\s+for\s+(?:families|"
        r"neighbors|residents|people|anyone)\b",
        r"\bmobile\s+(?:food|pantry)\b|\bproduce\s+distribution\b",
        r"\bfood" + _LIST + r"(?:clothing|clothes|rent|utilit|"
        r"hygiene|household|diapers|meals)\b",
        r"\b(?:clothing|hygiene|household items)" + _LIST + r"food\b",
        r"\btefap\b|\bcommodity\s+(?:food|distribution)\b",
    ),
    "hot_meals": (
        r"\bhot\s+meals?\b|\bsoup\s+kitchen\b",
        r"\bcommunity\s+(?:meals?|dining|kitchen|breakfast|lunch|"
        r"dinner|supper)\b",
        r"\bcongregate\s+meals?\b|\bmeals\s+on\s+wheels\b|"
        r"\bhome[- ]delivered\s+meals?\b|\bmeal\s+(?:delivery|"
        r"program|site|service)\b",
        r"\b(?:free|daily|weekday|nutritious)\s+"
        r"(?:meals?|breakfast|lunch|dinner|supper)\b",
        r"\bserv\w+\s+(?:hot\s+)?(?:meals|breakfast|lunch|dinner|"
        r"supper)\b",
        r"\bmeals\b",
        r"\bdining\s+(?:room|hall)\b|\bfeeding\s+program\b",
        # Melanie Dec 10, 2026: any meal in any form counts --
        # bag/sack lunch, soup truck, mobile, grab-and-go.
        r"\b(?:bag|sack|boxed|brown[- ]bag|grab[- ]and[- ]go|"
        r"grab[- ]go|to[- ]go|take[- ]?out|carry[- ]?out|packaged)"
        r"\s+(?:lunches|lunch|meals?|dinners?|breakfasts?|"
        r"sandwich\w*)\b",
        r"\b(?:soup|meal)\s+(?:truck|van|bus)\b|"
        r"\bmobile\s+(?:meals?|kitchen|soup|lunch|dinner)\b|"
        r"\bsandwich\s+(?:ministry|program|distribution|"
        r"outreach)\b|\bpeanut butter\b[^.;]{0,30}"
        r"\b(?:sandwich|lunch)\b",
        r"\b(?:a|an|one|free|hot|evening|morning|daily|nightly|"
        r"fellowship|community)\s+(?:hot\s+)?meal\b|"
        r"\bmeal\s+(?:is\s+)?(?:served|provided|offered|"
        r"included|distribution|ministry)\b",
        r"\b(?:free\s+)?(?:hot\s+)?(?:lunch|dinner|supper|"
        r"breakfast)\s+(?:is\s+)?(?:served|provided|offered|"
        r"daily|every|monday|tuesday|wednesday|thursday|friday|"
        r"saturday|sunday|at \d)\b",
        r"\bserv\w+\s+(?:a\s+|the\s+)?(?:free\s+)?"
        r"(?:hot\s+)?(?:monday\s+|tuesday\s+|wednesday\s+|"
        r"thursday\s+|friday\s+|saturday\s+|sunday\s+)?"
        r"(?:lunch|dinner|supper|breakfast|meal)\b",
        r"\b(?:lunch|dinner|breakfast)\s+"
        r"(?:service|ministry|program)\b|"
        r"\bcommunity\s+table\b",
    ),
    "food_benefits": (
        r"\bsnap\b(?![- ]eligible)|\bfood\s+stamps\b",
        r"\bwic\b|\bwomen,?\s+infants,?\s+and\s+children\b",
        r"\bfood\s+and\s+nutrition\s+services\b|"
        r"\bsupplemental\s+nutrition\b",
        r"\bebt\b|\bsummer\s+ebt\b|\bcsfp\b",
        r"\bfood\s+benefits\b|\bnutrition\s+benefits\b|"
        r"\bfree\s+(?:and\s+reduced|school)\s+(?:lunch|meals)\b",
    ),
    "clothing": (
        r"\bclothing\b|\bclothes\b",
        r"\bthrift\s+(?:store|shop)\b",
        r"\b(?:shoes|winter\s+coats|coats\s+for|school\s+uniforms|"
        r"work\s+uniforms)\b",
        r"\bdress\s+for\s+success\b",
    ),
    "emergency_shelter": (
        r"\bshelter\b",
        r"\bemergency\s+housing\b|\bcrisis\s+housing\b",
        r"\bwhite\s+flag\b",
        r"\bovernight\s+(?:beds|stay|housing)\b|"
        r"\bcold[- ]weather\s+(?:beds|housing)\b",
        r"\bcoordinated\s+entry\b",
        r"\b(?:drop[- ]in|day|resource)\s+center\s+for\s+people\s+"
        r"experiencing\s+homelessness\b",
    ),
    "winter_shelter": (
        r"\bwinter\s+(?:shelter|beds|housing|overflow|season)\b|"
        r"\bcold[- ]weather\s+(?:shelter|beds|housing|overflow|"
        r"program|plan)\b",
        r"\bwhite\s+flag\b|\bcode\s+blue\b|"
        r"\boverflow\s+(?:shelter|beds|housing)\b",
        r"\bseasonal\s+(?:shelter|beds|housing|overflow)\b|"
        r"\bhypothermia\s+(?:shelter|beds|housing|program|plan)\b",
        r"\bshelter\b[^.;]{0,40}\b(?:below|under)\s+\d{2}\s*"
        r"(?:degrees|f\b|°)",
        r"\b(?:freezing|cold)\s+(?:nights?|weather)\b[^.;]{0,40}"
        r"\b(?:shelter|beds|sleep)\b",
    ),
    "warming_station": (
        r"\bwarming\s+(?:center|centre|station|room|site|shelter|"
        r"space|bus)\b",
        r"\bwarm[- ]up\s+(?:center|centre|station|room|site)\b|"
        r"\bday\s+warming\b",
    ),
    "street_outreach": (
        # A team that goes to the person outside. Bare "outreach"
        # (senior outreach, church outreach, a school outreach
        # team) and a substance-use mobile team with no homeless
        # context are deliberately not this.
        r"\bstreet\s+(?:outreach|medic)\b|"
        r"\bhomeless(?:ness)?\s+outreach\b|"
        r"\bunsheltered\s+outreach\b|\bencampment\s+outreach\b",
        r"\boutreach\s+(?:teams?|workers?|programs?|staff)\b"
        r"[^.;]{0,60}?\b(?:homeless|unsheltered|living\s+outside|"
        r"sleeping\s+outside|on\s+the\s+street|encampments?)\b",
        r"\b(?:homeless|unsheltered|encampment)\b[^.;]{0,40}?"
        r"\boutreach\s+(?:teams?|workers?|programs?)\b",
        r"\boutreach\s+(?:to|for)\b[^.;]{0,40}?\b(?:homeless|"
        r"unsheltered|living\s+outside|sleeping\s+outside|"
        r"on\s+the\s+street)\b",
    ),
    "transitional_housing": (
        r"\btransitional\s+(?:housing|homes?|living|program|"
        r"facility|residence)\b",
        r"\bbridge\s+housing\b|\btransition\s+housing\b",
        r"\btemporary\s+housing\s+(?:program|for|up to)\b",
    ),
    "permanent_affordable_housing": (
        r"\bpermanent\s+(?:supportive\s+)?housing\b|"
        r"\bsupportive\s+housing\b",
        r"\baffordable\s+(?:housing|apartments|homes|rental)\b",
        r"\bpublic\s+housing\b|\bhousing\s+authority\b",
        r"\bincome[- ](?:based|restricted|eligible)\s+"
        r"(?:housing|apartments|rental)\b",
        r"\b(?:low[- ]income|senior|elderly|subsidized|hud|"
        r"project[- ]based|tax[- ]credit)\s+"
        r"(?:housing|apartments|homes)\b",
        r"\bsection\s+8\b|\bhousing\s+choice\s+vouchers?\b",
        r"\bhomeownership\b|\bhabitat\s+for\s+humanity\b",
        r"\brental\s+(?:properties|apartments|housing|units|homes)\b",
        r"\bapartments\s+for\s+(?:seniors|older|low|people|"
        r"households|the elderly)\b",
        r"\brent\s+(?:is\s+)?(?:based\s+on|by)\s+income\b|"
        r"\bbased\s+on\s+income\b[^.;]{0,25}\b(?:rent|housing)\b",
    ),
    "rental_assistance": (
        r"\brent(?:al)?\s+(?:assistance|help|aid|relief|support|"
        r"payments?|subsid\w+|vouchers?|arrears|fund\w*|"
        r"financial|program|deposit)\b",
        r"\b" + _HELP + r"\b[^.;]{0,32}?\brent\b",
        r"\bpay(?:s|ing|ment)?\b[^.;]{0,20}?\brent\b|"
        r"\brent\s+(?:is\s+)?(?:past[- ]due|overdue)\b",
        r"\b(?:past[- ]due|back|overdue|emergency)\s+rent\b",
        r"\brent(?:al)?" + _LIST + r"(?:utilit\w+|mortgage|"
        r"deposits?|electric\w*|power|water|gas|food|clothing|"
        r"housing|fuel|prescriptions?|medications?|moving)\b",
        r"\b(?:utilit\w+|mortgage|electric\w*|power|water|food|"
        r"clothing|fuel|heat\w*|prescriptions?|medications?|"
        r"housing)" + _LIST + r"rent\b",
        r"\bsecurity\s+deposits?\b",
        r"\brapid\s+re[- ]?housing\b",
        r"\bhousing\s+choice\s+vouchers?\b|\bsection\s+8\b|"
        r"\btenant[- ]based\s+rental\b|\brental\s+vouchers?\b",
        r"\brent/housing\b|\bhousing\s+vouchers?\b",
        r"\bfirst\s+month'?s?\s+rent\b|"
        r"\b(?:clothes|groceries|medicines?)" + _LIST + r"rent\b|"
        r"\brental\s+(?:and|&)\b[^.;]{0,30}?\bprograms?\b",
    ),
    "mortgage_assistance": (
        r"\bmortgage\s+(?:assistance|help|aid|relief|payments?|"
        r"support|delinquen\w+|default|arrears|fund\w*)\b",
        r"\b" + _HELP + r"\b[^.;]{0,32}?\bmortgage\b",
        r"\bmortgage" + _LIST + r"(?:utilit\w+|rent|power|water)\b",
        r"\b(?:rent|utilit\w+|power)" + _LIST + r"mortgage\b",
        r"\bforeclosure\s+(?:prevention|help|assistance|advice|"
        r"avoidance|program)\b|\bfacing\s+foreclosure\b|"
        r"\bprevent\w+\s+foreclosure\b",
        r"\bhome\s+retention\b",
    ),
    "eviction_prevention": (
        r"\bevictions?\b",
        r"\bhomeless(?:ness)?\s+prevention\b|"
        r"\bprevent\w+\s+homelessness\b",
        r"\blandlord[- ]tenant\b",
        r"\bhousing\s+stability\b",
    ),
    # power_bill_help is worked out in _utility_types, where the
    # generic-utility and water/gas-only cases can be weighed
    # against each other.
    "gas_heating_cooling_help": (
        r"\bheating\s+(?:assistance|help|bills?|costs?|fuel|"
        r"program|oil|crisis|emergency|season)\b",
        r"\bheat\s+(?:assistance|help|bills?)\b|"
        r"\bhelp\w*\b[^.;]{0,25}?\b(?:heat|heating)\b",
        r"\bfuel\s+(?:assistance|help|bills?|oil|program|fund)\b|"
        r"\bheating\s+oil\b|\bpropane\b|\bkerosene\b|"
        r"\bfuel,\s+crisis\b|\bfuel\s+and\s+cooling\b",
        r"\b(?:natural\s+)?gas\s+(?:bills?|assistance|help|"
        r"utility|program)\b",
        r"\bgas\b[^.;]{0,20}?\bbills\b",
        r"\bcooling\s+(?:assistance|help|program|bills?|center|"
        r"components?|windows?|season|crisis)\b",
        r"\bheating\s+(?:or|and|/)\s+cooling\b|"
        r"\bcooling\s+(?:or|and|/)\s+heating\b",
        r"\blieap\b|\bliheap\b|\bcrisis\s+intervention\s+program\b|"
        r"\blow[- ]income\s+energy\s+assistance\b",
        r"\benergy\s+assistance\b[^.;]{0,40}?\b(?:fuel|cooling|"
        r"heating)\b",
        r"\bair\s+condition\w+\s+(?:help|assistance|program)\b|"
        r"\bfans?\s+for\s+(?:seniors|older|summer)\b",
    ),
    "water_sewer_bill_help": (
        r"\bwater\s+(?:bills?|assistance|help|utility|program|"
        r"deposits?|and\s+sewer)\b",
        r"\bwater/sewer\b|\bsewer\s+bills?\b|\bwastewater\s+bills?\b",
        r"\bwater\b[^.;]{0,28}?\bbills\b",
        r"\bh2o\s+(?:water|program)\b",
        r"\b" + _HELP + r"\b[^.;]{0,28}?\bwater\b",
    ),
    "phone_internet_help": (
        r"\bphone\s+(?:bills?|assistance|help|program|service|"
        r"discount)\b|\bfree\s+(?:cell\s+)?phones?\b",
        r"\blifeline\s+(?:phone|program|discount|wireless)\b",
        r"\binternet\s+(?:access|assistance|help|service|"
        r"discount|use)\b|\bfree\s+(?:internet|wi[- ]?fi)\b",
        r"\bbroadband\s+(?:assistance|discount|help|access)\b|"
        r"\baffordable\s+connectivity\b",
        r"\bcomputer\s+and\s+internet\b|\bpublic\s+internet\b|"
        r"\bwi[- ]?fi\s+access\b",
        r"\bcell\s+phones?\s+for\b",
    ),
    "wifi_computers_charging": (
        # Explicit words only (Melanie Dec 10, 2026). A library
        # is not tagged for being a library, computer classes
        # are not public computers, help paying an internet bill
        # is phone_internet_help, and nothing here claims a
        # charging outlet a listing never published.
        r"\bwi[- ]?fi\b|\bwireless\s+internet\b",
        r"\bpublic\s+(?:use\s+)?computers?\b|"
        r"\bcomputers?\s+for\s+(?:public|job|work|online|"
        r"internet)\b|\bcomputer\s+(?:lab|access|stations?|"
        r"terminals?)\b|\bfree\s+computer\s+use\b",
        r"\baccess\s+to\s+(?:free\s+)?computers\b|"
        r"\bcomputers\s+available\b|"
        r"\buse\s+(?:the\s+|our\s+|free\s+)?computers\b|"
        r"\bcomputers\s+in\s+the\s+(?:lobby|library)\b",
        r"\bcomputers\s*(?:,|and|/|&)\s*(?:free\s+)?"
        r"(?:internet|printing|printers?)\b|"
        r"\b(?:has|have|offers?|offering)\b"
        r"[^.;]{0,30}?\bcomputers\b",
        r"\bcharging\s+(?:stations?|outlets?|ports?|points?)\b|"
        r"\b(?:phone|device|cell\s+phone)\s+charging\b|"
        r"\bcharge\s+(?:your\s+|a\s+|their\s+)?"
        r"(?:phones?|devices?|cell\s+phones?)\b|"
        r"\b(?:electrical|power|usb)\s+outlets?\b|"
        r"\boutlets?\s+for\s+charging\b",
    ),
    "emergency_financial_help": (
        r"\bemergency\s+(?:financial|assistance|funds?|aid|"
        r"grants?|money)\b",
        r"\bfinancial\s+(?:assistance|help|aid|support|emergency|"
        r"fund)\b",
        r"\bcrisis\s+assistance\b|\bbenevolence\s+(?:fund|"
        r"ministry|program)\b|\bhardship\s+fund\b",
        r"\bshort[- ]term\s+(?:financial|assistance)\b|"
        r"\bhelp\s+paying\s+(?:bills|for)\b",
        r"\bemergency\s+help\s+(?:with|for)\s+(?:bills|rent|"
        r"utilit|power|electric|food)\b",
    ),
    "public_benefits": (
        r"\bdepartment\s+of\s+social\s+services\b|"
        r"\bsocial\s+services\s+(?:office|department|programs|"
        r"benefits)\b|\bdss\b",
        r"\bbenefits?\s+(?:application|enrollment|assistance|"
        r"help|programs|advice|eligibility)\b",
        r"\bapply\s+(?:online\s+)?for\s+(?:benefits|medicaid|"
        r"snap|food)\b|\bpublic\s+benefits\b|\bepass\b|"
        r"\bcommonhelp\b|\bbenefits\s+checkup\b",
        r"\bmedicaid\s+(?:eligibility|application|enrollment|"
        r"assistance|help|programs?)\b|\bmedicaid\s*,",
        r"\bmedicare\s+(?:enrollment|help|assistance|advice|"
        r"benefits|savings)\b|\bshiip\b",
        r"\btanf\b|\bwork\s+first\b|\bcash\s+(?:assistance|help)\s+"
        r"(?:program|for)\b",
        r"\bsocial\s+security\b|\bssi\b|\bssdi\b|"
        r"\bsupplemental\s+security\b",
        r"\bunemployment\s+(?:benefits|claims?|insurance|help|"
        r"assistance)\b",
        r"\bfood\s+and\s+nutrition\s+services\b",
    ),
    "veterans_services": (
        r"\bveterans?\b",
        r"\bmilitary\s+(?:service\s+members|families|spouses|"
        r"veterans|personnel)\b|\bservice\s+members\b|"
        r"\barmed\s+forces\b",
        r"\bssvf\b|\bhud[- ]vash\b|\bvash\b|"
        r"\bsupportive\s+services\s+for\s+veteran\b",
        r"\bwounded\s+warrior\b|\bamerican\s+legion\b|"
        r"\bveterans\s+of\s+foreign\s+wars\b|\bvfw\b",
    ),
    "seniors_aging_services": (
        r"\bsenior\s+(?:centers?|services|nutrition|programs?|"
        r"transportation|activities|dining|meals|adults|citizens)\b",
        r"\barea\s+agency\s+on\s+aging\b|\bagency\s+on\s+aging\b|"
        r"\b(?:department|office|council|commission|division)\s+"
        r"(?:of|on|for)\s+aging\b",
        r"\baging\s+(?:services|resources|programs|and\s+adult)\b",
        r"\bolder\s+adults\b|\belderly\s+(?:services|residents|"
        r"adults|housing)\b",
        r"\bage\s+60\b|\b60\s+(?:and|or)\s+older\b|\b60\+|"
        r"\bpersons?\s+60\b|\b55\s+(?:and|or)\s+older\b",
        r"\bservices\s+for\s+seniors\b|\bseniors\s+age\b|"
        r"\badult\s+day\s+(?:care|health|program|services|center)\b",
        r"\bsenior\s+(?:outreach|action|fitness|citizen)\b|"
        r"\blong[- ]term\s+care\s+ombudsman\b|"
        r"\bolder\s+(?:city\s+)?residents\b|\bseniors\s+active\b",
    ),
    "disability_services": (
        r"\bdisabilit\w+\s+(?:services|support|resources|programs|"
        r"rights|advocacy|determination)\b",
        r"\bpeople\s+with\s+disabilities\b|"
        r"\bpersons?\s+with\s+disabilities\b|"
        r"\badults\s+with\s+disabilities\b|"
        r"\bchildren\s+with\s+disabilities\b",
        r"\bindependent\s+living\b|\bdevelopmental\s+disab\w+\b|"
        r"\bintellectual\b[^.;]{0,25}?\bdisab\w+\b",
        r"\bvocational\s+rehabilitation\b|"
        r"\bcommission\s+for\s+the\s+blind\b|"
        r"\bblind\s+and\s+(?:visually|deaf)\b",
        r"\bdeaf\b|\bhard\s+of\s+hearing\b|\bautism\b|"
        r"\bspecial\s+needs\b|\bassistive\s+technology\b",
        r"\bthe\s+arc\s+of\b|\bearly\s+intervention\b|"
        r"\bdisability\s+and\s+aging\b|\baging\s+and\s+disability\b",
        r"\bdevelopmentally\s+disabled\b|\bdevelopmental\s+"
        r"services\b|\bbrain\s+injury\b|\blifelong\s+disabilities\b|"
        r"\bdelays\s+or\s+disabilities\b|\bvision[- ]impaired\b|"
        r"\bmobility\s+(?:rehabilitation\s+)?equipment\b|"
        r"\bdisabled\s+(?:citizens|residents|adults)\b",
    ),
    # Added Dec 25, 2026 (Melanie: kids with disabilities
    # get their own category). Tight on purpose, like the
    # rest: the listing's own words must say the help is
    # for children with disabilities -- early intervention
    # for babies and toddlers, Child Find and special
    # education through the schools, programs that name
    # disabled kids or special-needs children. A program
    # for adults with disabilities, or one that only says
    # developmental disabilities with no child in sight,
    # stays in Disability Services and is not tagged here.
    "kids_with_disabilities": (
        r"\bchildren\s+with\s+disabilit\w+\b|"
        r"\bkids?\s+with\s+disabilit\w+\b|"
        r"\bchild\s+with\s+(?:a\s+)?disabilit\w+\b|"
        r"\byouth\s+with\s+disabilit\w+\b",
        r"\bdisabled\s+(?:children|child|kids?|students?|"
        r"youth)\b|"
        r"\bchildren\s+with\s+special\s+(?:health\s+care\s+)?"
        r"needs\b|"
        r"\bspecial\s+needs\s+(?:children|child|kids?|"
        r"students?|youth|families)\b",
        r"\bchild\s+find\b|"
        r"\binfant\s*(?:&|and)\s*toddler\s+connection\b|"
        r"\bbabynet\b|\bbirth\s+to\s+three\b|"
        r"\bchildren'?s\s+developmental\s+services\b",
        # "Early intervention" alone is not enough: drug
        # and mental-health programs use the same words
        # for grown-ups. It only counts here with a child
        # word close by -- infant, toddler, child, birth,
        # developmental, a delay, a disability.
        r"\bearly\s+intervention\b[^.;]{0,100}?\b(?:infants?|"
        r"toddlers?|child|children|birth|babies|baby|"
        r"developmental|disabilit\w+|delays?|preschool)\b|"
        r"\b(?:infants?|toddlers?|child|children|birth|"
        r"babies|baby|developmental|disabilit\w+|delays?|"
        r"preschool)\b[^.;]{0,100}?\bearly\s+intervention\b",
        r"\bspecial\s+education\b|"
        r"\bindividualized\s+education\s+program\b|"
        r"\bmedically\s+fragile\s+(?:children|child|kids?|"
        r"infants?)\b|"
        r"\bearly\s+childhood\s+special\s+education\b",
    ),
    "medical_care": (
        r"\bmedical\s+(?:care|services|clinic|center|treatment|"
        r"help|assistance|home)\b",
        r"(?<!behavioral )(?<!mental )\bhealth\s+(?:center|"
        r"clinic|care|services|department|district|screenings?)\b",
        r"\bfree\s+clinic\b|\bcommunity\s+health\b|"
        r"\bprimary\s+care\b|\bhospital\b|\burgent\s+care\b",
        r"\bfamily\s+medicine\b|\binternal\s+medicine\b|"
        r"\bpediatric\w*\s+(?:care|clinic|services)\b",
        r"\bfederally\s+qualified\b|\bfqhc\b|\boutpatient\s+care\b",
        r"\bimmunizations?\b|\bvaccinations?\b|\bhiv\s+"
        r"(?:testing|treatment|care)\b|\bdiabetes\s+(?:care|clinic)\b",
        r"\b(?:physical|occupational|speech)\s+rehab\b|"
        r"\brehabilitation\s+(?:therapy|services|hospital)\b",
        r"\bhealthcare\s+(?:services|clinic|center)\b|"
        r"\bcomprehensive\s+(?:health|medical)\b",
        r"\bskilled\s+nursing\b|\bnursing\s+care\b|"
        r"\brehabilitation\s+center\b|\blong[- ]term\s+care\b",
    ),
    "dental_care": (
        r"\bdental\b|\bdentists?\b|\boral\s+health\b|"
        r"\bteeth\s+(?:cleaning|extractions?|care)\b|"
        r"\bdentures\b",
    ),
    "vision_care": (
        r"\bvision\s+(?:care|services|screenings?|clinic|exams?|"
        r"help|assistance)\b",
        r"\beye\s+(?:care|clinic|exams?|screenings?|health)\b|"
        r"\beyeglasses\b|\bglasses\s+(?:for|program|assistance)\b",
        r"\boptometr\w+\b|\bophthalmolog\w+\b|\blions\s+club\b"
        r"[^.;]{0,40}?\b(?:vision|glasses|eye)\b",
    ),
    "pharmacy_prescription_help": (
        r"\bpharmacy\b|\bprescriptions?\b",
        r"\bmedication\s+(?:assistance|access|help|program|"
        r"costs?|copays?)\b|\bmedicines?\s+(?:assistance|help|"
        r"program|for)\b",
        r"\bhelp\s+(?:with|paying\s+for)\s+(?:medications?|"
        r"medicines?|prescriptions?)\b",
        r"\bmedications?\b[^.;]{0,20}?\b(?:assistance|copays?|"
        r"at\s+free|no\s+charge)\b",
        r"\blife[- ]saving\s+medications?\b|"
        r"\bprescription\s+copays?\b",
    ),
    "pregnancy_maternal": (
        r"\bpregnan\w+\b|\bprenatal\b|\bmaternal\b|\bpostpartum\b",
        r"\bdoulas?\b|\bmidwif\w+\b|\bobstetric\w*\b|"
        r"\bexpectant\s+(?:mothers|parents)\b",
        r"\bwic\b|\bnew\s+mothers\b|\bbreastfeeding\b",
    ),
    "home_health": (
        r"\bhome\s+health\b|\bhome\s+healthcare\b|"
        r"\bin[- ]home\s+(?:care|aide|services|support|nursing|"
        r"health)\b",
        r"\bhome\s+care\b|\bpersonal\s+care\s+(?:aide|services|"
        r"assistance)\b|\baide\s+services\b",
        r"\bhomebound\b|\bskilled\s+nursing\s+(?:at\s+home|"
        r"in\s+the\s+home|visits?)\b",
        r"\bcaregivers?\s+in\s+(?:the\s+)?home\b|"
        r"\bnon[- ]medical\s+(?:in[- ]home|home)\b",
    ),
    "hospice": (
        r"\bhospice\b|\bpalliative\s+care\b",
    ),
    "mental_health": (
        r"\bmental[- ]health\b|\bbehavioral[- ]health\b|"
        r"\bpsychiatr\w+\b|\bpsychotherapy\b",
        r"\bcounseling\b|\bcounselling\b",
        r"\b(?:individual|group|family|trauma|outpatient)\s+"
        r"therapy\b|\btherapy\s+(?:services|sessions)\b",
        r"\bclinical\s+social\s+worker\b|\bdepression\s+"
        r"(?:and|treatment|care|support)\b",
        r"\bserious\s+mental\s+illness\b|\bmental\s+illness\b",
    ),
    "crisis_suicide_help": (
        r"\bsuicid\w+\b|\b988\b",
        r"\b(?:mental\s+health|behavioral\s+health|psychiatric|"
        r"behavioral)\s+crisis\b",
        r"\bmobile\s+crisis\b|\bfacility[- ]based\s+crisis\b|"
        r"\bcrisis\s+(?:stabilization|text\s+line|response\s+team|"
        r"intervention\s+services|unit|receiving)\b",
        r"\bcrisis\s+(?:line|helpline|hotline)\b[^.;]{0,40}?"
        r"\b(?:mental|behavioral|suicide|drug|alcohol)\b",
        r"\b(?:mental|behavioral)\b[^.;]{0,40}?\bcrisis\s+"
        r"(?:line|helpline|hotline|services|intervention)\b",
    ),
    "addiction_treatment": (
        r"\bsubstance\s+(?:use|abuse)\b|\bchemical\s+dependency\b",
        r"\baddiction\s+(?:treatment|services|programs?|"
        r"counseling|recovery|center)\b",
        r"\bdrug\s+and\s+alcohol\b|\balcohol\s+(?:treatment|"
        r"abuse|and\s+drug|dependency)\b",
        r"\bopioid\s+(?:treatment|use\s+disorder|addiction)\b|"
        r"\bmedication[- ]assisted\s+treatment\b|"
        r"\bmedication\s+for\s+opioid\b|\bsaiop\b",
        r"\bdwi\s+(?:services|treatment|assessment)\b|"
        r"\baddictions?\b[^.;]{0,25}?\b(?:treatment|services|help)\b",
    ),
    "detox": (
        r"\bdetox\w*\b|\bwithdrawal\s+management\b",
    ),
    "recovery_housing_support": (
        r"\brecovery\s+(?:housing|residences?|homes?|support|"
        r"services|programs?|centers?|community|coaching)\b",
        r"\bsober\s+living\b|\bhalfway\s+house\b|\boxford\s+house\b",
        r"\bpeer\s+(?:recovery|support)\b|\bharm\s+reduction\b|"
        r"\bnaloxone\b|\bnarcan\b|\bsyringe\s+services\b",
        r"\balcoholics\s+anonymous\b|\bnarcotics\s+anonymous\b|"
        r"\bcelebrate\s+recovery\b|\bpost[- ]overdose\b",
    ),
    "domestic_violence": (
        r"\bdomestic\s+(?:violence|abuse)\b|\bfamily\s+violence\b|"
        r"\bintimate\s+partner\s+violence\b",
        r"\bbattered\s+women\b|\bfamily\s+justice\s+center\b",
    ),
    "sexual_assault": (
        r"\bsexual\s+(?:assault|violence|abuse)\b|\brape\s+crisis\b|"
        r"\brape\b",
    ),
    "human_trafficking": (
        r"\b(?:human|sex|labor)\s+trafficking\b|\btrafficked\b",
    ),
    "legal_aid": (
        r"\blegal\s+(?:aid|services|assistance|help|advice|"
        r"clinic|representation|society|advocacy)\b",
        r"\battorneys?\b|\blawyers?\b|\bpro\s+bono\b|"
        r"\bcourt\s+advocacy\b|\bvictim/witness\b",
        r"\bexpungement\b|\bprotective\s+orders?\b|"
        r"\brestraining\s+orders?\b",
        r"\bfree\s+(?:civil\s+)?legal\b|\blegal\s+helpline\b",
        r"\bvictim\s+witness\b|\bvictim\s+services\b|"
        r"\bvictims\s+and\s+witnesses\b",
    ),
    "childcare": (
        r"\bchild\s?care\b|\bday\s?care\b|\bhead\s+start\b|"
        r"\bpre[- ]?k\b|\bpreschool\b",
        r"\bearly\s+childhood\b|\bchild\s+development\s+"
        r"(?:center|services|program)\b",
        r"\bchild\s+care\s+(?:subsidy|assistance|help)\b|"
        r"\bafter[- ]school\s+care\b|\bvirginia\s+preschool\b",
    ),
    "diapers_baby_supplies": (
        r"\bdiapers?\b|\bbaby\s+(?:supplies|items|formula|"
        r"clothes|essentials|gear)\b",
        r"\binfant\s+(?:supplies|items|formula)\b|"
        r"\bnewborn\s+(?:supplies|items|kits?)\b",
        r"\bformula\s+and\s+(?:diapers|wipes)\b|\bwipes\s+and\s+"
        r"diapers\b|\bcar\s+seats?\s+(?:for|program|assistance)\b",
    ),
    "education_ged": (
        r"\bged\b|\bhigh\s+school\s+(?:diploma|equivalency|"
        r"completion)\b",
        r"\badult\s+(?:basic\s+)?education\b|\bliteracy\b|"
        r"\besl\b|\benglish\s+(?:classes|as\s+a\s+second|"
        r"language\s+classes)\b",
        r"\bcommunity\s+college\b|\bcollege\s+(?:programs|"
        r"classes|courses)\b|\bcontinuing\s+education\b",
        r"\bpublic\s+schools?\b|\bschool\s+(?:district|division|"
        r"system)\b|\beducation\s+(?:programs?|services|classes|"
        r"center)\b",
        r"\beducational\s+programs?\b|\btutoring\b|"
        r"\bscholarships?\b|\bstudent\s+support\s+services\b",
        r"\bpublic\s+library\b|\bcooperative\s+extension\b|"
        r"\bnutrition\s+education\b|\blibrary\s+branch\b",
    ),
    "job_training": (
        r"\bjob\s+training\b|\bworkforce\s+(?:training|"
        r"development|credentials?|programs?)\b",
        r"\bvocational\s+training\b|\bcareer\s+training\b|"
        r"\btraining\s+(?:programs?|for\s+(?:jobs|work|careers)|"
        r"and\s+certification)\b",
        r"\bskills\s+training\b|\bapprenticeships?\b|"
        r"\bcertification\s+programs?\b|\bcredential\s+programs?\b",
        r"\b(?:cna|commercial\s+driver|truck\s+driving|welding|"
        r"culinary)\s+(?:training|program|classes)\b",
        r"\bjob\s+(?:skills|readiness\s+training)\b|"
        r"\bworkforce\s+preparedness\b",
    ),
    "employment": (
        r"\bjob\s+(?:search|placement|help|assistance|readiness|"
        r"fairs?|coaching|development|referrals?|seekers?)\b",
        r"\bemployment\s+(?:services|assistance|help|programs?|"
        r"center|tools|representatives?)\b",
        r"\bcareer\s+(?:center|centers|services|counseling|"
        r"advice|readiness)\b|\bncworks\b|\bsc\s+works\b|"
        r"\bvirginia\s+works\b",
        r"\bresumes?\b|\binterview\s+(?:practice|help|"
        r"preparation|skills)\b|\bjob\s+seekers\b",
        r"\bvocational\s+rehabilitation\b|\bsupported\s+"
        r"employment\b|\bemployment\s+and\s+independence\b",
        r"\bfinding\s+a\s+job\b|\bhelp\s+finding\s+(?:a\s+)?"
        r"(?:job|work|employment)\b",
    ),
    "transportation": (
        r"\btransportation\b|\bpublic\s+transit\b|"
        r"\bfixed[- ]route\s+transit\b|\btransit\s+"
        r"(?:system|service|provider|agency|authority|routes?)\b",
        r"\bbus\s+(?:system|line|routes?|service|passes?|"
        r"tickets?|transportation)\b|\bparatransit\b",
        r"\bdemand[- ]response\b|\bdial[- ]a[- ]ride\b|"
        r"\bvolunteer\s+drivers?\b|\btransport\s+fuel\s+voucher\b",
        r"\brides\s+(?:to|for|within|program)\b|"
        r"\btaxi\s+vouchers?\b|\bmedical\s+transportation\b|"
        r"\bmobility\s+(?:advice|services|coordinators?)\b",
    ),
    "furniture_household_goods": (
        r"\bfurniture\b|\bfurnishings\b|\bhousehold\s+"
        r"(?:goods|items|furnishings|essentials|supplies|"
        r"cleaning)\b",
        r"\bhome\s+goods\b|\bappliances\b|\bhousewares\b|"
        r"\bhabitat\s+restore\b|\brestore\b",
        r"\bbeds\s+for\s+(?:kids|children|families)\b|"
        r"\bmattresses\s+(?:for|and|program)\b|"
        r"\bkitchen\s+(?:items|supplies|essentials)\b",
    ),
    "hygiene_showers_laundry": (
        r"\bhygiene\b|\btoiletries\b|\bpersonal\s+care\s+"
        r"(?:items|products|supplies)\b",
        r"\bshowers?\b|\blaundry\b|\bcleaning\s+"
        r"(?:supplies|products)\b",
        r"\bmenstrual\b|\bfeminine\s+(?:hygiene|products)\b|"
        r"\bsoap\s+and\s+shampoo\b|\bnecessity\s+supplies\b",
    ),
    "home_repair_weatherization": (
        r"\bweatherization\b|\bweatherizes?\b|\bweatherizing\b",
        r"\bhome\s+(?:repairs?|rehabilitation|improvements?|"
        r"modifications?|rehab)\b",
        r"\bcritical\s+(?:home\s+)?repairs?\b|\brepair\s+"
        r"(?:program|programs)\b[^.;]{0,30}?\b(?:home|house|"
        r"roof|plumbing)\b",
        r"\broof\s+(?:repair|replacement|repairs)\b|"
        r"\bplumbing\s+repairs?\b|\bhousing\s+rehabilitation\b",
        r"\bheating\s+system\s+repair\b|\baccessibility\s+"
        r"modifications?\b|\bramps?\s+(?:for|installation|"
        r"building|program)\b",
        r"\bhome\s+repairs?\b|\brepairs?\s+(?:such\s+as|for\s+"
        r"(?:low|homeowners|seniors))\b",
        r"\bhome\b[^.;]{0,30}?\baccessibility\s+repair\b|"
        r"\bindoor\s+plumbing\b|\bemergency\s+(?:home\s+)?repairs\b|"
        r"\bstructural\s+repairs\b",
    ),
    "car_repair": (
        r"\bcar\s+(?:repairs?|care\s+clinic)\b|\bauto\s+repairs?\b|"
        r"\bvehicle\s+(?:repairs?|assistance\s+program)\b",
        r"\bcars\s+for\s+(?:work|families)\b|\bvehicle\s+"
        r"donation\s+program\b|\boil\s+changes?\s+for\b",
    ),
    "id_documents": (
        r"\b" + _HELP + r"\b[^.;]{0,30}?\b(?:photo\s+id|state\s+id|"
        r"identification|birth\s+certificates?|driver'?s?\s+"
        r"license|vital\s+(?:records|documents))\b",
        r"\b(?:id|identification)\s+(?:assistance|help|documents|"
        r"cards?\s+for|program)\b",
        r"\bbirth\s+certificates?\s+(?:and|for|assistance|help|"
        r"fees?)\b|\bvital\s+(?:records|documents)\b",
        r"\b(?:obtaining|getting|replacing|replace)\b[^.;]{0,25}?"
        r"\b(?:id|identification|birth\s+certificate|documents)\b",
        r"\bdocuments\s+(?:assistance|help|program)\b|"
        r"\bsocial\s+security\s+cards?\s+(?:help|replacement)\b",
    ),
    "tax_help": (
        r"\btax\s+(?:help|assistance|preparation|prep|filing|"
        r"returns?|clinic|services)\b",
        r"\bvita\b|\bfree\s+tax\b|\bincome\s+tax\s+"
        r"(?:help|assistance|preparation|returns?)\b",
        r"\btax[- ]aide\b|\bvolunteer\s+income\s+tax\b",
    ),
    "reentry": (
        r"\bre[- ]?entry\b|\bformerly\s+incarcerated\b|"
        r"\bjustice[- ]involved\b|\breturning\s+citizens\b",
        r"\bleaving\s+(?:jail|prison|incarceration)\b|"
        r"\bafter\s+(?:jail|prison|incarceration|release)\b",
        r"\bex[- ]offenders?\b|\bpost[- ]release\b|"
        r"\bpeople\s+leaving\s+(?:jail|prison)\b|"
        r"\breleased\s+from\b[^.;]{0,30}?\b(?:prison|jail|"
        r"institutions|corrections)\b",
        r"\bprobation\s+and\s+parole\b",
    ),
    "immigrant_refugee_services": (
        r"\bimmigrants?\b|\brefugees?\b|\basylum\s+"
        r"(?:seekers|services|help)\b",
        r"\bimmigration\s+(?:legal|services|help|assistance|"
        r"advice)\b|\bresettlement\b",
        r"\bmigrant\s+(?:services|workers|families|education|"
        r"health)\b|\bnewcomers\s+(?:services|program|center)\b",
        r"\blimited[- ]english\b",
    ),
    "youth_services": (
        r"\byouth\s+(?:services|programs?|development|centers?|"
        r"employment|activities|mentoring|ages|outreach)\b",
        r"\bteenagers?\b|\bteens\b|\bafter[- ]school\b|"
        r"\bboys\s*(?:and|&)\s*girls\s+club\b|\b4-h\b",
        r"\bmentoring\s+(?:program|for|services)\b|"
        r"\bsummer\s+youth\b|\bchildren\s+and\s+youth\s+"
        r"(?:programs|services)\b",
        r"\byouth\s+ages?\s+\d|\bages?\s+5[- ]18\b|"
        r"\bout[- ]of[- ]school\s+youth\b",
        r"\byouth\s+(?:club|sports|and\s+community|and\s+adult|"
        r"programming)\b|\bteen\s+programs?\b|\bmentors\b|"
        r"\bchildren\s+and\s+teen\b",
    ),
    "family_support_case_management": (
        r"\bcase\s+management\b|\bcare\s+coordination\b|"
        r"\bwraparound\b",
        r"\bfamily\s+(?:support|services|resource\s+center|"
        r"advocacy|stability|caregiver)\b",
        r"\bparenting\s+(?:education|classes|support|program)\b|"
        r"\bparent\s+(?:support|education)\b",
        r"\bcaregiver\s+(?:support|counseling|education|"
        r"resources|program)\b|\bself[- ]sufficiency\s+"
        r"(?:case|program|services)\b",
        r"\bhome\s+visiting\b|\bfamily\s+support\s+and\b",
        r"\bhome[- ]visiting\b|\bhome\s+visits\b|"
        r"\bhealthy\s+families\b|\bkinship\b|\bfatherhood\b|"
        r"\bchildren'?s\s+advocacy\b|\bchild\s+advocacy\b|"
        r"\bcourt\s+appointed\s+special\s+advocates\b|"
        r"\bprotective\s+services\b|\bchild\s+abuse\b|"
        r"\bchildren'?s\s+services\s+act\b|\bchild\s+welfare\b|"
        r"\babused\s+(?:and|/)\s+neglected\s+children\b|"
        r"\bsupport\s+to\s+caregivers\b",
    ),
    "disaster_relief": (
        r"\bdisaster\s+(?:relief|assistance|recovery|help|"
        r"response|services)\b",
        r"\bred\s+cross\b|\bfema\b|\bhurricane\s+"
        r"(?:relief|recovery|assistance)\b",
        r"\bflood\s+(?:relief|recovery|assistance)\b|"
        r"\bafter\s+(?:home\s+)?fires?\b|\bhome\s+fires?\b",
        r"\bemergency\s+management\b|\bdisasters\b[^.;]{0,25}?"
        r"\b(?:assistance|help|relief)\b",
    ),
    "holiday_school_supplies": (
        r"\bchristmas\s+(?:toys|gifts|assistance|program|help|"
        r"baskets?|store|shopping)\b|\bholiday\s+(?:toys|gifts|assistance|"
        r"program|baskets?|help)\b",
        r"\btoys\s+for\s+tots\b|\bangel\s+tree\b|"
        r"\bthanksgiving\s+(?:baskets?|turkeys?|assistance)\b",
        r"\bschool\s+supplies\b|\bback[- ]to[- ]school\b|"
        r"\bbackpacks\b",
    ),
    "pet_help": (
        r"\bpet\s+(?:food|help|assistance|supplies|care|"
        r"facility)\b|\bpet\s+help\b",
        r"\bspay\b|\bneuter\b|\bveterinary\b|"
        r"\b(?:dog|cat)\s+food\b|\bhumane\s+society\b",
        r"\banimal\s+(?:services|rescue|shelter|control|"
        r"adoption)\b|\bdisplaced\s+animals\b|\banimal\s+welfare\b",
    ),
    "burial_funeral_help": (
        r"\bburial\b|\bfuneral\s+(?:help|assistance|expenses|"
        r"costs?|fund)\b",
        r"\bcremation\s+(?:assistance|help)\b|"
        r"\bgrave\s+markers?\b|\bheadstones?\b",
    ),
    "support_groups": (
        r"\bsupport\s+groups?\b|\bpeer\s+support\s+group\b|"
        r"\bgrief\s+(?:support\s+)?groups?\b",
        # Fellowship names only with meeting/group/finder context,
        # so a treatment center merely referring to AA is not
        # tagged a support group (Dec 11, 2026).
        r"\b(?:alcoholics|narcotics|gamblers|overeaters|"
        r"codependents)\s+anonymous\b|\bal-anon\b|\bnar-anon\b|"
        r"\bsmart recovery\b|\bcelebrate recovery\b|"
        r"\bgriefshare\b|\b12[- ]step\s+(?:meeting|group|"
        r"fellowship)\b|\bnami\s+(?:connection|family\s+support)\b|"
        r"\bdbsa\b",
    ),
    "information_referral": (
        r"\binformation\s+(?:and|&)\s+(?:referral|assistance)\b",
        r"\breferral\s+(?:service|helpline|line|center|"
        r"services)\b|\bresource\s+(?:referral|navigation|"
        r"hotline|helpline)\b",
        r"\binformation\s+and\s+referrals\b|"
        r"\bcommunity\s+resource\s+specialists?\b",
        r"\bconnect\w+\s+(?:residents|people|families|callers)\s+to\b|"
        r"\bcall\s+for\s+(?:a\s+)?referrals?\b|\bcommunity\s+"
        r"referral\b|\bfinding\s+local\s+help\b",
    ),
    "second_chance_housing": (
        r"\bsecond[- ]chance\s*(?:/\s*reentry\s+)?(?:housing|apartments?|rentals?|landlords?)\b",
        r"\b(?:housing|apartments?|rentals?)\b[^.;]{0,50}?\b(?:criminal record|felony|eviction history|bad credit)\b",
        r"\b(?:accepts?|welcomes?)\b[^.;]{0,40}?\b(?:evictions?|felonies|criminal records?)\b[^.;]{0,30}?\b(?:housing|tenants?|renters?)\b",
    ),
    "grants_nonprofits_churches": (
        r"\bgrants?\s+(?:for|to)\s+(?:nonprofits?|non-profits?|churches|faith[- ]based|community organizations?)\b",
        r"\b(?:nonprofit|church|faith[- ]based)\s+grants?\b",
        r"\bgrant\s+(?:funding|opportunities|programs?)\b[^.;]{0,50}?\b(?:nonprofits?|churches|organizations?)\b",
    ),
    "caregiver_respite": (
        r"\brespite\s+(?:care|services?|program|for caregivers?)\b",
        r"\bcaregiver\s+(?:respite|relief|break)\b",
        r"\brespite\b[^.;]{0,40}?\bcaregivers?\b",
    ),
    "expungement": (
        r"\bexpungement\b|\bexpunction\b|\bexpunge\b|\brecord\s+(?:clearing|sealing)\b",
        r"\bclean\s+slate\s+(?:clinic|legal|expungement)\b",
    ),
    "childcare_subsidy": (
        r"\bchild\s?care\s+(?:subsidy|subsidies|vouchers?|scholarships?)\b",
        r"\bsubsidized\s+child\s?care\b|\bchild\s?care\s+assistance\s+(?:program|subsidy)\b",
    ),
    "fair_chance_employment": (
        r"\bfair[- ]chance\s+(?:employment|hiring|employers?|jobs?)\b",
        r"\bsecond[- ]chance\s+(?:employment|hiring|employers?|jobs?)\b",
        r"\b(?:employers?|jobs?)\b[^.;]{0,50}?\b(?:criminal record|felony|formerly incarcerated|justice[- ]involved)\b",
        r"\bemployment\b[^.;]{0,50}?\b(?:formerly incarcerated|justice[- ]involved)\b",
    ),
    "household_maintenance_chores": (r"\b(?:chore services?|chore program|household maintenance|light housekeeping|housekeeping|yard work|mowing|lawn (?:care|mowing)|minor home repairs?|small home repairs?|critical home repairs?|home repair program|handyman program|ramp (?:build|building|program))\b",),
    "errands_logistics": (r"\b(?:errands?|grocery (?:shopping|delivery) (?:help|service|for)|pharmacy (?:errands|pickup|pick-up)|shopping assistance|homebound delivery)\b",),
    "moving_heavy_lifting": (r"\b(?:moving assistance|help moving|heavy lifting|furniture delivery|deliver(?:s|y)? (?:its |the )?furniture|hauling|junk removal program|appliance (?:pickup|removal))\b",),
    "caregiving_support": (r"\b(?:caregiver support|caregiving support|crisis nursery|child respite|in-home aide|personal care services?|friendly (?:check|visit)|check-in calls?|telephone reassurance)\b",),
    "device_troubleshooting": (r"\b(?:technology navigation|tech(?:nology)? (?:help|support|troubleshooting)|troubleshoot\w* (?:internet|wi-fi|devices?|phones?|computers?)|setting up (?:new )?devices?|one-on-one (?:tablet|computer|laptop|technology)|computer 1-on-1|device help)\b",),
    "online_navigation_scams": (r"\b(?:digital literacy|computer (?:classes|training)|online (?:forms?|applications?) help|scam (?:help|prevention|counseling|hotline)|fraud (?:watch|prevention|hotline|help)|no scam|internet safety)\b",),
    "administrative_paperwork": (r"\b(?:shiip|vicap|medicare (?:counseling|insurance counseling)|insurance counseling|bill pay(?:ing)? (?:help|service|assistance)|paperwork (?:help|system|assistance)|vita\b|tax preparation|interpretation services?|sight translation)\b",),
    "job_career_prep": (r"\b(?:resumes?|cover letters?|practice interviewing|interview (?:practice|preparation|skills)|job lab|career prep)\b",),
    "budgeting_bills": (r"\b(?:budgeting|financial counseling|credit counseling|money management|senior financial care|creditor negotiation|consumer services|utility (?:complaint|advocacy)|financial education|smart money|housing education)\b",),
    "meal_prep_nutrition": (r"\b(?:meal prep|nutrition (?:program|education|classes|counseling)|cooking (?:classes|program|skills)|family nutrition|home-delivered meals?|meals on wheels|efnep|snap-ed)\b",),
    "health_advocacy": (r"\b(?:patient navigat\w+|cancer navigators?|health advocacy|serious illness (?:clinic|team)|medication (?:management|assistance)|care coordination|guilford community care)\b",),
    "major_life_changes": (r"\b(?:grief (?:support|counseling|groups?)|bereavement|death cafe|downsizing|life transitions?|when someone dies|widow\w* support)\b",),
    "companionship": (r"\b(?:friendly caller|friendly voice|telecare|telephone reassurance|senior companion|companionship|warm ?line|congregate meals?|meals with friends|visitation program)\b",),
    "accountability_motivation": (r"\b(?:quitline|quit now|diabetes prevention|self-management program|literacy (?:program|tutoring)|reading connections|group exercise|live well)\b",),
    "decision_making_support": (r"\b(?:mediation|consumer protection|shiip|vicap|insurance counseling|homebuyer counseling|credit counseling)\b",),
    "after_a_death": (r"\b(?:death certificates?|register of deeds|probate|estate administration|victim compensation|victims fund|survivor benefits|burial allowance|when someone dies|medical examiner|kids path|grief (?:support|counseling)|bereavement)\b",),
    "no_insurance_help": (r"\b(?:uninsured|no insurance|sliding[- ](?:scale|fee)|free clinic|federally qualified|fqhc|charity care|financial assistance policy|medassist|340b|navigator|orange card|community care network|community care clinic)\b",),
    "noise_crowd_buffers": (r"\b(?:sensory[- ]friendly|tsa cares|autism society|sunflower lanyard|crowd buffer)\b",),
    "physical_stability_escort": (r"\b(?:wheelchair (?:assistance|help|escort)|escort (?:gate )?pass|independent living|mobility assistance|airport accessibility)\b",),
    "audio_translation_hearing": (r"\b(?:deaf|hard of hearing|asl interpret|sign language interpret|relay (?:nc|virginia|service)|captioned telephone|hearing loss)\b",),
    "color_visual_checks": (r"\b(?:be my eyes|aira\b|services for the blind|blind and vision|low vision|talking books?|visual interpret)\b",),
    # The Dec 23, 2026 types Melanie picked from the
    # missing-services list. Same rule as the rest: the
    # listing's own words must say the help is offered.
    "period_supplies": (
        r"\bperiod\s+(?:supplies|products)\b|"
        r"\bmenstrual\s+(?:supplies|products)\b",
        r"\bpads\s+and\s+tampons\b|"
        r"\bfeminine\s+(?:hygiene\s+)?products\b|"
        r"\bfree\s+(?:pads|tampons)\b",
    ),
    "hearing_help": (
        r"\bhearing\s+aids?\b|\bhearing\s+aid\s+"
        r"(?:help|assistance|program|bank)\b",
        r"\bamplified\s+(?:phones?|telephone)\b|"
        r"\bcaptioned\s+telephones?\b|\bdeaf\s+services\b",
    ),
    "medical_equipment_loans": (
        r"\bloan\s+closet\b|\blending\s+closet\b",
        r"\bmedical\s+equipment\s+(?:loans?|lending|closet|"
        r"bank)\b|\bequipment\s+(?:lending|loan)\s+"
        r"(?:closet|program)\b",
        r"\bborrow\s+(?:a\s+|an\s+)?(?:wheelchair|walker|"
        r"hospital\s+bed|shower\s+chair)\b",
    ),
    "mail_voicemail_help": (
        r"\bgeneral\s+delivery\b|"
        r"\bmailing\s+address\s+(?:service|program)\b",
        r"\bmail\s+(?:pickup|pick-up|service)\b[^.;]{0,30}?"
        r"\b(?:guests?|homeless|people|residents?)\b|"
        r"\bcan\s+receive\s+(?:your\s+)?mail\b",
        r"\bvoicemail\s+(?:service|program|number|box)\b|"
        r"\bvoice\s+mail\s+services?\b",
    ),
    "leaving_foster_care": (
        r"\baging\s+out\b|\baged\s+out\b|"
        r"\bleaving\s+foster\s+care\b|"
        r"\btransition\w*\s+out\s+of\s+foster\s+care\b",
        r"\bformer\s+foster\s+(?:youth|young)\b|\bchafee\b|"
        r"\bnc\s+links\b|\bfostering\s+futures\b",
        r"\bindependent\s+living\b[^.;]{0,40}?\bfoster\b|"
        r"\bfoster\s+youth\b[^.;]{0,40}?\b(?:independent|"
        r"transition|aging|leaving|support)\b",
    ),
    "address_confidentiality": (
        r"\baddress\s+confidentiality\b|\bsafe\s+at\s+home\b|"
        r"\bsubstitute\s+address\b",
    ),
    "work_clothes_tools": (
        r"\bdress\s+for\s+success\b|\bwork\s+clothes\b|"
        r"\bcareer\s+closet\b",
        r"\binterview\s+(?:clothes|clothing|outfits?)\b|"
        r"\bwork\s+boot\s+(?:help|vouchers?|program)\b|"
        r"\bboot\s+vouchers?\b",
    ),
    "computers_to_keep": (
        r"\brefurbished\s+(?:computers?|laptops?|desktops?)\b|"
        r"\bcomputer\s+distribution\b",
        r"\bfree\s+(?:refurbished\s+)?(?:computers?|laptops?)"
        r"\s+(?:for|to)\b|\bcomputers?\s+to\s+keep\b",
    ),
    # Kept tight on purpose: a rescue's "foster a dog" program
    # is fostering shelter animals, not a person's own pet in a
    # crisis. Only the crisis words count here; the rest of
    # this type rides on tags the research waves supply.
    "pet_fostering_boarding": (
        r"\bsafe\s+haven\s+(?:pet\s+)?program\b|"
        r"\bpet\s+safe\s+haven\b",
        r"\bpet\s+boarding\s+(?:grants?|help|assistance)\b|"
        r"\bcrisis\s+(?:pet\s+)?boarding\b|"
        r"\bemergency\s+pet\s+boarding\b",
        r"\btemporary\s+foster\s+(?:care\s+)?for\s+(?:your\s+)?"
        r"(?:pet|dog|cat)\b",
    ),
    # The Dec 25, 2026 types from the add-everything audit.
    # Same rule as the rest: the listing's own words must say
    # the help is offered. Kept tight on purpose -- these ride
    # mostly on tags the research waves supply.
    "medical_respite": (
        r"\bmedical\s+respite\b|\brecuperative\s+care\b",
        r"\brespite\s+(?:beds?|care)\s+for\s+(?:people|persons|"
        r"patients|guests)\s+experiencing\s+homelessness\b",
    ),
    "representative_payee": (
        r"\brepresentative\s+payee\b",
        r"\bpayee\s+(?:services?|program)\b|"
        r"\bmoney\s+management\s+(?:services?|program)\b",
    ),
    "storage_help": (
        r"\bstorage\s+(?:help|assistance|fees?|vouchers?)\b|"
        r"\bstorage\s+unit\s+(?:fees?|help|assistance)\b",
        r"\bpay(?:s|ing)?\s+for\s+(?:a\s+|your\s+)?storage\s+"
        r"(?:unit)?\b",
    ),
    "kinship_care": (
        r"\bkinship\s+(?:care|navigator|support|program|"
        r"caregiver)\b",
        r"\bgrandparents?\s+raising\s+(?:grand)?(?:children|"
        r"kids)\b|\brelatives?\s+raising\s+(?:children|kids|"
        r"grandchildren)\b",
    ),
    "quit_smoking_help": (
        r"\bquitline\b|\bquit\s+smoking\b|"
        r"\bsmoking\s+cessation\b|\btobacco\s+cessation\b",
        r"\bquit\s+(?:tobacco|vaping|now)\b|"
        r"\b1-800-quit-now\b|\bstop\s+smoking\s+(?:help|"
        r"program|classes)\b",
    ),
    "assistive_technology": (
        r"\bassistive\s+technology\b",
        r"\bdevice\s+(?:loan|loans|lending)\s+(?:program|"
        r"library|services?)\b|\btechnology\s+lending\s+"
        r"library\b",
    ),
    "hiv_aids_services": (
        r"\bhiv\s+(?:testing|tests?|care|services?|treatment|"
        r"screening)\b|\baids\s+(?:services?|care|support)\b",
        r"\bryan\s+white\b|\bhiv/aids\s+(?:services?|care|"
        r"testing)\b|\bfree\s+hiv\s+test",
    ),
    "family_planning": (
        r"\bfamily\s+planning\b",
        r"\bbirth\s+control\s+(?:services?|clinic|help|"
        r"pills?)?\b|\bcontraceptive\s+services?\b",
    ),
    "car_seat_help": (
        r"\bcar\s+seat\s+(?:program|checks?|fitting|"
        r"installation|distribution|safety)\b|"
        r"\bchild\s+passenger\s+safety\b",
        r"\bfree\s+car\s+seats?\b|\bcar\s+seat\s+"
        r"(?:giveaway|giveaways)\b|\bseat\s+checks?\b",
    ),
    "hospital_lodging": (
        r"\bronald\s+mcdonald\s+house\b|\bfisher\s+house\b",
        r"\bhospitality\s+house\b|\bhospital\s+lodging\b|"
        r"\blodging\s+for\s+(?:hospital\s+)?(?:families|"
        r"patients)\b",
    ),
    "peer_warmline": (
        r"\bwarm\s?line\b",
        r"\bpeer\s+(?:support\s+)?(?:warm\s?line|talk\s?"
        r"line)\b",
    ),
    "gambling_help": (
        r"\bproblem\s+gambling\b|\bgambling\s+(?:help|"
        r"helpline|hotline|addiction|counseling)\b",
        r"\bgamblers\s+anonymous\b|\b1-800-gambler\b|"
        r"\b800gambler\b",
    ),
    "eating_disorder_help": (
        r"\beating\s+disorders?\b",
        r"\banorexia\b|\bbulimia\b|\bbinge\s+eating\s+"
        r"disorder\b",
    ),
    "incarcerated_families": (
        r"\bincarcerated\s+(?:parent|parents|family\s+"
        r"members?)\b|\bchildren\s+of\s+incarcerated\b",
        r"\bfamilies?\s+of\s+(?:the\s+)?incarcerated\b|"
        r"\bprison\s+(?:family|visitation)\s+(?:support|"
        r"program)\b",
    ),
    "service_animal_help": (
        r"\bservice\s+(?:dog|dogs|animal)\s+(?:program|"
        r"training|placement|help)\b|\bguide\s+dog\s+"
        r"(?:school|program|training)\b",
        r"\bassistance\s+dogs?\s+(?:international|program|"
        r"training|placement)\b|\bservice\s+animal\s+help\b",
    ),
    "emergency_vouchers": (
        r"\b(?:hotel|motel)\s+vouchers?\b",
        r"\b(?:gas|fuel|bus)\s+vouchers?\b|"
        r"\bvoucher\s+(?:help|program)\b[^.;]{0,30}?"
        r"\b(?:hotel|motel|gas|bus)\b",
    ),
    # The Dec 30, 2026 kinds (Melanie, from the
    # what's-missing audit). Same standard as everything
    # above: the listing's own words must offer the help,
    # not just touch the topic.
    "home_delivered_meals": (
        r"\bmeals[\s-]+on[\s-]+wheels\b",
        r"\bhome[- ]delivered\s+meals?\b|"
        r"\bdelivered\s+meals?\b|"
        r"\bmeals?\s+delivered\s+(?:to|for)\b",
        r"\bmeal\s+delivery\s+(?:program|service)\b",
    ),
    "medicare_counseling": (
        r"\bshiip\b|\bvicap\b|"
        r"\bship\s+(?:counseling|counselors?|program)\b",
        r"\bmedicare\s+counsel\w*\b|"
        r"\bhealth\s+insurance\s+counseling\b",
        r"\bseniors?'?\s+health\s+insurance\s+information\b|"
        r"\bsenior\s+health\s+insurance\b|"
        r"\bstate\s+health\s+insurance\s+assistance\b",
    ),
    "health_insurance_enrollment": (
        r"\bhealth\s+insurance\s+(?:navigators?|enrollment|"
        r"sign[- ]?up)\b|\bmarketplace\s+(?:enrollment|"
        r"navigators?|sign[- ]?up)\b",
        r"\bcertified\s+application\s+counselors?\b|"
        r"\baca\s+(?:navigators?|enrollment)\b|"
        r"\baffordable\s+care\s+act\s+(?:navigators?|"
        r"enrollment)\b|\bhealthcare\.gov\b",
        r"\bnavigators?\b[^.;]{0,35}\b(?:insurance|"
        r"marketplace|enroll\w*)\b|"
        r"\b(?:insurance|marketplace)\b[^.;]{0,35}"
        r"\bnavigators?\b",
        r"\benroll\w*\b[^.;]{0,35}\b(?:marketplace|"
        r"health\s+insurance|healthcare\.gov)\b",
    ),
    # The text preparation above rewrites "credit
    # counseling" to "credit advice" (and debt/financial the
    # same way) so those phrases never tag mental health.
    # These rules match the rewritten words on purpose --
    # they are what the prepared text really says.
    "credit_counseling": (
        r"\bcredit\s+advice\b|\bdebt\s+advice\b|"
        r"\bconsumer\s+credit\s+advice\b",
        r"\bnfcc\b|\bnational\s+foundation\s+for\s+"
        r"credit\s+advice\b",
        r"\bdebt\s+management\s+(?:plan|plans|program|"
        r"services?)\b",
    ),
    "mediation": (
        r"\bmediation\s+(?:services?|center|centre|"
        r"program|network)\b|\bcommunity\s+mediation\b|"
        r"\bfamily\s+mediation\b|\bfree\s+mediation\b|"
        r"\blandlord[- ]tenant\s+mediation\b|"
        r"\bmediation\s+for\s+(?:landlords?|tenants?|"
        r"neighbors?|families)\b",
        r"\bmediators?\b|"
        r"\bconflict\s+resolution\s+(?:center|centre|"
        r"services?)\b|\bdispute\s+resolution\s+(?:center|"
        r"centre|services?|program)\b",
    ),
    "community_service_placement": (
        r"\bcourt[- ]ordered\s+(?:community\s+)?service\b",
        r"\bcommunity\s+service\s+(?:hours|placements?|"
        r"opportunities|sites?|program|volunteers?)\b",
        r"\bcommunity\s+service\b[^.;]{0,30}"
        r"\b(?:court|probation)\b|"
        r"\b(?:court|probation)\b[^.;]{0,30}"
        r"\bcommunity\s+service\b",
    ),
    "youth_mentoring": (
        r"\bbig\s+brothers\s+big\s+sisters\b|"
        r"\byouth\s+mentor\w*\b|\bteen\s+mentor\w*\b",
        r"\bmentoring\s+(?:program|programs|services?)\b"
        r"[^.;]{0,30}\b(?:youth|teens?|teenagers?|kids?|"
        r"children|students?|young\s+people)\b|"
        r"\bschool[- ]based\s+mentoring\b|"
        r"\bcommunity[- ]based\s+mentoring\b",
        r"\b(?:mentors|mentoring)\b[^.;]{0,35}"
        r"\b(?:youth|teens?|teenagers?|kids?|children|"
        r"students?|young\s+people)\b",
    ),
    "notary_help": (
        r"\bnotary\s+(?:public|services?)\b|"
        r"\bnotarization\s+services?\b",
        r"\bnotary\b[^.;]{0,25}\b(?:available|free|"
        r"by\s+appointment|on\s+staff|offered|provided)\b|"
        r"\b(?:free|offers?|offering|provides?|providing)"
        r"\b[^.;]{0,25}\bnotary\b",
    ),
    "haircuts": (
        r"\bhaircuts?\b|\bhair\s+cuts?\b",
        r"\bbarber\s+shop\b|\bbarbershop\b|"
        r"\bbarber\b[^.;]{0,25}\b(?:cuts?|haircuts?|free)\b",
    ),
}

# One combined pattern per type: the same rules, one scan of the
# text instead of one per phrase, which matters when a backfill
# or a counts page derives thousands of rows.
_RULES_RE = {code: re.compile("|".join("(?:%s)" % p for p in patterns))
             for code, patterns in _RULES.items()}

# --- Utility bills, weighed together -------------------------------------
# Explicit electric help, generic utility/energy bill help, and the
# named energy programs. Weatherization wording ("energy costs",
# "energy-efficient", "Department of Energy") matches none of
# these on purpose.
_EXPLICIT_POWER = [re.compile(p) for p in (
    r"\b(?:electric|power)\s+(?:bills?|assistance|help|aid|"
    r"service|account|deposits?|payments?|utility)\b",
    r"\belectricity\b|\bkeep\s+the\s+lights\s+on\b|"
    r"\blights\s+(?:bill|cut\s+off|turned\s+off)\b",
    r"\b(?:electric|power)\b[^.;]{0,28}?\bbills\b",
    r"\b" + _HELP + r"\b[^.;]{0,32}?\b(?:electric|power|"
    r"electricity)\b",
    r"\b(?:rent|water|gas|food|clothing|medications?|fuel)"
    + _LIST + r"(?:electric|power)\b",
    r"\b(?:electric|power)" + _LIST + r"(?:water|gas|rent|"
    r"food|fuel|propane)\b",
    r"\benergyshare\b|\bshare\s+the\s+light\b|"
    r"\bneighbor\s+to\s+neighbor\b|\bdollar\s+energy\b|"
    r"\boperation\s+round\s+up\b|\bhelping\s+hand\s+foundation\b",
    r"\bduke\s+energy\s+(?:help|assistance|program)\b|"
    r"\bappalachian\s+power\b[^.;]{0,40}?\b(?:bill|shut|"
    r"assistance|help)\b",
    r"\bshut[- ]?off\s+notice\b|\bdisconnect(?:ion)?\s+notice\b|"
    r"\bdisconnection\b",
    r"\belectrical\s+bills?\b|\bbill\s+round[- ]?up\b|"
    r"\bround[- ]?up\s+program\b[^.;]{0,40}?\belectric\b",
)]
_GENERIC_UTILITY = [re.compile(p) for p in (
    r"\butilit(?:y|ies)\s+(?:assistance|help|aid|bills?|"
    r"payments?|support|vouchers?|program|funds?|loss|"
    r"service|emergency|relief)\b",
    r"\b" + _HELP + r"\b[^.;]{0,45}?\butilit(?:y|ies)\b",
    r"\b(?:rent\w*|mortgage|food|clothing|prescriptions?|"
    r"medications?|fuel|housing|heat|heating|medical|clothes)"
    + _LIST + r"utilit(?:y|ies)\b",
    r"\butilit(?:y|ies)" + _LIST + r"(?:rent\w*|mortgage|food|"
    r"clothing|prescriptions?|medications?|fuel|housing|"
    r"water|electric|support|heating|heat|other|medical|"
    r"eviction|crisis|car)\b",
    r"\butilities\s+only\b|\butility/fuel\b|\butility\s+and\s+"
    r"rent\b",
    r"\benergy\s+(?:assistance|help|aid|bills?|payments?|"
    r"program|funds?|crisis)\b",
    r"\b" + _HELP + r"\b[^.;]{0,25}?\benergy\s+bills?\b",
    r"\benergy\s+bill\s+help\b|\bhome\s+energy\s+"
    r"(?:assistance|help)\b",
    r"\butility\s+(?:cut[- ]?offs?|shut[- ]?offs?|deposits?|"
    r"stabilization|needs|crisis|connection|financial|"
    r"providers?)\b|\bpay\w*\s+utilit(?:y|ies)\b",
)]
_ENERGY_PROGRAM = [re.compile(p) for p in (
    r"\blieap\b|\bliheap\b|\blow[- ]income\s+energy\s+"
    r"assistance\b|\bcrisis\s+intervention\s+program\b",
    r"\benergy\s+assistance\s+program\b",
)]


_EXPLICIT_POWER_RE = re.compile(
    "|".join("(?:%s)" % p.pattern for p in _EXPLICIT_POWER))
_GENERIC_UTILITY_RE = re.compile(
    "|".join("(?:%s)" % p.pattern for p in _GENERIC_UTILITY))
_ENERGY_PROGRAM_RE = re.compile(
    "|".join("(?:%s)" % p.pattern for p in _ENERGY_PROGRAM))
_UTILITY_WORD = re.compile(r"\butilit(?:y|ies)\b")
_SPECIFIC_BEFORE = re.compile(r"\b(?:water|sewer|gas)\s*$")
_SPECIFIC_AFTER = re.compile(
    r"^\s*(?:assistance|help|aid|bills?|program|payments?)?\s*"
    r"(?:for|with|-)\s*(?:water|sewer|gas)\b")


def _generic_utility_counts(text):
    """True when generic utility/energy help is not water/gas only.

    "Utility assistance", "rent, utilities, heating fuel" and
    "utility or water bills" are the ordinary office that pays an
    electric bill, even when heating or water is named too. A row
    is kept out of power bills only when every utility word in it
    is itself water/sewer or gas ("water utility assistance",
    "utility help for gas bills"). Energy help with no utility
    word at all counts.
    """
    if not _has(text, _GENERIC_UTILITY_RE):
        return False
    words = [m for m in _UTILITY_WORD.finditer(text)
             if not _negated(text, m)]
    if not words:
        return True
    for match in words:
        before = text[max(0, match.start() - 15):match.start()]
        after = text[match.end():match.end() + 40]
        if not (_SPECIFIC_BEFORE.search(before)
                or _SPECIFIC_AFTER.search(after)):
            return True
    return False


def _utility_types(text, codes):
    """Add power bill help, weighing generic against specific.

    Explicit electric help and the named energy programs always
    count; generic utility/energy bill help counts unless it is
    only water/sewer or only gas (see _generic_utility_counts).
    """
    if (_has(text, _EXPLICIT_POWER_RE)
            or _has(text, _ENERGY_PROGRAM_RE)
            or _generic_utility_counts(text)):
        codes.add("power_bill_help")

# --- Blankets / warm gear, weighed per mention ---------------------------
# Like utility bills above, this cannot be a plain phrase rule:
# the same word is help ("gives blankets"), an appeal ("donate
# blankets", "blanket donations accepted", a coat drive), a sale
# (a thrift store selling coats -- clothing, not gear given out),
# weatherization (a water-heater blanket), or where a person
# already is ("living in tents"). Each mention is read in its own
# clause, so a donation appeal in one sentence never hides gear
# really given out in the next, and gear needs words saying it is
# given/provided/available, not a bare mention.
_WARM_GEAR = re.compile(
    r"\b(?:blankets?|sleeping\s+bags?|tents?|tarps?|"
    r"(?:winter\s+)?coats?|hand\s+warmers?|toe\s+warmers?|"
    r"thermal\s+(?:underwear|socks?|clothing)|long\s+johns|"
    r"(?:winter|cold[- ]weather|warm)\s+"
    r"(?:gear|kits?|supplies|clothing|essentials|closet)|"
    r"(?:winter\s+)?(?:hats|gloves|mittens|scarves|socks))\b")
_WARM_NEVER_BEFORE = re.compile(
    r"\b(?:water[- ]heater|heater|fire|hard|latex|nitrile|"
    r"disposable|rubber|medical|living\s+in|sleeping\s+in|"
    r"residing\s+in|camping\s+in|staying\s+in)\s*$")
_WARM_SALE = re.compile(
    r"\bthrift\b|\bresale\b|\bconsignment\b|\bfor\s+sale\b|"
    r"\bsells\b|\bselling\b|\bsold\b|\bpriced\b")
# "donated winter coats" being provided is real gear, so donated
# is absent here on purpose; donate/donations/collection are the
# appeal.
_WARM_APPEAL_BEFORE = re.compile(
    r"\b(?:donate|donating|donations?|collects?|collecting|"
    r"collection|accepts?|accepting|seeking|needed|wanted|"
    r"gathering|drop[- ]off|bring\s+(?:us|in))\b")
_WARM_APPEAL_AFTER = re.compile(
    r"\b(?:donations?|drive|collection|needed|wanted|accepted|"
    r"welcome|drop[- ]off)\b")
_WARM_GIVEN_AFTER = re.compile(
    r"\b(?:distributed|given|provided|handed\s+out)\s+"
    r"(?:to|for|at|during)\b")
_WARM_BEFORE = re.compile(
    r"\b(?:provid\w+|gives?|giving|given|distribut\w+|"
    r"hand\w*\s+out|offers?|offering|suppl(?:y|ies|ied)|"
    r"furnish\w+|available|free|including|includes|such\s+as|"
    r"items|closet|kits?|plus|take|pick\s+up|receives?|"
    r"ask\b[^.;]{0,25}?\bfor|stocked|stocks)\b")
_WARM_AFTER = re.compile(
    r"\b(?:available|on\s+request|distributed|given|provided|"
    r"handed\s+out|ministry|programs?|closet|free|"
    r"to\s+keep\s+warm|in\s+(?:cold|winter)|"
    r"(?:for|to)\s+(?:people|guests|anyone|neighbors|residents|"
    r"those|families|children|kids|babies|men|women|"
    r"unsheltered|homeless|clients|individuals|veterans|"
    r"seniors|the\s+homeless))\b")


def _warm_gear(text):
    """True when one gear mention says the gear is given out."""
    for match in _WARM_GEAR.finditer(text):
        if _negated(text, match):
            continue
        start = max(text.rfind(".", 0, match.start()),
                    text.rfind(";", 0, match.start())) + 1
        ends = [i for i in (text.find(".", match.end()),
                            text.find(";", match.end())) if i != -1]
        end = min(ends) if ends else len(text)
        before, after = text[start:match.start()], text[match.end():end]
        if (_WARM_NEVER_BEFORE.search(before)
                or _WARM_SALE.search(before + after)):
            continue
        if ((_WARM_APPEAL_BEFORE.search(before[-50:])
                or _WARM_APPEAL_AFTER.search(after[:40]))
                and not _WARM_GIVEN_AFTER.search(after)):
            continue
        if ("closet" in match.group()
                or _WARM_BEFORE.search(before[-100:])
                or _WARM_AFTER.search(after[:80])):
            return True
    return False


# The Dec 10, 2026 types, also read from intake words ("ask at
# the desk for a blanket", "use the public computers") the way a
# direct meal is. No other type is derived from intake: intake
# routinely names referrals and papers, not help given here.
_NEW_TYPES = ("blankets_warm_gear", "street_outreach",
              "wifi_computers_charging")


def _new_type_codes(text):
    codes = {c for c in _NEW_TYPES[1:] if _has(text, _RULES_RE[c])}
    if _warm_gear(text):
        codes.add("blankets_warm_gear")
    return codes


# Veterans Affairs in the original, un-lowercased text: "VA
# clinic", "VA benefits", never "Danville, VA" or "accepts VA".
_VA_AFFAIRS = re.compile(
    r"\bVA\s+(?i:benefits?|hospital|clinic|medical|health|claims?|"
    r"disability|enrollment|home|center|centre|pension|loans?|"
    r"care|facilit\w+|services?)\b|\bVeterans\s+Affairs\b|"
    r"\bDepartment\s+of\s+Veterans\b")

# A 211 line is named as one. A food bank whose description says
# "dial 2-1-1 to find a pantry" is still a food bank.
_211_NAME = re.compile(r"(?:^|\b)(?:211|2-1-1)(?:\b|$)")

# Primary-category defaults: (code to add, codes that make it
# unnecessary or wrong). Applied only when the text named nothing
# in that family.
_CATEGORY_DEFAULTS = {
    "food": ("food_pantry_groceries",
             {"food_pantry_groceries", "hot_meals", "food_benefits"}),
    "clothing": ("clothing", {"clothing"}),
    "shelter": ("emergency_shelter",
                {"emergency_shelter", "transitional_housing",
                 "permanent_affordable_housing", "rental_assistance",
                 "mortgage_assistance", "eviction_prevention",
                 "recovery_housing_support", "domestic_violence",
                 "winter_shelter", "warming_station",
                 "home_repair_weatherization"}),
    "domestic_violence": ("domestic_violence", {"domestic_violence"}),
    "mental_health": ("mental_health", {"mental_health"}),
    "addiction": ("addiction_treatment",
                  {"addiction_treatment", "detox",
                   "recovery_housing_support"}),
    "medical": ("medical_care",
                {"medical_care", "dental_care", "vision_care",
                 "pharmacy_prescription_help", "pregnancy_maternal",
                 "hospice", "home_health", "mental_health"}),
    "childcare": ("childcare", {"childcare"}),
    "education": ("education_ged",
                  {"education_ged", "job_training", "youth_services",
                   "childcare"}),
    "legal_aid": ("legal_aid", {"legal_aid"}),
    "transport": ("transportation", {"transportation"}),
    "jobs": ("employment", {"employment", "job_training"}),
    "financial_help": ("emergency_financial_help",
                       {"emergency_financial_help", "rental_assistance",
                        "mortgage_assistance", "power_bill_help",
                        "gas_heating_cooling_help",
                        "water_sewer_bill_help", "public_benefits",
                        "tax_help", "permanent_affordable_housing",
                        "home_repair_weatherization", "car_repair",
                        "burial_funeral_help", "id_documents"}),
    "home_health": ("home_health", {"home_health", "hospice"}),
}

# Explicit statements that block a category default, e.g. a
# necessity pantry filed under food that says it is not one.
_DEFAULT_BLOCKED = {
    "food": re.compile(
        r"\bnot\s+(?:a\s+)?food\s+pantry\b|\bnecessities\s+only\b|"
        r"\bno\s+food\b|\bdoes\s+not\s+provide\s+food\b"),
    "clothing": re.compile(
        r"\bbesides\s+clothes\b|\bno\s+(?:clothing|clothes)\b|"
        r"\bnot\s+(?:a\s+)?clothing\b"),
    "shelter": re.compile(
        r"\bno\s+shelter\b|\bnot\s+(?:a\s+)?shelter\b|"
        r"\bdoes\s+not\s+(?:provide|operate|run)\s+"
        r"(?:a\s+)?shelter\b"),
}


def derive_help_types(resource):
    """Help-type codes for a resource, in HELP_TYPES order.

    ``resource`` may be a dict or a sqlite/libsql row; missing
    fields are treated as absent. Always returns at least one
    code (``other_help`` when nothing else fits).
    """
    name = _field(resource, "name") or ""
    description = _field(resource, "description") or ""
    eligibility = _field(resource, "eligibility") or ""
    category = (_field(resource, "category") or "").strip()
    audience_raw = _field(resource, "audience") or ""
    if isinstance(audience_raw, (list, tuple, set)):
        audience = {str(a).strip() for a in audience_raw}
    else:
        audience = {a.strip() for a in str(audience_raw).split(",")}

    # Referral lines first: they mention everything and give none
    # of it directly.
    if _211_NAME.search(str(name)):
        return ["information_referral"]

    original = " . ".join(str(p) for p in (name, description,
                                           eligibility) if p)
    text = _prepare(original)

    codes = set()
    for code, pattern in _RULES_RE.items():
        if _has(text, pattern):
            codes.add(code)
    _utility_types(text, codes)
    codes |= _new_type_codes(text)
    intake = _field(resource, "intake_how")
    if intake:
        codes |= _new_type_codes(_prepare(str(intake)))

    if _VA_AFFAIRS.search(original):
        codes.add("veterans_services")
    # The two selective audiences (see the module docstring).
    if "veterans" in audience:
        codes.add("veterans_services")
    if "immigrants" in audience:
        codes.add("immigrant_refugee_services")

    # A crisis line in a mental-health or addiction row is crisis
    # help even when the sentence never repeats "mental health";
    # a domestic-violence crisis line stays domestic violence.
    if category in ("mental_health", "addiction") and _has(
            text, re.compile(
                r"\bcrisis\s+(?:line|helpline|hotline|services|"
                r"intervention|help|center|unit|response)\b|"
                r"\b24[- ]hour\s+crisis\b")):
        codes.add("crisis_suicide_help")

    # A vague utility row is bill help; a weatherization row is
    # not, and neither is one that already named its utility.
    if category == "utility_help" and not codes & {
            "power_bill_help", "gas_heating_cooling_help",
            "water_sewer_bill_help", "phone_internet_help",
            "home_repair_weatherization"}:
        codes.add("power_bill_help")

    default = _CATEGORY_DEFAULTS.get(category)
    if default:
        code, family = default
        blocked = _DEFAULT_BLOCKED.get(category)
        if not codes & family and not (blocked and blocked.search(text)):
            codes.add(code)

    if not codes:
        codes.add("other_help")
    return _ordered(codes)


# ---------------------------------------------------------------------------
# Free-text search synonyms
# ---------------------------------------------------------------------------
# What a person types, not what a directory calls it: lights,
# rent, diapers, GED, a ride, funeral. Label phrases from
# config.HELP_TYPES are matched automatically on top of these, so
# every type is searchable by its own name as well.

_SEARCH_RULES = {
    "food_pantry_groceries": r"\bfood\b|\bgroceries\b|\bpantry\b|\bhungry\b|\bfood\s+bank\b",
    "hot_meals": r"\bhot\s+meals?\b|\bmeals?\b|\bsoup\s+(?:kitchen|truck|van)\b|\bdinner\b|\blunch\b|\bbreakfast\b|\bmeals\s+on\s+wheels\b|\bbag\s+lunch\b|\bsack\s+lunch\b|\bsandwich\w*\b|\bgrab[- ]and[- ]go\b|\bmobile\s+(?:meals?|kitchen)\b",
    "food_benefits": r"\bsnap\b|\bwic\b|\bfood\s+stamps\b|\bebt\b",
    "clothing": r"\bcloth\w*\b|\bshoes\b|\bcoats?\b|\bthrift\b|\buniforms?\b",
    "emergency_shelter": r"\bshelter\b|\bhomeless\w*\b|\bnowhere\s+to\s+(?:sleep|stay|go)\b|\bplace\s+to\s+sleep\b|\bwarming\b",
    "winter_shelter": r"\bwinter\s+shelter\b|\bwhite\s+flag\b|\bcode\s+blue\b|\bcold[- ]weather\b|\boverflow\b|\bhypothermia\b|\bseasonal\s+shelter\b|\bfreezing\b|\bcold\s+tonight\b",
    "warming_station": r"\bwarming\b|\bwarm[- ]up\b|\bwhite\s+flag\b|\bcode\s+blue\b|\bget\s+warm\b|\bout\s+of\s+the\s+cold\b",
    "transitional_housing": r"\btransitional\b|\bbridge\s+housing\b",
    "permanent_affordable_housing": r"\baffordable\s+housing\b|\bpublic\s+housing\b|\bhousing\s+authority\b|\bsection\s+8\b|\bapartments?\b|\bpermanent\s+housing\b|\bsubsidized\b",
    "rental_assistance": r"\brent\w*\b|\bsecurity\s+deposit\b|\bdeposit\s+help\b|\bhousing\s+choice\b|\bsection\s+8\b",
    "mortgage_assistance": r"\bmortgage\b|\bforeclosure\b|\bhouse\s+payment\b",
    "eviction_prevention": r"\bevict\w*\b|\bkicked\s+out\b|\blandlord\b",
    "power_bill_help": r"\bpower\s+(?:bill|help|assistance)\b|\belectric\w*\b|\blights\b|\butilit\w+\b|\benergy\s+(?:bill|help|assistance)\b|\blieap\b|\bliheap\b|\benergyshare\b|\bshut[- ]?off\b|\bdisconnect\w*\b",
    "gas_heating_cooling_help": r"\bheating\b|\bheat\s+(?:bill|help)\b|\bgas\s+(?:bill|help|utility)\b|\bpropane\b|\bfuel\s+(?:oil|help|assistance)\b|\bcooling\b|\blieap\b|\bliheap\b|\bkerosene\b|\bair\s+condition\w+\b",
    "water_sewer_bill_help": r"\bwater\s+(?:bill|help|assistance)\b|\bsewer\b",
    "phone_internet_help": r"\bphone\b|\binternet\b|\bwi[- ]?fi\b|\bbroadband\b|\bcell\s+phone\b",
    "emergency_financial_help": r"\bemergency\s+(?:money|financial|assistance|help|funds?)\b|\bfinancial\s+(?:help|assistance)\b|\bhelp\s+paying\s+bills\b|\bbills\b",
    "public_benefits": r"\bbenefits\b|\bmedicaid\b|\bmedicare\b|\btanf\b|\bwork\s+first\b|\bsocial\s+security\b|\bssi\b|\bssdi\b|\bunemployment\b|\bdss\b|\bsocial\s+services\b",
    "veterans_services": r"\bveterans?\b|\bvets\b|\bvet\s+(?:benefits|services|help|center|clinic|hospital)\b|\bmilitary\b|\bssvf\b|\bhud[- ]vash\b|\bva\s+(?:benefits?|hospital|clinic|medical|health|claims?|disability|care|home|center|services?)\b",
    "seniors_aging_services": r"\bseniors?\b|\bolder\s+adults\b|\belderly\b|\baging\b|\bsenior\s+center\b",
    "disability_services": r"\bdisabilit\w+\b|\bdisabled\b|\bindependent\s+living\b|\bblind\b|\bdeaf\b|\bautism\b|\bspecial\s+needs\b|\bwheelchair\b",
    "kids_with_disabilities": r"\bdisabled\s+(?:children|child|kids?)\b|\bchildren\s+with\s+disabilit\w+\b|\bkids?\s+with\s+disabilit\w+\b|\bspecial\s+needs\s+(?:kids?|child|children)\b|\bearly\s+intervention\b|\bchild\s+find\b|\bspecial\s+education\b|\bautism\s+(?:help|services?|support)\s+for\s+(?:my\s+|a\s+)?(?:child|kid)\b",
    "medical_care": r"\bmedical\b|\bclinic\b|\bdoctor\b|\bhealth\s+(?:care|center|clinic|department)\b|\bhospital\b|\bprimary\s+care\b|\bsick\b",
    "dental_care": r"\bdental\b|\bdentist\b|\bteeth\b|\btooth\b|\bdentures\b",
    "vision_care": r"\bvision\b|\beye\s+(?:care|exam|clinic)\b|\beyeglasses\b|\bglasses\b|\boptometrist\b",
    "pharmacy_prescription_help": r"\bpharmacy\b|\bprescriptions?\b|\bmedications?\b|\bmedicines?\b|\bmeds\b",
    "pregnancy_maternal": r"\bpregnan\w+\b|\bprenatal\b|\bmaternal\b|\bpostpartum\b|\bdoula\b",
    "home_health": r"\bhome\s+health\b|\bhome\s+care\b|\bin[- ]home\s+(?:care|aide)\b|\bhomebound\b|\bcaregiver\b",
    "hospice": r"\bhospice\b|\bpalliative\b|\bend\s+of\s+life\b",
    "mental_health": r"\bmental\s+health\b|\bbehavioral\s+health\b|\bcounseling\b|\btherapy\b|\bdepression\b|\banxiety\b|\bpsychiatr\w+\b",
    "crisis_suicide_help": r"\bsuicid\w+\b|\b988\b|\bcrisis\s+(?:line|helpline|hotline|help)\b|\bmobile\s+crisis\b",
    "addiction_treatment": r"\baddiction\b|\bsubstance\s+(?:use|abuse)\b|\bdrug\s+(?:treatment|help|rehab)\b|\balcohol\s+(?:treatment|help|rehab)\b|\brehab\b|\bopioid\b",
    "detox": r"\bdetox\w*\b|\bwithdrawal\b",
    "recovery_housing_support": r"\brecovery\b|\bsober\s+living\b|\bhalfway\s+house\b|\bnarcan\b|\bnaloxone\b|\bharm\s+reduction\b|\bpeer\s+support\b",
    "domestic_violence": r"\bdomestic\s+(?:violence|abuse)\b|\babused?\b|\bbattered\b|\bdv\b|\bintimate\s+partner\b|\bpartner\s+violence\b|\bfamily\s+violence\b|\bbeing\s+(?:hit|beaten|hurt)\b",
    "sexual_assault": r"\bsexual\s+(?:assault|violence|abuse)\b|\brape\b",
    "human_trafficking": r"\btrafficking\b|\btrafficked\b",
    "legal_aid": r"\blegal\b|\blawyer\b|\battorney\b|\bcourt\s+help\b|\bexpungement\b|\bprotective\s+order\b|\bcustody\b",
    "childcare": r"\bchild\s?care\b|\bday\s?care\b|\bhead\s+start\b|\bpreschool\b|\bpre[- ]?k\b|\bbabysitter\b",
    "diapers_baby_supplies": r"\bdiapers?\b|\bbaby\s+(?:supplies|formula|items|clothes)\b|\bformula\b|\bwipes\b|\bcar\s+seat\b",
    "education_ged": r"\bged\b|\beducation\b|\bdiploma\b|\bliteracy\b|\besl\b|\benglish\s+classes\b|\bcommunity\s+college\b|\btutoring\b|\bschool\b",
    "job_training": r"\bjob\s+training\b|\bworkforce\s+training\b|\bvocational\s+training\b|\bapprenticeship\b|\btraining\s+program\b|\bcertification\b",
    "employment": r"\bjobs?\b|\bemployment\b|\bcareer\s+center\b|\bresume\b|\bncworks\b|\bwork\b|\bunemployment\b",
    "transportation": r"\btransportation\b|\btransit\b|\bbus\b|\brides?\b|\bparatransit\b|\bgas\s+voucher\b|\bgetting\s+around\b",
    "furniture_household_goods": r"\bfurniture\b|\bhousehold\s+(?:goods|items)\b|\bappliances\b|\bmattress\b|\bbeds?\b|\brestore\b",
    "hygiene_showers_laundry": r"\bhygiene\b|\bshowers?\b|\bbaths?\b|\bbathing\b|\blaundry\b|\btoiletries\b|\bsoap\b|\bcleaning\s+supplies\b",
    "blankets_warm_gear": r"\bblankets?\b|\bsleeping\s+bags?\b|\btents?\b|\btarps?\b|\bcoats?\b|\bhand\s+warmers?\b|\bwarm\s+gear\b|\bwinter\s+(?:gear|clothing|coats?)\b|\bgloves\b|\bsocks\b|\bkeep\s+warm\b",
    "street_outreach": r"\bstreet\s+outreach\b|\bhomeless\s+outreach\b|\boutreach\s+(?:teams?|workers?)\b|\bunsheltered\s+outreach\b|\bencampment\s+outreach\b|\bstaying\s+outside\b|\bwon'?t\s+go\s+to\s+a?\s*shelter\b",
    "wifi_computers_charging": r"\bwi[- ]?fi\b|\bcomputers?\b|\bcharg\w*\b|\boutlets?\b|\bwireless\s+internet\b",
    "home_repair_weatherization": r"\bweatherization\b|\bhome\s+repairs?\b|\broof\s+repair\b|\binsulation\b|\bramp\b|\bplumbing\b",
    "car_repair": r"\bcar\s+repairs?\b|\bauto\s+repair\b|\bvehicle\s+repair\b|\bcar\s+help\b",
    "id_documents": r"\bid\b|\bidentification\b|\bbirth\s+certificate\b|\bdriver'?s?\s+license\b|\bdocuments\b|\bvital\s+records\b",
    "tax_help": r"\btax\w*\b|\bvita\b|\btax\s+return\b",
    "reentry": r"\bre[- ]?entry\b|\bformerly\s+incarcerated\b|\bjail\b|\bprison\b|\bjustice[- ]involved\b|\breturning\s+citizens\b|\bexpungement\b",
    "immigrant_refugee_services": r"\bimmigrants?\b|\brefugees?\b|\bimmigration\b|\basylum\b|\bmigrant\b|\bresettlement\b",
    "youth_services": r"\byouth\b|\bteens?\b|\bteenagers?\b|\bafter[- ]school\b|\bmentoring\b|\b4-h\b",
    "family_support_case_management": r"\bcase\s+management\b|\bfamily\s+(?:support|services)\b|\bparenting\b|\bcaregiver\s+support\b|\bcase\s+manager\b",
    "disaster_relief": r"\bdisaster\b|\bred\s+cross\b|\bhurricane\b|\bflood\b|\bhouse\s+fire\b|\bhome\s+fire\b|\bfema\b",
    "holiday_school_supplies": r"\bchristmas\b|\bholiday\s+(?:help|toys|gifts|assistance)\b|\btoys\s+for\s+tots\b|\bschool\s+supplies\b|\bbackpacks?\b|\bthanksgiving\b",
    "pet_help": r"\bpets?\b|\bdog\s+food\b|\bcat\s+food\b|\bspay\b|\bneuter\b|\bveterinary\b|\banimal\s+shelter\b",
    "burial_funeral_help": r"\bburial\b|\bfuneral\b|\bcremation\b|\bheadstone\b|\bgrave\s+marker\b",
    "support_groups": r"\bsupport\s+groups?\b|\bgrief\s+group\b|\baa\s+meeting\b|\bna\s+meeting\b|\bal-anon\b|\b12[- ]step\b|\btwelve\s+step\b|\bsmart recovery\b|\bcelebrate recovery\b|\bmeetings?\b|\b(?:alcoholics|narcotics|gamblers|overeaters|codependents)\s+anonymous\b|\bnar-anon\b|\bgriefshare\b|\bgrief\s+share\b|\balateen\b|\bnarateen\b|\bcoda\b|\bnami\s+(?:connection|family\s+support|support\s+group)\b|\bdbsa\b|\boa\s+meeting\b|\bga\s+meeting\b|\bcoda\s+meeting\b|\baca\s+meeting\b|\ba\s+a\s+meeting\b|\brecovery\s+meetings?\b|\bgrief\s+support\b|\bfamily\s+support\s+group\b|\bdepression\s+and\s+bipolar\s+support\b|\badult\s+children\s+of\s+alcoholics\b|\bgambling\s+meeting\b",
    "information_referral": r"\b211\b|\b2-1-1\b|\binformation\s+and\s+referral\b|\breferral\s+(?:line|helpline|service)\b",
    "second_chance_housing": r"\bsecond[- ]chance\s+(?:housing|apartment|rental)\b|\bbad credit\s+(?:housing|apartment)\b|\beviction\s+history\b",
    "grants_nonprofits_churches": r"\bgrants?\s+(?:for\s+)?(?:nonprofits?|churches)\b|\bnonprofit\s+grants?\b|\bchurch\s+grants?\b",
    "caregiver_respite": r"\brespite\b|\bcaregiver\s+(?:break|relief)\b",
    "expungement": r"\bexpungement\b|\bexpunge\b|\bclear\s+(?:my\s+)?record\b|\brecord\s+clearing\b",
    "childcare_subsidy": r"\bchild\s?care\s+(?:subsidy|voucher)\b|\bsubsidized\s+child\s?care\b",
    "fair_chance_employment": r"\bfair[- ]chance\b|\bsecond[- ]chance\s+(?:jobs?|employment|hiring)\b|\bfelony[- ]friendly\s+jobs?\b",
    "household_maintenance_chores": r"\b(?:leaky faucet|mowing|lawn|cleaning|chores?|furniture assembly|household maintenance)\b",
    "errands_logistics": r"\b(?:errands?|groceries picked up|packages?|returns?|repair technician)\b",
    "moving_heavy_lifting": r"\b(?:moving|heavy lifting|hauling|yard waste|old appliances?)\b",
    "caregiving_support": r"\b(?:watch (?:my )?kids|walk (?:my )?dog|check on (?:my )?neighbor|caregiving|crisis nursery)\b",
    "device_troubleshooting": r"\b(?:phone setup|wi-fi|malware|lost password|device help|tech help)\b",
    "online_navigation_scams": r"\b(?:online forms?|scams?|fraud|book online|digital forms?)\b",
    "administrative_paperwork": r"\b(?:paperwork|insurance help|taxes|translate|organize bills)\b",
    "job_career_prep": r"\b(?:resume|cover letter|interview practice)\b",
    "budgeting_bills": r"\b(?:budget|bills help|utility rates?|expenses)\b",
    "meal_prep_nutrition": r"\b(?:meal prep|nutrition|cooking classes|kitchen skills)\b",
    "health_advocacy": r"\b(?:health advocate|doctor visit|medications? organized|post-surgery|patient navigator)\b",
    "major_life_changes": r"\b(?:downsizing|new neighborhood|after a loss|life changes?)\b",
    "companionship": r"\b(?:lonely|isolation|companionship|friendly caller|someone to talk to)\b",
    "accountability_motivation": r"\b(?:workout partner|study buddy|accountability|motivation|stay on track)\b",
    "decision_making_support": r"\b(?:second opinion|major purchase|mediation|dilemma|decision)\b",
    "after_a_death": r"\b(?:after a death|someone died|death certificate|probate|grief|burial help|funeral help)\b",
    "no_insurance_help": r"\b(?:no insurance|uninsured|free clinic|sliding scale|charity care|medicaid)\b",
    "noise_crowd_buffers": r"\b(?:loud stores?|crowds?|sensory|noise|airport help)\b",
    "physical_stability_escort": r"\b(?:ice|gravel|stairs|escort|arm to hold|stability)\b",
    "audio_translation_hearing": r"\b(?:hard of hearing|deaf|asl|repeat what|relay|captioned)\b",
    "color_visual_checks": r"\b(?:colorblind|matching socks|meat cooked|bruise|low vision|be my eyes)\b",
    "period_supplies": r"\b(?:period supplies|period products|menstrual products|pads and tampons|tampons|feminine hygiene)\b",
    "hearing_help": r"\b(?:hearing aids?|hearing help|deaf services|amplified phones?)\b",
    "medical_equipment_loans": r"\b(?:loan closet|lending closet|medical equipment|borrow a wheelchair|wheelchair loan)\b",
    "mail_voicemail_help": r"\b(?:mailing address|general delivery|voicemail|voice mail|receive mail|mail service)\b",
    "leaving_foster_care": r"\b(?:aging out|aged out|foster youth|leaving foster care|former foster)\b",
    "address_confidentiality": r"\b(?:address confidentiality|safe at home|confidential address|substitute address)\b",
    "work_clothes_tools": r"\b(?:work clothes|interview clothes|interview clothing|career closet|dress for success|work boots)\b",
    "computers_to_keep": r"\b(?:refurbished computers?|refurbished laptops?|free computer|free laptop|cheap computer|computer to keep)\b",
    "pet_fostering_boarding": r"\b(?:pet fostering|pet foster|pet boarding|foster my (?:dog|cat|pet)|board my (?:dog|cat|pet))\b",
    "medical_respite": r"\b(?:medical respite|recuperative care|respite bed|too sick for (?:a )?shelter)\b",
    "representative_payee": r"\b(?:representative payee|payee|someone to (?:pay|manage) (?:my|their|the) bills|money management)\b",
    "storage_help": r"\b(?:storage help|storage unit|store my (?:stuff|things|belongings|furniture)|pay for storage)\b",
    "kinship_care": r"\b(?:kinship|grandparents? raising|raising (?:my|her|his|their) grandchildren|relative caregiver)\b",
    "quit_smoking_help": r"\b(?:quit smoking|stop smoking|quitline|quit now|nicotine|vaping|tobacco)\b",
    "assistive_technology": r"\b(?:assistive technology|device loan|borrow a device|communication device|adaptive (?:computer|equipment))\b",
    "hiv_aids_services": r"\b(?:hiv|aids|ryan white)\b",
    "family_planning": r"\b(?:family planning|birth control|contraception|planned parenthood)\b",
    "car_seat_help": r"\b(?:car seat|seat check|booster seat|child passenger)\b",
    "hospital_lodging": r"\b(?:ronald mcdonald|fisher house|hospital lodging|stay near (?:the )?hospital|hospitality house)\b",
    "peer_warmline": r"\b(?:warm ?line|talk line|peer line|someone to talk to)\b",
    "gambling_help": r"\b(?:gambling|gambler|gambling problem|betting problem)\b",
    "eating_disorder_help": r"\b(?:eating disorder|anorexia|bulimia|binge eating)\b",
    "incarcerated_families": r"\b(?:parent in (?:jail|prison)|incarcerated parent|prison visiting|children of (?:prisoners|incarcerated))\b",
    "service_animal_help": r"\b(?:service (?:dog|animal)|guide dog|assistance dog)\b",
    "emergency_vouchers": r"\b(?:hotel voucher|motel voucher|gas voucher|bus pass|bus voucher|voucher for (?:a )?(?:hotel|motel|room))\b",
    "home_delivered_meals": r"\bmeals\s+on\s+wheels\b|\bhome[- ]delivered\s+meals?\b|\bdelivered\s+meals?\b|\bmeal\s+delivery\b|\bmeals\s+delivered\b",
    "medicare_counseling": r"\bmedicare\s+(?:counseling|counselor|help|advice)\b|\bshiip\b|\bvicap\b|\bship\s+(?:counseling|program)\b",
    "health_insurance_enrollment": r"\binsurance\s+(?:navigator|enrollment)\b|\bmarketplace\s+(?:enrollment|navigator)\b|\bnavigators?\b|\bhealthcare\.gov\b|\benroll\s+(?:in\s+)?(?:health\s+)?insurance\b|\bsign\s+up\s+for\s+(?:health\s+)?insurance\b",
    "credit_counseling": r"\bcredit\s+counseling\b|\bdebt\s+(?:counseling|management|help)\b|\bcredit\s+card\s+debt\b|\bnfcc\b|\bcredit\s+advice\b",
    "mediation": r"\bmediation\b|\bmediators?\b|\bconflict\s+resolution\b|\bdispute\s+resolution\b",
    "community_service_placement": r"\bcourt[- ]ordered\s+(?:community\s+)?service\b|\bcommunity\s+service\s+(?:hours|placement)\b|\bcommunity\s+service\b",
    "youth_mentoring": r"\bmentoring\b|\bmentors?\b|\bbig\s+brothers\b|\bbig\s+sisters\b",
    "notary_help": r"\bnotary\b|\bnotarize\w*\b|\bnotarized\b",
    "haircuts": r"\bhaircuts?\b|\bbarber\w*\b|\bhair\s+cut\b",
}

_SEARCH_RE = {code: re.compile(p) for code, p in _SEARCH_RULES.items()}


def _label_phrases():
    """Each type's own plain-language name, as search phrases.

    "Food Pantry / Groceries" is found by "food pantry" and by
    "groceries"; the code itself ("rental_assistance") works too.
    """
    phrases = {}
    for code, label in HELP_TYPES.items():
        parts = [p.strip().lower() for p in label.split("/")]
        parts.append(code.replace("_", " "))
        parts.append(code)
        phrases[code] = [re.compile(r"\b" + re.escape(p) + r"\b")
                         for p in parts if len(p) > 2]
    return phrases


_LABEL_RE = _label_phrases()


def search_help_types(query):
    """Help-type codes a free-text query is asking about.

    Returns a set of codes. Synonyms are what people type
    ("lights", "rent", "diapers", "GED", "a ride", "funeral"),
    and every type also answers to its own label.

    "VA" needs care: in this directory it is as often Virginia as
    Veterans Affairs. A lowercase "va" on its own matches
    nothing, "va benefits" / "va clinic" match veterans, and an
    uppercase VA matches veterans unless it is written as a
    place ("Richmond, VA", "Richmond, VA 23219").
    """
    if not query:
        return set()
    original = str(query)
    text = original.lower().replace("’", "'")
    codes = set()
    for code, pattern in _SEARCH_RE.items():
        if pattern.search(text):
            codes.add(code)
    for code, patterns in _LABEL_RE.items():
        if any(p.search(text) for p in patterns):
            codes.add(code)
    # Uppercase VA, with place-name VA removed first.
    without_places = re.sub(r",\s*VA\b(?:\s+\d{5}(?:-\d{4})?)?",
                            " ", original)
    without_places = re.sub(r"\bVA\s+\d{5}\b", " ", without_places)
    if re.search(r"\bVA\b", without_places):
        codes.add("veterans_services")
    return codes


# ---------------------------------------------------------------------------
# Backfill
# ---------------------------------------------------------------------------


def backfill_help_types(db, batch_size=1000):
    """Fill blank resources.help_types, a batch at a time.

    Assumes the column already exists. Only NULL or empty rows
    are touched, so the run is idempotent and wave-supplied codes
    are never overwritten; a second run updates nothing. Rows are
    read ``batch_size`` at a time, grouped by their derived tag
    string, and written back in small id chunks (well under any
    sqlite/libsql variable limit), committing after each batch so
    a long Turso run keeps its progress and never holds one giant
    transaction. Works with sqlite3 and with the libsql wrapper
    in db.py: ``db.execute(sql, params)``, dict-like rows,
    ``db.commit()``. Returns how many rows were updated.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")
    updated = 0
    while True:
        rows = db.execute(
            "SELECT id, name, category, description, audience, "
            "eligibility FROM resources "
            "WHERE help_types IS NULL OR help_types = '' "
            "LIMIT ?", (batch_size,)).fetchall()
        if not rows:
            return (updated + _retag_winter(db) + _retag_meals(db)
                    + _retag_new_types(db))
        by_tags = {}
        for row in rows:
            tags = ",".join(derive_help_types(row))
            by_tags.setdefault(tags, []).append(row["id"])
        for tags, ids in by_tags.items():
            for start in range(0, len(ids), 200):
                chunk = ids[start:start + 200]
                placeholders = ",".join("?" * len(chunk))
                db.execute(
                    "UPDATE resources SET help_types = ? "
                    "WHERE id IN (%s)" % placeholders,
                    tuple([tags] + chunk))
        db.commit()
        updated += len(rows)


def _retag_winter(db):
    """Add the newer winter / warming codes to stored rows whose
    own words plainly carry them. Only candidate rows are read,
    only those two codes are ever added, and a second run changes
    nothing."""
    rows = db.execute(
        "SELECT id, name, category, description, audience,"
        " eligibility, help_types FROM resources"
        " WHERE help_types IS NOT NULL AND help_types != ''"
        " AND help_types NOT LIKE '%winter_shelter%'"
        " AND (lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '') || ' ' ||"
        " COALESCE(eligibility, '')) LIKE '%winter%'"
        " OR lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '')) LIKE '%warming%'"
        " OR lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '')) LIKE '%white flag%'"
        " OR lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '')) LIKE '%code blue%'"
        " OR lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '')) LIKE '%overflow%'"
        " OR lower(COALESCE(name, '') || ' ' ||"
        " COALESCE(description, '')) LIKE '%cold%')").fetchall()
    changed = 0
    for row in rows:
        tags = help_type_list(row)
        if tags != valid_help_types(row["help_types"]):
            db.execute("UPDATE resources SET help_types = ?"
                       " WHERE id = ?", (",".join(tags), row["id"]))
            changed += 1
    if changed:
        db.commit()
    return changed


def _retag_meals(db):
    """Persist hot_meals on stored rows with a direct meal in
    their own words (incl. intake), so counts match search.
    Candidate rows only; idempotent."""
    try:
        rows = db.execute(
            "SELECT id, name, category, description, audience,"
            " eligibility, intake_how, help_types FROM resources"
            " WHERE help_types IS NOT NULL AND help_types != ''"
            " AND help_types NOT LIKE '%hot_meals%'"
            " AND (lower(COALESCE(name,'') || ' ' ||"
            " COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%meal%'"
            " OR lower(COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%lunch%'"
            " OR lower(COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%soup%'"
            " OR lower(COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%dinner%'"
            " OR lower(COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%breakfast%'"
            " OR lower(COALESCE(description,'') || ' ' ||"
            " COALESCE(intake_how,'')) LIKE '%sandwich%')"
        ).fetchall()
    except Exception:
        return 0
    changed = 0
    for row in rows:
        tags = help_type_list(row)
        if tags != valid_help_types(row["help_types"]):
            db.execute("UPDATE resources SET help_types = ?"
                       " WHERE id = ?", (",".join(tags), row["id"]))
            changed += 1
    if changed:
        db.commit()
    return changed


def _retag_new_types(db):
    """Persist the Dec 10 blanket/outreach/WiFi codes on stored
    rows whose own words plainly carry them (incl. intake), so
    counts match the on-read tags. Candidate rows only, only
    codes help_type_list already adds on read, idempotent."""
    text = ("lower(COALESCE(name,'') || ' ' ||"
            " COALESCE(description,'') || ' ' ||"
            " COALESCE(eligibility,'') || ' ' ||"
            " COALESCE(intake_how,''))")
    words = ("blanket", "sleeping bag", "tent", "tarp", "coat",
             "hats", "gloves", "mittens", "scarves", "socks",
             "hand warmer", "warm gear", "outreach", "wi-fi",
             "wifi", "wireless internet", "computer", "charging",
             "outlet")
    try:
        rows = db.execute(
            "SELECT id, name, category, description, audience,"
            " eligibility, intake_how, help_types FROM resources"
            " WHERE help_types IS NOT NULL AND help_types != ''"
            " AND NOT (help_types LIKE '%blankets_warm_gear%'"
            " AND help_types LIKE '%street_outreach%'"
            " AND help_types LIKE '%wifi_computers_charging%')"
            " AND (" + " OR ".join(
                "%s LIKE '%%%s%%'" % (text, w) for w in words) + ")"
        ).fetchall()
    except Exception:
        return 0
    changed = 0
    for row in rows:
        tags = help_type_list(row)
        if tags != valid_help_types(row["help_types"]):
            db.execute("UPDATE resources SET help_types = ?"
                       " WHERE id = ?", (",".join(tags), row["id"]))
            changed += 1
    if changed:
        db.commit()
    return changed
