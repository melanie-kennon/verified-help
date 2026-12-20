"""Right-now and barrier details for Verified Aid.

This module is the one place that understands the in-depth fields
added for the NC + VA deep pass (Dec 10, 2026). Data researchers,
the seed loader, the app, and the data-patch tool all share this
contract:

- ``answers_24_7``: "yes" / "no" / "" — a person answers day and
  night. This is about the phone, not the building.
- ``last_intake``: plain text, e.g. "Last intake 7:00 PM".
- ``after_hours_phone``: plain text phone number.
- ``same_day``: "yes" / "no" / "" — same-day help is published.
- ``barriers``: in seed JSON a dict; stored in the database as
  TEXT holding a JSON object. Keys are BARRIERS below. Values are
  "yes" / "no" only. A missing key means nobody published the
  answer, so the site says "Call to ask". Nothing is guessed.
- ``referral_accepts``: in seed JSON a list of codes from
  REFERRAL_SOURCES; stored as TEXT holding a JSON list.
- ``drop_off``: "yes" / "no" / "" — a professional may bring the
  person in person, where the organization publishes that.
- ``referral_phone``: plain text. Only ever a published number.
- ``check_method``: "website" / "phone" / "" — how the listing
  was last checked.
- ``funding_status``: optional plain text, dated in the text
  itself (e.g. "Rent funds open as of 2026-12-10, per website").
  It is never presented as a live balance.
- Winter / warming fields, all optional plain text:
  ``season_dates`` (e.g. "Dec 1, 2026 - Mar 31, 2027"),
  ``temp_threshold`` (e.g. "Opens below 32F"), ``check_in_time``
  (check-in window; ``last_intake`` still holds the last intake),
  ``pickup_points`` (pickup points and transport, in the
  organization's published words), and ``season_status`` (e.g.
  "2026-27 confirmed" or "Last season - call to confirm"). A
  winter listing is only ever called confirmed when
  ``season_status`` plainly says so; anything else is labeled
  call to confirm. Stale is never presented as current.

Every field is optional and backward compatible: a listing that
predates these fields reads as unknown / call to ask.

The hours parser here is deliberately conservative. Hours in the
seed are free text copied from what organizations publish
("Mon-Fri 9:00 AM-5:00 PM", "Tue & Thu 10:00am-2:00pm",
"24-hour hotline", but also "3rd Saturday of each month ...",
"Seasonal ...", "by appointment"). The parser only answers
open/closed when the WHOLE text is a plain weekly schedule or a
plain 24/7 statement. Anything with seasons, monthly days,
holidays, appointments, closures, extra programs, or words it
does not fully understand is unknown — the site says so and tells
the professional to call. A wrong "open now" sends a person to a
locked door, so unknown is a feature, not a failure.

Times are read as Eastern time (America/New_York). North Carolina
and Virginia are Eastern; the site says this assumption out loud
wherever open-now is shown.
"""

import datetime
import functools
import json
import re
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")

# New optional columns on resources, in one place so app.py and
# seed.py can never drift apart.
INDEPTH_FIELDS = [
    "answers_24_7", "last_intake", "after_hours_phone", "same_day",
    "after_hours_access",
    "barriers", "referral_accepts", "drop_off", "referral_phone",
    "check_method", "funding_status",
    "season_dates", "temp_threshold", "check_in_time",
    "pickup_points", "season_status",
]

SEASON_FIELDS = ("season_dates", "temp_threshold", "check_in_time",
                 "pickup_points", "season_status")

YES_NO_FIELDS = ("answers_24_7", "same_day", "drop_off")
TEXT_FIELDS = ("last_intake", "after_hours_phone", "after_hours_access",
               "referral_phone", "funding_status") + SEASON_FIELDS

