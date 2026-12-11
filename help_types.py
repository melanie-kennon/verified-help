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


def help_type_list(resource):
    """The help types to show for a resource.

    Stored (wave-supplied or backfilled) codes win when they are
    present and valid; otherwise the tags are derived from the
    row itself, so a row nobody has backfilled yet is still
    tagged correctly on the page.
    """
    stored = valid_help_types(_field(resource, "help_types"))
    if stored:
        # Winter shelter and warming station codes are newer than
        # many stored tags. A stored row whose own words plainly
        # say winter / warming / white flag / code blue gains
        # those two codes on read, so cold-weather help is findable
        # before any re-tag runs. No other stored tag is changed.
        text = " ".join(str(_field(resource, f) or "") for f in
                        ("name", "description", "eligibility")).lower()
        if any(w in text for w in (
                "winter", "warming", "white flag", "code blue",
                "overflow", "cold", "hypothermia", "seasonal",
                "second chance", "second-chance", "expungement",
                "respite", "child care subsidy", "childcare subsidy",
                "fair chance", "fair-chance", "nonprofit", "churches")):
            extra = [c for c in derive_help_types(resource)
                     if c in ("winter_shelter", "warming_station",
                              "second_chance_housing",
                              "grants_nonprofits_churches",
                              "caregiver_respite", "expungement",
                              "childcare_subsidy",
                              "fair_chance_employment")]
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
    (r"\blegal\s+(?:name|residents?|guardian)\b", " "),
    (r"\bjob\s+(?:title|description|openings?\s+at)\b", " "),
    (r"\bcrisis\s+(?:pregnancy)\b", "pregnancy"),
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
    "hygiene_showers_laundry": r"\bhygiene\b|\bshowers?\b|\blaundry\b|\btoiletries\b|\bsoap\b|\bcleaning\s+supplies\b",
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
    "support_groups": r"\bsupport\s+groups?\b|\bgrief\s+group\b",
    "information_referral": r"\b211\b|\b2-1-1\b|\binformation\s+and\s+referral\b|\breferral\s+(?:line|helpline|service)\b",
    "second_chance_housing": r"\bsecond[- ]chance\s+(?:housing|apartment|rental)\b|\bbad credit\s+(?:housing|apartment)\b|\beviction\s+history\b",
    "grants_nonprofits_churches": r"\bgrants?\s+(?:for\s+)?(?:nonprofits?|churches)\b|\bnonprofit\s+grants?\b|\bchurch\s+grants?\b",
    "caregiver_respite": r"\brespite\b|\bcaregiver\s+(?:break|relief)\b",
    "expungement": r"\bexpungement\b|\bexpunge\b|\bclear\s+(?:my\s+)?record\b|\brecord\s+clearing\b",
    "childcare_subsidy": r"\bchild\s?care\s+(?:subsidy|voucher)\b|\bsubsidized\s+child\s?care\b",
    "fair_chance_employment": r"\bfair[- ]chance\b|\bsecond[- ]chance\s+(?:jobs?|employment|hiring)\b|\bfelony[- ]friendly\s+jobs?\b",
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
            return updated + _retag_winter(db) + _retag_meals(db)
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