# Barrier key -> (plain question, filter label, value the filter
# needs). Most filters need an explicit "yes". Two need an
# explicit "no", because that is what the professional is asking:
# "no sobriety rule" and "no referral needed" are only true when
# the organization published "no". Unknown never matches a filter.
BARRIERS = {
    "no_id_needed": ("No ID needed", "No ID needed", "yes"),
    "no_insurance_needed": ("No insurance needed",
                            "No insurance needed", "yes"),
    "walk_in": ("Walk-in accepted", "Walk-in", "yes"),
    "couples": ("Couples can stay together", "Couples", "yes"),
    "pets": ("Pets allowed", "Pets allowed", "yes"),
    "wheelchair": ("Wheelchair accessible",
                   "Wheelchair accessible", "yes"),
    "criminal_record_ok": ("Criminal record OK",
                           "Criminal record OK", "yes"),
    "sobriety_required": ("Sobriety required",
                          "No sobriety rule", "no"),
    "referral_required": ("Referral required",
                          "No referral needed", "no"),
    "children": ("Children accepted", "Children accepted", "yes"),
    "medical_needs": ("Medical needs can be met",
                      "Medical needs OK", "yes"),
    "intoxicated_ok": ("Intoxicated person accepted",
                       "Intoxicated OK", "yes"),
}

REFERRAL_SOURCES = {
    "police": "Police / sheriff",
    "ems": "EMS / fire",
    "hospital": "Hospital",
    "jail": "Jail / reentry",
    "school": "School",
    "self": "The person themself",
    "agency": "Another agency",
}

CHECK_METHODS = {
    "website": "Website-checked",
    "phone": "Phone-checked",
}


def field(resource, name):
    """resource[name] for a dict or a database row, else None."""
    if resource is None:
        return None
    try:
        return resource[name]
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def now_eastern():
    """The current time in Eastern time (NC and VA)."""
    return datetime.datetime.now(EASTERN)


# ---------------------------------------------------------------------------
# Normalizing the new fields (seed JSON -> database text)
# ---------------------------------------------------------------------------

def clean_yes_no(value):
    value = str(value or "").strip().lower()
    return value if value in ("yes", "no") else ""


def clean_barriers(raw):
    """A barriers dict with only real keys and yes/no values.

    Accepts a dict (seed JSON), a JSON string (database), or
    None. Unknown keys and anything that is not exactly yes/no
    are dropped, never interpreted.
    """
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else {}
        except ValueError:
            return {}
    if not isinstance(raw, dict):
        return {}
    out = {}
    for key in BARRIERS:
        value = clean_yes_no(raw.get(key))
        if value:
            out[key] = value
    return out


def clean_referral_accepts(raw):
    """Referral source codes, validated, in REFERRAL_SOURCES order.

    Accepts a list (seed JSON), a JSON string (database), or a
    comma-separated string (hand-written patch).
    """
    if isinstance(raw, str):
        text = raw.strip()
        if text.startswith("["):
            try:
                raw = json.loads(text)
            except ValueError:
                return []
        else:
            raw = text.split(",") if text else []
    if not isinstance(raw, (list, tuple, set)):
        return []
    wanted = {str(c).strip().lower() for c in raw}
    return [code for code in REFERRAL_SOURCES if code in wanted]


def normalize_field(name, value):
    """One in-depth field, ready to store as database TEXT.

    barriers -> JSON object text ("" when empty);
    referral_accepts -> JSON list text ("" when empty);
    yes/no and check_method -> validated; text -> stripped.
    """
    if name == "barriers":
        cleaned = clean_barriers(value)
        return json.dumps(cleaned, sort_keys=True) if cleaned else ""
    if name == "referral_accepts":
        cleaned = clean_referral_accepts(value)
        return json.dumps(cleaned) if cleaned else ""
    if name in YES_NO_FIELDS:
        return clean_yes_no(value)
    if name == "check_method":
        value = str(value or "").strip().lower()
        return value if value in CHECK_METHODS else ""
    return str(value or "").strip()


def barriers_of(resource):
    return clean_barriers(field(resource, "barriers"))


def referral_accepts_of(resource):
    return clean_referral_accepts(field(resource, "referral_accepts"))


def barrier_rows(resource):
    """(key, question, 'Yes'/'No'/'Call to ask') for every barrier."""
    known = barriers_of(resource)
    return [(key, label[0],
             {"yes": "Yes", "no": "No"}.get(known.get(key),
                                             "Call to ask"))
            for key, label in BARRIERS.items()]


def matches_barriers(resource, keys):
    """True only when every asked barrier is explicitly published
    with the value the filter needs. Unknown never matches."""
    known = barriers_of(resource)
    return all(key in BARRIERS
               and known.get(key) == BARRIERS[key][2] for key in keys)


def season_confirmed(resource):
    """True only when season_status plainly confirms this season.

    "2026-27 confirmed" counts. "Last season - call to confirm",
    "not confirmed", and a blank field never do.
    """
    text = str(field(resource, "season_status") or "").strip().lower()
    if "confirmed" not in text:
        return False
    return not any(w in text for w in (
        "last season", "not confirmed", "unconfirmed",
        "previous", "call to confirm"))


def season_label(resource):
    """The winter honesty line, or "" with no season information.

    Always ends in a call: even a confirmed winter shelter opens
    on weather and capacity, and this site holds no live beds.
    """
    status = str(field(resource, "season_status") or "").strip()
    if season_confirmed(resource):
        return ("This season confirmed (%s) — still call to confirm "
                "tonight." % status)
    if status:
        return ("Not confirmed for this season: %s — call to "
                "confirm before sending anyone." % status)
    if any(str(field(resource, f) or "").strip()
           for f in SEASON_FIELDS):
        return ("Season not confirmed on this listing — call to "
                "confirm before sending anyone.")
    return ""


def trust_label(resource):
    """The trust record in plain words, from real fields only.

    "Phone-checked, last checked 2026-12-10" when the method is
    recorded; just "Last checked ..." when it is not. The method
    is never assumed.
    """
    method = CHECK_METHODS.get(
        str(field(resource, "check_method") or "").strip().lower())
    checked = str(field(resource, "last_checked") or "").strip()
    parts = []
    if method:
        parts.append(method)
    if checked:
        parts.append("last checked " + checked)
    return ", ".join(parts)


def stale_days(resource, today=None):
    """Days since last_checked, or None when there is no usable
    date. Used for an honest 'call first' badge, never to hide a
    listing by itself."""
    raw = str(field(resource, "last_checked") or "").strip()
    try:
        checked = datetime.date.fromisoformat(raw[:10])
    except ValueError:
        return None
    today = today or now_eastern().date()
    return (today - checked).days


# ---------------------------------------------------------------------------
# Conservative hours parser
# ---------------------------------------------------------------------------

_DAY = (r"(?:mondays?|mon|tuesdays?|tues|tue|wednesdays?|weds|wed|"
        r"thursdays?|thurs|thur|thu|fridays?|fri|saturdays?|sat|"
        r"sundays?|sun)\.?")
_DAY_NUMBERS = {}
for _n, _names in enumerate((
        ("mon", "monday", "mondays"), ("tue", "tues", "tuesday",
                                       "tuesdays"),
        ("wed", "weds", "wednesday", "wednesdays"),
        ("thu", "thur", "thurs", "thursday", "thursdays"),
        ("fri", "friday", "fridays"), ("sat", "saturday",
                                        "saturdays"),
        ("sun", "sunday", "sundays"))):
    for _name in _names:
        _DAY_NUMBERS[_name] = _n

_TIME = r"(?:noon|midnight|\d{1,2}(?::\d{2})?\s*(?:am|pm|noon|midnight)?)"
_RANGE = _TIME + r"\s*(?:-|to)\s*" + _TIME
_RANGES = _RANGE + r"(?:\s*(?:and|,)\s*" + _RANGE + r")*"
_DAYS = (
    r"(?:daily|every day|7 days a week|7 days/week|"
    r"seven days a week|weekdays|weekends?|"
    + _DAY + r"\s*(?:-|through|to)\s*" + _DAY +
    r"|" + _DAY + r"(?:\s*(?:,|and|/)\s*(?:and\s+)?" + _DAY + r")+"
    r"|" + _DAY + r")")
_CLAUSE = re.compile(
    r"(?P<days>" + _DAYS + r")\s*[:,]?\s+(?P<times>" + _RANGES + r")"
    r"|(?P<times2>" + _RANGES + r")\s*,?\s+(?P<days2>" + _DAYS + r")")
_RANGE_RE = re.compile(
    r"(noon|midnight|\d{1,2}(?::\d{2})?\s*(?:am|pm|noon|midnight)?)"
    r"\s*(?:-|to)\s*"
    r"(noon|midnight|\d{1,2}(?::\d{2})?\s*(?:am|pm|noon|midnight)?)")

_ALWAYS = re.compile(
    r"^(?:open |available |answers? |staffed |hotline |crisis line |"
    r"crisis services |emergency department |emergency |"
    r"help line |helpline |intake |call )?"
    r"(?:24/7(?:/365)?"
    r"|24 hours(?: a day)?(?:,? (?:7 days a week|seven days a week|"
    r"7 days/week|year-round|365 days(?: a year)?))?"
    r"|24-hour (?:hotline|crisis line|crisis hotline|help line|"
    r"helpline|intake|access line|line|service|center|shelter))"
    r"(?:,? (?:hotline|crisis line|crisis hotline|emergency hotline|"
    r"help line|helpline|access line|access|7 days a week|"
    r"intake|year-round|365 days a year|\(crisis line\)|"
    r"\(hotline\)|\(warming center\)|through the [a-z ]+ hotline))?"
    r"\.?$")

# Words that make a plain weekly reading unsafe. If any appear,
# the answer is unknown, full stop.
_UNSAFE = re.compile(
    r"seasonal|each month|of the month|monthly|holiday|appointment|"
    r"varies|weather|degree|school year|summer|winter|closed|"
    r"check-in|registration|extended|call|generally|usually|about |"
    r"approximately|on call|as needed|when |if |per |last |first |"
    r"second|third|fourth|fifth|\b[1-5](?:st|nd|rd|th)\b|"
    r"january|february|march|april|june|july|august|september|"
    r"october|november|december|required|recommended|only")

_LABEL_PREFIX = re.compile(
    r"^(?:food pantry|pantry|office hours|office|help line|hotline|"
    r"intake hours|intake|hours|open|administrative hours|clinic|"
    r"center|program|distribution|client services|business hours|"
    r"services|store|closet|kitchen)"
    r"\s*:?\s+")


def _normalize(text):
    text = str(text or "").strip().lower()
    text = text.replace("–", "-").replace("—", "-")
    text = text.replace("a.m.", "am").replace("p.m.", "pm")
    text = text.replace("a.m", "am").replace("p.m", "pm")
    text = text.replace("&", " and ")
    return re.sub(r"\s+", " ", text).strip()


def _day_number(name):
    return _DAY_NUMBERS.get(name.strip().rstrip("."))


def _parse_days(spec):
    spec = spec.strip()
    if spec in ("daily", "every day", "7 days a week", "7 days/week",
                "seven days a week"):
        return list(range(7))
    if spec == "weekdays":
        return [0, 1, 2, 3, 4]
    if spec in ("weekend", "weekends"):
        return [5, 6]
    m = re.fullmatch(r"(.+?)\s*(?:-|through|to)\s*(.+)", spec)
    if m and _day_number(m.group(1)) is not None \
            and _day_number(m.group(2)) is not None:
        start, end = _day_number(m.group(1)), _day_number(m.group(2))
        days, day = [], start
        while True:
            days.append(day)
            if day == end:
                return days
            day = (day + 1) % 7
    days = []
    for part in re.split(r"\s*(?:,|and|/)\s*", spec):
        if not part:
            continue
        number = _day_number(part)
        if number is None:
            return None
        if number not in days:
            days.append(number)
    return days or None


def _time_parts(token):
    token = token.strip()
    if token == "noon":
        return (12, 0, "pm", True)
    if token == "midnight":
        return (12, 0, "am", True)
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|noon|midnight)?",
                     token)
    if not m:
        return None
    hour = int(m.group(1))
    minute = int(m.group(2) or 0)
    if minute > 59 or hour > 23:
        return None
    meridiem = {"noon": "pm", "midnight": "am"}.get(m.group(3),
                                                      m.group(3))
    return (hour, minute, meridiem, bool(m.group(2)))


def _minutes(hour, minute, meridiem):
    if meridiem:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if meridiem == "pm" else 0)
    return hour * 60 + minute


def _parse_range(start_token, end_token):
    start, end = _time_parts(start_token), _time_parts(end_token)
    if start is None or end is None:
        return None
    s_h, s_m, s_mer, s_colon = start
    e_h, e_m, e_mer, e_colon = end
    if not s_mer and not e_mer:
        # Bare "9-5" is unknown. A 24-hour clock reading is only
        # accepted when it could not be a 12-hour one.
        if not (s_colon and e_colon
                and (s_h > 12 or e_h > 12 or s_h == 0 or e_h == 0)):
            return None
        s, e = _minutes(s_h, s_m, None), _minutes(e_h, e_m, None)
    elif s_mer and e_mer:
        s, e = _minutes(s_h, s_m, s_mer), _minutes(e_h, e_m, e_mer)
    elif e_mer:
        # "1:00-3:00 pm", "11:00-1:00 pm": the written meridiem
        # belongs to the end; the start is the same half of the
        # day unless that would run backwards.
        e = _minutes(e_h, e_m, e_mer)
        s = _minutes(s_h, s_m, e_mer)
        if s is not None and e is not None and s >= e:
            s = _minutes(s_h, s_m, "am" if e_mer == "pm" else "pm")
    else:
        s = _minutes(s_h, s_m, s_mer)
        e = _minutes(e_h, e_m, s_mer)
        if s is not None and e is not None and e <= s:
            e = _minutes(e_h, e_m, "am" if s_mer == "pm" else "pm")
    if s is None or e is None or s == e:
        return None
    if e == 0 and s > 0:
        e = 1440
    return (s, e)


@functools.lru_cache(maxsize=8192)
def parse_hours(text):
    """A plain weekly schedule, "always", or None (unknown).

    A schedule is {weekday 0=Monday..6=Sunday: [(start, end), ...]}
    in minutes. An end earlier than its start runs overnight into
    the next day. None means the text was not fully understood and
    nobody should be told open or closed.
    """
    norm = _normalize(text)
    if not norm or norm in ("call to ask", "call", "unknown"):
        return None
    if _ALWAYS.match(norm):
        return "always"
    if _UNSAFE.search(norm) or "(" in norm or "24" in norm:
        # A "24" that was not a plain always-open statement above
        # is mixed text ("office Mon-Fri ...; on call 24/7") and
        # the building's hours cannot be read safely from it.
        return None
    norm = _LABEL_PREFIX.sub("", norm, count=1)
    norm = re.sub(r",? (?:365 days a year|year-round)\.?$", "", norm)
    schedule = {}
    pos = 0
    found = False
    for m in _CLAUSE.finditer(norm):
        # Everything between clauses must be plain separators.
        # One unexplained word makes the whole reading unknown.
        between = norm[pos:m.start()]
        if re.sub(r"[\s;,.]|and", "", between):
            return None
        pos = m.end()
        days = _parse_days(m.group("days") or m.group("days2"))
        times = m.group("times") or m.group("times2")
        if days is None:
            return None
        intervals = []
        for r in _RANGE_RE.finditer(times):
            interval = _parse_range(r.group(1), r.group(2))
            if interval is None:
                return None
            intervals.append(interval)
        if not intervals:
            return None
        found = True
        for day in days:
            schedule.setdefault(day, []).extend(intervals)
    if not found or re.sub(r"[\s;,.]|and", "", norm[pos:]):
        return None
    return schedule


def open_status(text, when=None):
    """'open', 'closed', or 'unknown' for hours text at a time.

    `when` defaults to now in Eastern time. Unknown is returned
    for every text the conservative parser does not fully read.
    """
    parsed = parse_hours(text or "")
    if parsed is None:
        return "unknown"
    if parsed == "always":
        return "open"
    when = when or now_eastern()
    minute = when.hour * 60 + when.minute
    today = when.weekday()
    for start, end in parsed.get(today, []):
        if end > start and start <= minute < end:
            return "open"
        if end < start and minute >= start:
            return "open"
    for start, end in parsed.get((today - 1) % 7, []):
        if end < start and minute < end:
            return "open"
    return "closed"


def resource_open_status(resource, when=None):
    return open_status(field(resource, "hours") or "", when)


def open_label(resource, when=None):
    """Plain words for a card, or "" when there are no hours at all.

    Never a bare claim: open/closed always says it comes from the
    listed hours, Eastern time.
    """
    hours = str(field(resource, "hours") or "").strip()
    if not hours:
        return ""
    status = open_status(hours, when)
    if status == "open":
        return "Open now (from listed hours, Eastern time)"
    if status == "closed":
        return "Closed now (from listed hours, Eastern time)"
    return "Open-now unknown — call to ask"


def parser_coverage(texts):
    """(parsed, nonempty) — how much of a set of hours texts the
    conservative parser can read. For honest reporting."""
    nonempty = [t for t in texts if str(t or "").strip()]
    return (sum(1 for t in nonempty if parse_hours(t) is not None),
            len(nonempty))
