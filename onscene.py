"""On Scene Tonight: official live feeds, link-outs and guide cards.

Implements the safe "now" items from the Dec 10, 2026 report
``live-help-for-police-fire-ems-and-everyone.md`` -- and its
never-list exactly.  What is here:

- National Weather Service active alerts (NC/VA) and tonight's low,
  from api.weather.gov, cached in memory for minutes, with an honest
  feed-down state.  Expired cache is discarded, never served as
  today.
- FEMA open *disaster* shelters, disaster mode only, from the public
  ArcGIS service verified 2026-12-10 (layer 0, "FEMA Open
  Shelters").  Capacity / population fields exist in that layer and
  are deliberately neither requested nor returned: this app never
  shows a bed count.
- Official link-outs (ReadyNC, Know Your Zone, Red Cross, DriveNC,
  Virginia 511, 988, and the restricted NC BH SCAN / Virginia acute
  psychiatric bed registry *information* pages for eligible users).
  Nothing behind those links is copied, scraped or mirrored.
- Explicit-text-only classifiers and a drop-off checklist for
  listings the directory already holds, plus dated NC/VA guide cards
  linked to official sources.

What is never here, per the report: utility outages, scanner / CAD /
calls for service, unit locations, warrants, mugshots, inmate or
offender lookups, hospital diversion or ER waits, real-time beds,
stitched school-closure / boil-water / cooling lists, court-date
scraping, commercial tow / locksmith / bail / motel / cleanup /
hazmat vendors, personal numbers for officers, magistrates,
chaplains or clinicians, Knox details, and domestic-violence or
foster addresses.  Domestic-violence and hide-address rows get no
on-scene card at all.

"Live" means an official public feed refreshed on a stated schedule.
It never means a bed, a slot or a dollar is available, and a cold
forecast never means a shelter is open.

Pure standard library (urllib; ``requests`` is in requirements.txt
but is not needed).  The network fetcher and the clock are injectable
so tests run with fixtures and no network.  Nothing here reads or
writes the database, the seed, or any template.
"""

import datetime
import json
import os
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
VERIFIED_ON = "2026-12-10"

STATES = ("NC", "VA")
NWS_ALERTS_URL = "https://api.weather.gov/alerts/active?area={area}"
NWS_POINTS_URL = "https://api.weather.gov/points/{lat},{lon}"
FEMA_OPEN_SHELTERS_URL = (
    "https://gis.fema.gov/arcgis/rest/services/NSS/OpenShelters/MapServer")
# Layer 0 ("FEMA Open Shelters") and its field names were read off the
# live service description on 2026-12-10.  There is no per-row
# timestamp field; the service says its database is synchronized
# every morning with the American Red Cross shelter database and that
# FEMA GIS then checks for updates every 20 minutes.
FEMA_QUERY_URL = FEMA_OPEN_SHELTERS_URL + "/0/query"
FEMA_FIELDS = (
    "shelter_name", "address", "city", "state", "zip",
    "shelter_status", "hours_open", "hours_close", "org_name",
    "ada_compliant", "pet_accommodations_code",
    "wheelchair_accessible", "latitude", "longitude",
)
# evacuation_capacity, post_impact_capacity and total_population are
# in the layer and are intentionally absent above: no bed counts.

ALERTS_TTL_SECONDS = 300        # 5 minutes
FORECAST_TTL_SECONDS = 600      # 10 minutes
FEMA_TTL_SECONDS = 600
DEFAULT_TIMEOUT = 8

DISCLAIMER = (
    "Information only, not medical or legal advice and not a "
    "guarantee that a bed, slot or service is available. Call 911 "
    "for emergencies and 988 for a mental-health crisis. Follow "
    "your agency's policy and your own clinical judgment.")

LIVE_MEANING = (
    "Live means an official public feed refreshed on a stated "
    "schedule, plus listings with a visible last-verified date. It "
    "does not mean a bed, a slot, or a dollar is available.")


class FeedError(Exception):
    """A feed could not be fetched or could not be trusted."""


# ---------------------------------------------------------------------------
# Fetching (injectable) and the in-memory cache
# ---------------------------------------------------------------------------

def user_agent(contact=None):
    """The User-Agent NWS requires: ``(site, contact)``.

    ``contact`` wins, then the ``VERIFIED_AID_CONTACT`` environment
    variable, then a safe placeholder that still identifies the app.
    Set the environment variable to a real mailbox before relying on
    the feed in production; NWS uses it to reach the operator if the
    string is ever caught up in a security event.
    """
    contact = (contact or os.environ.get("VERIFIED_AID_CONTACT")
               or "contact@verifiedaid.org")
    contact = re.sub(r"[\r\n()]+", "", str(contact)).strip() \
        or "contact@verifiedaid.org"
    return "(verifiedaid.org, %s)" % contact


def urllib_fetcher(url, headers, timeout=DEFAULT_TIMEOUT):
    """Default fetcher: GET JSON, return ``(payload, headers)``.

    Only https, a bounded body, and JSON or FeedError -- a login page
    or an HTML error must read as "feed down", never as empty data.
    """
    if urllib.parse.urlsplit(url).scheme != "https":
        raise FeedError("refusing a non-https feed URL")
    request = urllib.request.Request(url, headers=dict(headers))
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            body = resp.read(5_000_001)
            response_headers = {k.lower(): v for k, v in resp.headers.items()}
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise FeedError(str(exc) or exc.__class__.__name__)
    if len(body) > 5_000_000:
        raise FeedError("feed response too large")
    try:
        return json.loads(body.decode("utf-8")), response_headers
    except (UnicodeDecodeError, ValueError):
        raise FeedError("feed did not return JSON")


def _parse_time(value):
    """An aware datetime from an ISO string, or None."""
    if isinstance(value, datetime.datetime):
        return value if value.tzinfo else value.replace(tzinfo=EASTERN)
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.datetime.fromisoformat(
            text[:-1] + "+00:00" if text.endswith("Z") else text)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=EASTERN)


def _iso(moment):
    return moment.astimezone(EASTERN).isoformat() if moment else None


def _label_time(moment):
    if not moment:
        return ""
    return moment.astimezone(EASTERN).strftime("%b %-d, %Y %-I:%M %p ET")


class OnSceneClient:
    """Feed client with its own cache, clock and fetcher.

    ``fetcher(url, headers, timeout)`` returns a JSON payload or
    ``(payload, response_headers)`` and raises on failure.  ``clock``
    returns an aware datetime.  One client per process in production
    (see ``default_client``); tests build their own, so no fixture
    can leak into another test through a shared cache.
    """

    def __init__(self, fetcher=None, clock=None, contact=None,
                 timeout=DEFAULT_TIMEOUT):
        self.fetcher = fetcher or urllib_fetcher
        self.clock = clock or (lambda: datetime.datetime.now(EASTERN))
        self.contact = contact
        self.timeout = timeout
        self._cache = {}       # key -> (expires_at, fetched_at, payload)
        self._down_since = {}  # key -> first failure of this outage
        self._lock = threading.Lock()

    # -- plumbing ------------------------------------------------------
    def now(self):
        moment = self.clock()
        return moment if moment.tzinfo else moment.replace(tzinfo=EASTERN)

    def clear_cache(self):
        with self._lock:
            self._cache.clear()
            self._down_since.clear()

    def _headers(self):
        return {"User-Agent": user_agent(self.contact),
                "Accept": "application/geo+json, application/json"}

    def _get(self, key, url, ttl):
        """``(payload, fetched_at)``, from cache or the wire.

        Raises FeedError with ``down_since`` attached.  An expired
        entry is dropped before the fetch, so a failure can never
        resurrect yesterday's data.  A shorter ``Cache-Control:
        max-age`` from the feed wins over our TTL; a longer one does
        not, because the report promises a 5-10 minute refresh.
        """
        now = self.now()
        with self._lock:
            entry = self._cache.get(key)
            if entry and entry[0] > now:
                return entry[2], entry[1]
            self._cache.pop(key, None)
        try:
            result = self.fetcher(url, self._headers(), self.timeout)
            payload, headers = result if isinstance(result, tuple) \
                else (result, {})
            if not isinstance(payload, dict):
                raise FeedError("feed did not return a JSON object")
        except Exception as exc:  # any fetcher failure is feed-down
            with self._lock:
                since = self._down_since.setdefault(key, now)
            error = FeedError(str(exc) or exc.__class__.__name__)
            error.down_since = since
            raise error
        fetched_at = self.now()
        max_age = re.search(r"max-age=(\d+)",
                            str((headers or {}).get("cache-control", "")))
        if max_age:
            ttl = min(ttl, int(max_age.group(1)))
        with self._lock:
            self._down_since.pop(key, None)
            if ttl > 0:
                self._cache[key] = (
                    fetched_at + datetime.timedelta(seconds=ttl),
                    fetched_at, payload)
        return payload, fetched_at

    def _unavailable(self, source, official_url, error, empty):
        since = getattr(error, "down_since", None) or self.now()
        result = {
            "status": "unavailable",
            "source": source,
            "official_url": official_url,
            "fetched_at": None,
            "unavailable_since": _iso(since),
            "message": ("%s feed unavailable since %s. The data has "
                        "been removed rather than shown stale; use "
                        "the official link." % (source, _label_time(since))),
            "disclaimer": DISCLAIMER,
        }
        result.update(empty)
        return result

    # -- 1. NWS alerts ---------------------------------------------------
    def nws_alerts(self, area):
        """Active NWS alerts for NC or VA, exactly as sent.

        Issued / expires / headline / areas / severity are copied,
        never rewritten or summarized.  Test, draft, exercise and
        system messages are dropped, and so is anything whose stated
        expiry has already passed.  An unknown area is a ValueError,
        not a quiet national fetch.
        """
        area = str(area or "").strip().upper()
        if area not in STATES:
            raise ValueError("area must be NC or VA, not %r" % (area,))
        url = NWS_ALERTS_URL.format(area=area)
        try:
            payload, fetched_at = self._get(
                ("alerts", area), url, ALERTS_TTL_SECONDS)
            alerts = parse_nws_alerts(payload, now=self.now())
        except FeedError as error:
            return self._unavailable("National Weather Service", url,
                                     error, {"area": area, "alerts": []})
        return {
            "status": "ok",
            "area": area,
            "source": "National Weather Service",
            "official_url": url,
            "fetched_at": _iso(fetched_at),
            "updated_label": "National Weather Service, updated %s"
                             % _label_time(fetched_at),
            "refresh_seconds": ALERTS_TTL_SECONDS,
            "alerts": alerts,
            "message": ("" if alerts else
                        "No active National Weather Service alerts "
                        "were in the %s feed at %s. Conditions change; "
                        "check the official link." % (area, _label_time(fetched_at))),
            "disclaimer": DISCLAIMER,
        }

    # -- 2. NWS tonight's low -------------------------------------------
    def nws_tonight_low(self, latitude, longitude):
        """Tonight's forecast low for a point, following NWS links.

        ``points/{lat},{lon}`` first, then the ``forecast`` URL that
        response returns -- accepted only if it stays on
        api.weather.gov over https, so a compromised or malformed
        feed cannot point this server somewhere else.  Coordinates
        are the caller's (for example a Census ZIP or county point
        from geo.py); none are guessed here.
        """
        try:
            lat, lon = float(latitude), float(longitude)
        except (TypeError, ValueError):
            raise ValueError("latitude and longitude must be numbers")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("point out of range: %r, %r" % (lat, lon))
        lat, lon = round(lat, 4), round(lon, 4)
        points_url = NWS_POINTS_URL.format(lat=lat, lon=lon)
        empty = {"latitude": lat, "longitude": lon, "tonight": None}
        try:
            points, _ = self._get(("points", lat, lon), points_url,
                                  FORECAST_TTL_SECONDS)
            properties = points.get("properties") or {}
            forecast_url = str(properties.get("forecast") or "")
            split = urllib.parse.urlsplit(forecast_url)
            if split.scheme != "https" or split.netloc != "api.weather.gov":
                raise FeedError("points response carried no usable "
                                "api.weather.gov forecast link")
            payload, fetched_at = self._get(
                ("forecast", forecast_url), forecast_url,
                FORECAST_TTL_SECONDS)
            tonight = parse_tonight_low(payload, now=self.now())
            if tonight is None:
                raise FeedError("forecast carried no usable night period")
        except FeedError as error:
            return self._unavailable("National Weather Service",
                                     points_url, error, empty)
        place = ((properties.get("relativeLocation") or {})
                 .get("properties") or {})
        return {
            "status": "ok",
            "latitude": lat, "longitude": lon,
            "place": ", ".join(p for p in (place.get("city"),
                                           place.get("state")) if p),
            "source": "National Weather Service",
            "official_url": forecast_url,
            "fetched_at": _iso(fetched_at),
            "updated_label": "National Weather Service, updated %s"
                             % _label_time(fetched_at),
            "refresh_seconds": FORECAST_TTL_SECONDS,
            "tonight": tonight,
            "message": ("A forecast low is not an activation. Never "
                        "tell anyone a shelter is open because it is "
                        "cold; call to confirm."),
            "disclaimer": DISCLAIMER,
        }

    # -- 3. FEMA disaster shelters, disaster mode only -------------------
    def fema_disaster_shelters(self, state=None, disaster_mode=False):
        """FEMA open disaster shelters in NC and/or VA.

        Refuses to fetch at all unless the caller has turned disaster
        mode on: these are disaster shelters only, not homeless or
        warming beds, and showing them on an ordinary night would
        send people to locked school gyms.  Empty does not mean no
        local shelter.  No capacity or population is requested.
        """
        state = str(state or "").strip().upper() or None
        if state is not None and state not in STATES:
            raise ValueError("state must be NC, VA or None")
        states = (state,) if state else STATES
        base = {"states": list(states), "shelters": [],
                "source": "FEMA ESF6-SS open disaster shelters",
                "official_url": FEMA_OPEN_SHELTERS_URL,
                "disclaimer": DISCLAIMER}
        if not disaster_mode:
            return dict(base, status="disabled", fetched_at=None,
                        message=("Disaster mode is off, so FEMA disaster "
                                 "shelters are not shown. They are not "
                                 "homeless or warming beds."))
        where = "state IN (%s)" % ",".join("'%s'" % s for s in states)
        url = FEMA_QUERY_URL + "?" + urllib.parse.urlencode({
            "where": where, "outFields": ",".join(FEMA_FIELDS),
            "returnGeometry": "false", "f": "json"})
        try:
            payload, fetched_at = self._get(
                ("fema", states), url, FEMA_TTL_SECONDS)
            shelters = parse_fema_shelters(payload, states)
        except FeedError as error:
            result = self._unavailable(base["source"],
                                       FEMA_OPEN_SHELTERS_URL, error,
                                       {"states": list(states),
                                        "shelters": []})
            result["message"] += (" Call local emergency management "
                                  "or 211.")
            return result
        return dict(
            base, status="ok", shelters=shelters,
            fetched_at=_iso(fetched_at),
            updated_label="FEMA, fetched %s" % _label_time(fetched_at),
            refresh_seconds=FEMA_TTL_SECONDS,
            message=(
                "Disaster shelters only, not homeless or warming beds, "
                "and not a bed guarantee. FEMA says this database is "
                "synchronized every morning and checked for updates "
                "through the day, and the rows carry no timestamp of "
                "their own, so a row can be stale. Call local "
                "emergency management or 211 before sending anyone."
                + ("" if shelters else
                   " No %s rows were in the feed at %s; empty does not "
                   "mean no local shelter is open."
                   % ("/".join(states), _label_time(fetched_at)))))


def parse_nws_alerts(payload, now=None):
    """GeoJSON alert features -> plain dicts, fields exactly as sent."""
    if not isinstance(payload, dict) \
            or not isinstance(payload.get("features"), list):
        raise FeedError("alerts feed was not a GeoJSON feature collection")
    now = now or datetime.datetime.now(EASTERN)
    alerts = []
    for feature in payload["features"]:
        if not isinstance(feature, dict):
            continue
        p = feature.get("properties") or {}
        if str(p.get("status") or "Actual").lower() in (
                "test", "draft", "exercise", "system"):
            continue
        expires = _parse_time(p.get("expires") or p.get("ends"))
        if expires and expires <= now:
            continue  # never show yesterday as today
        alerts.append({
            "id": p.get("id") or feature.get("id") or "",
            "event": p.get("event") or "",
            "headline": p.get("headline") or "",
            "areas": p.get("areaDesc") or "",
            "severity": p.get("severity") or "",
            "urgency": p.get("urgency") or "",
            "certainty": p.get("certainty") or "",
            "status": p.get("status") or "",
            "message_type": p.get("messageType") or "",
            "issued": p.get("sent") or "",
            "effective": p.get("effective") or "",
            "onset": p.get("onset") or "",
            "expires": p.get("expires") or "",
            "ends": p.get("ends") or "",
            "sender": p.get("senderName") or "",
            "description": p.get("description") or "",
            "instruction": p.get("instruction") or "",
        })
    order = {"extreme": 0, "severe": 1, "moderate": 2, "minor": 3}
    return sorted(alerts, key=lambda a: (
        order.get(a["severity"].lower(), 4), a["expires"], a["event"]))


def parse_tonight_low(payload, now=None):
    """The first night period that has not ended, or None.

    Only a period the feed itself marks ``isDaytime: false`` counts,
    and only within the next 36 hours -- a low three nights out is
    not "tonight".
    """
    now = now or datetime.datetime.now(EASTERN)
    properties = (payload or {}).get("properties") or {}
    for period in properties.get("periods") or []:
        if not isinstance(period, dict) or period.get("isDaytime") is not False:
            continue
        start = _parse_time(period.get("startTime"))
        end = _parse_time(period.get("endTime"))
        if not start or not end or end <= now \
                or start > now + datetime.timedelta(hours=36):
            continue
        try:
            temperature = float(period["temperature"])
        except (KeyError, TypeError, ValueError):
            return None
        unit = str(period.get("temperatureUnit") or "F").upper()
        low_f = temperature if unit == "F" else \
            temperature * 9 / 5 + 32 if unit == "C" else None
        if low_f is None:
            return None
        return {
            "name": period.get("name") or "",
            "start": period.get("startTime") or "",
            "end": period.get("endTime") or "",
            "low_f": int(round(low_f)),
            "temperature": period.get("temperature"),
            "temperature_unit": unit,
            "short_forecast": period.get("shortForecast") or "",
            "detailed_forecast": period.get("detailedForecast") or "",
            "generated_at": properties.get("generatedAt") or "",
            "update_time": properties.get("updateTime") or "",
        }
    return None


def parse_fema_shelters(payload, states=STATES):
    """ArcGIS features -> plain dicts, NC/VA re-checked, no counts."""
    if not isinstance(payload, dict) or payload.get("error") \
            or not isinstance(payload.get("features"), list):
        raise FeedError("FEMA feed did not return a feature list")
    shelters = []
    for feature in payload["features"]:
        a = (feature or {}).get("attributes") or {}
        # ArcGIS has returned both cases over the years; read either,
        # but only the allow-listed fields.
        lower = {str(k).lower(): v for k, v in a.items()}
        if str(lower.get("state") or "").upper() not in states:
            continue
        row = {field: lower.get(field) for field in FEMA_FIELDS}
        row["name"] = row.pop("shelter_name") or ""
        row["status_as_sent"] = row.pop("shelter_status") or ""
        row["organization"] = row.pop("org_name") or ""
        shelters.append(row)
    return sorted(shelters, key=lambda r: (r["state"] or "",
                                            r["city"] or "", r["name"]))


_default = None


def default_client():
    global _default
    if _default is None:
        _default = OnSceneClient()
    return _default


def nws_alerts(area, client=None):
    return (client or default_client()).nws_alerts(area)


def nws_tonight_low(latitude, longitude, client=None):
    return (client or default_client()).nws_tonight_low(latitude, longitude)


def fema_disaster_shelters(state=None, disaster_mode=False, client=None):
    return (client or default_client()).fema_disaster_shelters(
        state=state, disaster_mode=disaster_mode)


# ---------------------------------------------------------------------------
# Winter temperature rules: explicit parsing, never an "open" claim
# ---------------------------------------------------------------------------

_COMPLEX_RULE = re.compile(
    r"feels[ -]?like|wind ?chill|rain|snow|precipitation|severe|"
    r"extended|for\s+\d|hours|county wording|confirm activation|"
    r"actual/|discretion|as needed|when needed|unconfirmed|"
    r"not (?:verified|confirmed|published)|consecutive", re.I)
_FIGURE = r"(-?\d{1,3})\s*(?:°\s*)?(?:f\b|degrees?(?:\s+fahrenheit)?\b)"
_RULE_PATTERNS = (
    ("<=", re.compile(_FIGURE + r"\s*(?:or\s+(?:below|colder|less|lower)|"
                      r"and\s+(?:below|colder))", re.I)),
    ("<=", re.compile(r"(?:at\s+or\s+below|no\s+(?:more|higher)\s+than|"
                      r"<=)\s*" + _FIGURE, re.I)),
    ("<", re.compile(r"(?:below|under|less\s+than|colder\s+than|<)\s*"
                     + _FIGURE, re.I)),
)


def _field(row, name):
    if row is None:
        return None
    try:
        return row[name]
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def _text(row, name):
    value = _field(row, name)
    return "" if value is None else str(value).strip()


def parse_temp_rule(row_or_text):
    """One explicit cold rule, or an honest refusal to read one.

    ``"below 32F"`` is strict, ``"32F or below"`` is not, and the
    difference is a person turned away at exactly 32.  Several
    figures, feels-like, rain/snow conditions, durations and
    "severe weather" wording are ``complex``; "below freezing" with
    no number and "exact threshold not published" are ``unknown``.
    Text after "supersedes / older / previously" is a research note
    about an old figure, matching upgrades.temp_thresholds_f.
    """
    text = row_or_text if isinstance(row_or_text, str) \
        else _text(row_or_text, "temp_threshold")
    published = str(text or "").strip()
    if re.search(r"\b(?:last|previous|prior) season\b|\bformerly\b",
                 published, re.I):
        return {"status": "stale", "comparator": None,
                "threshold_f": None, "published": published}
    current = re.split(r"\b(?:supersedes|older|previously|"
                       r"last season's|old figure)", published,
                       flags=re.I)[0]
    found = []
    for comparator, pattern in _RULE_PATTERNS:
        for match in pattern.finditer(current):
            rule = (comparator, int(match.group(1)))
            if rule not in found:
                found.append(rule)
    # "at or below 35" also contains "below 35"; the fuller,
    # non-strict reading is the published one.
    found = [r for r in found
             if not (r[0] == "<" and ("<=", r[1]) in found)]
    figures = {int(m.group(1)) for m in re.finditer(_FIGURE, current, re.I)}
    if len(found) == 1 and len(figures) == 1 \
            and not _COMPLEX_RULE.search(current):
        return {"status": "explicit", "comparator": found[0][0],
                "threshold_f": found[0][1], "published": published}
    status = "complex" if (found or figures) else "unknown"
    return {"status": status, "comparator": None, "threshold_f": None,
            "published": published}


def threshold_comparison(low_f, row_or_text):
    """Forecast low against a published rule -- a hint, never "open".

    The only positive wording is "threshold may be met — call to
    confirm".  Activation is the operator's call, the forecast moves,
    and the listing's own season status still governs.
    """
    rule = parse_temp_rule(row_or_text)
    result = dict(rule, low_f=low_f, may_be_met=None)
    if low_f is None:
        result["label"] = "No forecast low — call to confirm"
    elif rule["status"] == "unknown":
        result["label"] = ("No published temperature rule in the "
                           "listing — call to confirm")
    elif rule["status"] == "stale":
        result["label"] = ("Published temperature rule is from an "
                           "earlier season (%s) — call to confirm"
                           % rule["published"])
    elif rule["status"] == "complex":
        result["label"] = ("Published temperature rule is complex "
                           "(%s) — call to confirm" % rule["published"])
    else:
        met = low_f < rule["threshold_f"] if rule["comparator"] == "<" \
            else low_f <= rule["threshold_f"]
        result["may_be_met"] = bool(met)
        result["label"] = (
            "Forecast low %s°F; published rule %s — threshold may be "
            "met — call to confirm" % (low_f, rule["published"]) if met else
            "Forecast low %s°F; published rule %s — threshold may not "
            "be met — call to confirm" % (low_f, rule["published"]))
    return result


# ---------------------------------------------------------------------------
# 4. Official link-outs, verified 2026-12-10
# ---------------------------------------------------------------------------
# Every URL below was returned by a web search or opened on
# 2026-12-10; none was constructed from a domain.  Link-out means
# link-out: no copying, scraping, caching of contents, or hidden
# map layers.  The two bed-registry entries are information pages
# for eligible users only -- NC BH SCAN is a secure provider portal
# (NCDHHS page), and Virginia's acute psychiatric bed registry is
# restricted by Va. Code § 37.2-308.1 to CSB, facility and emergency
# department staff; no public Virginia portal URL was verified, so
# none is offered.

def _link(slug, label, url, state=None, note="", phone="",
          eligible_only=False):
    return {"slug": slug, "label": label, "url": url, "state": state,
            "note": note, "phone": phone, "eligible_only": eligible_only,
            "verified_on": VERIFIED_ON}


OFFICIAL_LINK_OUTS = (
    _link("readync-open-shelters", "ReadyNC — open shelters",
          "https://www.readync.gov/stay-informed/open-shelters", "NC",
          "North Carolina Emergency Management's own list of open "
          "emergency shelters. Link out only."),
    _link("nc-know-your-zone", "NC Know Your Zone",
          "https://www.ncdps.gov/our-organization/emergency-management/"
          "emergency-preparedness/know-your-zone", "NC",
          "Predetermined coastal evacuation zones; look an address "
          "up there, not here."),
    _link("va-know-your-zone", "Virginia Know Your Zone",
          "https://www.vaemergency.gov/know-your-zone", "VA",
          "VDEM tiered coastal evacuation zones A-D for 23 "
          "localities; look an address up there, not here."),
    _link("red-cross-shelters", "American Red Cross — find an open shelter",
          "https://www.redcross.org/get-help/disaster-relief-and-"
          "recovery-services/find-an-open-shelter.html", None,
          "Their public map only; hidden map layers are never used.",
          phone="1-800-733-2767"),
    _link("drivenc", "DriveNC road conditions",
          "https://www.drivenc.gov/roadconditions", "NC",
          "NCDOT incidents and closures. No DriveNC data is embedded "
          "until NCDOT confirms endpoint, key and paid-app terms in "
          "writing.", phone="511"),
    _link("va-511", "511 Virginia", "https://511.vdot.virginia.gov", "VA",
          "VDOT traffic, incidents and closures. No VDOT data is "
          "embedded until SmarterRoads access and paid-app "
          "redistribution are confirmed in writing.", phone="511"),
    _link("988", "988 Suicide & Crisis Lifeline",
          "https://988lifeline.org/about/", None,
          "Call or text 988, or chat, 24/7. 911 for immediate danger.",
          phone="988"),
    _link("nc-bh-scan", "NC BH SCAN (eligible providers only)",
          "https://www.ncdhhs.gov/divisions/mental-health-"
          "developmental-disabilities-and-substance-abuse/crisis-"
          "services/behavioral-health-statewide-central-availability-"
          "navigator", "NC",
          "Secure NCDHHS bed registry for emergency departments, "
          "psychiatric inpatient hospitals, mobile crisis and 24/7 "
          "behavioral health urgent care. Verified Aid holds no bed "
          "count and never mirrors it.", eligible_only=True),
    _link("va-bed-registry-law",
          "Virginia acute psychiatric bed registry (eligible staff only)",
          "https://law.lis.virginia.gov/vacode/37.2-308.1/", "VA",
          "Va. Code § 37.2-308.1 restricts searches to community "
          "services board, inpatient / crisis stabilization and "
          "emergency department staff. No public portal was verified "
          "on 2026-12-10, so eligible users go through their CSB or "
          "employer. Verified Aid holds no bed count.",
          eligible_only=True),
)


def link_outs(state=None, include_eligible_only=True):
    """Link-outs for a state (statewide ones included), as copies."""
    state = str(state or "").strip().upper() or None
    if state is not None and state not in STATES:
        raise ValueError("state must be NC, VA or None")
    return [dict(link) for link in OFFICIAL_LINK_OUTS
            if (state is None or link["state"] in (None, state))
            and (include_eligible_only or not link["eligible_only"])]


# ---------------------------------------------------------------------------
# 5a. Crisis receiving / co-response structures from existing listings
# ---------------------------------------------------------------------------

ONSCENE_MODELS = {
    "bhuc": "Behavioral health urgent care (BHUC)",
    "facility_based_crisis": "Facility-based crisis",
    "crisis_receiving": "Crisis receiving center",
    "crisis_stabilization": "Crisis stabilization",
    "cit_assessment": "CIT assessment center",
    "mobile_crisis": "Mobile crisis",
    "co_response": "Co-response team",
    "detox_diversion": "Sobering / detox diversion",
    "sane": "SANE forensic exam",
}

_MODEL_PATTERNS = {
    "bhuc": r"\bBHUC\b|\bbehavioral health urgent care\b",
    "facility_based_crisis": r"\bfacility[ -]based crisis\b",
    "crisis_receiving": r"\bcrisis receiving(?:\s+(?:center|centre|"
                        r"and stabilization))?\b",
    "crisis_stabilization": r"\bcrisis stabilization\b",
    # An assessment center, never "CIT-trained officers" or training.
    "cit_assessment": r"\bCIT assessment\b|\bcrisis intervention team "
                      r"assessment\b",
    "mobile_crisis": r"\bmobile crisis\b",
    "co_response": r"\bco[ -]?response\b|\bco[ -]?responders?\b",
    # Diversion only: scheduled detox is not a police drop-off.
    "detox_diversion": r"\bsobering (?:center|centre|station|unit)\b|"
                       r"\b(?:detox|sobering)\b[^.;]{0,80}\b(?:drop[ -]?off|"
                       r"diversion)\b|\b(?:police|law enforcement|ems|"
                       r"sheriff)\b[^.;]{0,80}\b(?:detox|sobering)\b",
    # Only when the listing itself says so.
    "sane": r"\bSANE\b|\bsexual assault nurse examin\w*\b|"
            r"\bsexual assault forensic exam\w*\b|"
            r"\bforensic nurse examin\w*\b[^.;]{0,60}\bsexual assault\b",
}
_MODEL_RE = {k: re.compile(v, re.I) for k, v in _MODEL_PATTERNS.items()}
_NEGATED = re.compile(
    r"\b(?:no|not|never|without|does not|do not|isn't|is not|aren't|"
    r"cannot|can't|closed|discontinued|former(?:ly)?|refer\w*\s+"
    r"(?:to|only))\b[^.;]*$", re.I)


def _listing_text(row):
    types = _field(row, "help_types")
    if isinstance(types, (list, tuple, set)):
        types = " ".join(str(t) for t in types)
    return " ".join(p for p in (
        _text(row, "name"), _text(row, "description"),
        _text(row, "eligibility"), _text(row, "intake_how"),
        str(types or "")) if p)


def _explicit(pattern, text):
    """A non-negated match, or None.  Negation is read per clause."""
    for match in pattern.finditer(text):
        clause = re.split(r"[.;]", text[:match.start()])[-1]
        # Research notes say it after the phrase: "detox, bed and
        # drop-off rules not verified on official page checked".
        after = re.split(r"[.;]", text[match.end():])[0]
        if not _NEGATED.search(clause) and not re.search(
                r"\b(?:not|never) (?:verified|confirmed|published|"
                r"stated|listed)\b|\bunverified\b|\bunconfirmed\b|"
                r"\bunknown\b|\bpermission published\b|"
                r"\bpublished here\b", after, re.I):
            return match
    return None


def classify_onscene(row):
    """Model codes the listing's own text explicitly supports.

    No model is inferred from category, from a similar organization
    elsewhere, or from a help type alone: a mental-health listing is
    not a BHUC, scheduled detox is not detox diversion, and SANE
    appears only when the text says SANE / sexual assault nurse
    examiner / sexual assault forensic exam.
    """
    text = _listing_text(row)
    return [code for code in ONSCENE_MODELS
            if _explicit(_MODEL_RE[code], text)]


_CHECKLIST = (
    ("drop_off", "Police / EMS drop-off"),
    ("custody_transfer", "Custody transfer"),
    ("voluntary", "Voluntary accepted"),
    ("involuntary", "Involuntary accepted"),
    ("medical_clearance", "Medical clearance"),
    ("call_first", "Call first"),
)
_YES = {
    "drop_off": r"\b(?:police|law enforcement|ems|sheriff|officer)\b"
                r"[^.;]{0,60}\bdrop[ -]?off\b|\bdrop[ -]?off\b[^.;]{0,60}"
                r"\b(?:police|law enforcement|ems|sheriff|officer)\b",
    "custody_transfer": r"\bcustody transfer\b|\btransfer of custody\b|"
                        r"\baccept\w* custody\b",
    "voluntary": r"\bvoluntary\b",
    "involuntary": r"\binvoluntary\b[^.;]{0,50}\b(?:accepted|accepts|"
                   r"admissions?|commitment|patients?|individuals?)\b|"
                   r"\baccept\w*\b[^.;]{0,50}\binvoluntary\b|"
                   r"\b(?:IVC|ECO|TDO)\b[^.;]{0,50}\b(?:accepted|accepts)\b",
    "medical_clearance": r"\bmedical clearance (?:is )?(?:required|needed)\b|"
                         r"\brequires? medical clearance\b|"
                         r"\bmedically cleared\b",
    "call_first": r"\bcall (?:first|before|ahead)\b|\bphone (?:screening|"
                  r"assessment) (?:is )?required\b|\bcall for (?:approval|"
                  r"acceptance|screening)\b",
}
_NO = {
    "drop_off": r"\bno (?:police |law enforcement |ems )?drop[ -]?off\b|"
                r"\bdoes not accept\b[^.;]{0,40}\bdrop[ -]?off\b",
    "custody_transfer": r"\bno custody transfer\b|\bdoes not accept custody\b",
    "voluntary": r"\binvoluntary only\b|\bno voluntary\b",
    "involuntary": r"\bvoluntary only\b|\bdoes not accept\b[^.;]{0,40}"
                   r"\binvoluntary\b|\bno involuntary\b",
    "medical_clearance": r"\bno medical clearance\b|\bmedical clearance "
                         r"(?:is )?not required\b|\bwithout medical "
                         r"clearance\b",
    "call_first": r"\bno need to call\b|\bwalk[ -]?ins? (?:are )?welcome\b"
                  r"[^.;]{0,30}\bwithout calling\b",
}
_YES_RE = {k: re.compile(v, re.I) for k, v in _YES.items()}
_NO_RE = {k: re.compile(v, re.I) for k, v in _NO.items()}


def _structured(row, key):
    """A recorded yes/no from indepth.py fields, or None."""
    if key == "drop_off":
        value = _text(row, "drop_off").lower()
        if value in ("yes", "no"):
            return value
        accepts = _field(row, "referral_accepts")
        if isinstance(accepts, str):
            try:
                accepts = json.loads(accepts)
            except ValueError:
                accepts = [a.strip() for a in accepts.split(",")]
        if isinstance(accepts, (list, tuple, set)) \
                and {"police", "ems"} & {str(a).lower() for a in accepts}:
            return "referral"  # accepts the referral; drop-off unproven
    return None


def dropoff_checklist(row):
    """Drop-off checklist: explicit only, everything else "call to ask".

    A recorded ``drop_off`` yes/no wins over text.  Police/EMS in
    ``referral_accepts`` proves a referral route, not a physical
    drop-off, so it stays unknown with that said out loud.  Conflicting
    yes and no text also stays unknown.  Evidence is the matched
    phrase from the listing itself, so a professional can see why.
    """
    text = _listing_text(row)
    checklist = []
    for key, label in _CHECKLIST:
        structured = _structured(row, key)
        yes = _explicit(_YES_RE[key], text)
        no = _explicit(_NO_RE[key], text)
        if structured in ("yes", "no"):
            value, evidence = structured, "recorded on the listing"
        elif yes and not no:
            value, evidence = "yes", yes.group(0)
        elif no and not yes:
            value, evidence = "no", no.group(0)
        elif yes and no:
            # "voluntary only" matches both sides of involuntary's
            # neighbours; the explicit refusal is the safer read
            # only when it is the refusal phrase itself.
            value, evidence = ("no", no.group(0)) \
                if key in ("involuntary", "medical_clearance") \
                else ("unknown", "listing text conflicts")
        elif structured == "referral":
            value, evidence = "unknown", ("police/EMS referral recorded; "
                                          "physical drop-off not published")
        else:
            value, evidence = "unknown", ""
        checklist.append({
            "key": key, "label": label, "value": value,
            "display": {"yes": "Yes — published", "no": "No — published",
                        "unknown": "Call to ask"}[value],
            "evidence": evidence,
        })
    return checklist


def _hidden(row):
    hide = _field(row, "hide_address")
    return (_text(row, "category") == "domestic_violence"
            or hide in (1, True, "1", "yes", "true")
            or _text(row, "status").lower() == "removed"
            or not _text(row, "category"))


def onscene_listing(row):
    """An on-scene card for one listing, or None.

    None for domestic-violence, hide-address, removed and
    category-less rows (fail closed, like geo.py), and for rows with
    no explicit on-scene model.  No street address is carried for
    anybody; the directory card remains the place for that, under
    the app's own address rule.  Hours are copied, never read as
    "open now" here -- indepth.py owns that judgment.
    """
    if _hidden(row):
        return None
    models = classify_onscene(row)
    if not models:
        return None
    return {
        "id": _field(row, "id"),
        "name": _text(row, "name"),
        "models": models,
        "model_labels": [ONSCENE_MODELS[m] for m in models],
        "phone": _text(row, "phone"),
        "after_hours_phone": _text(row, "after_hours_phone"),
        "referral_phone": _text(row, "referral_phone"),
        "website": _text(row, "website"),
        "city": _text(row, "city"), "county": _text(row, "county"),
        "state": _text(row, "state"), "zip": _text(row, "zip"),
        "hours": _text(row, "hours"),
        "answers_24_7": _text(row, "answers_24_7"),
        "eligibility": _text(row, "eligibility"),
        "checklist": dropoff_checklist(row),
        "last_checked": _text(row, "last_checked"),
        "source": _text(row, "source"),
        "note": ("Checked %s — call to confirm. Not a bed, slot or "
                 "acceptance guarantee."
                 % (_text(row, "last_checked") or "date not recorded")),
    }


def onscene_listings(rows, model=None, state=None):
    """On-scene cards from rows the caller already selected."""
    if model is not None and model not in ONSCENE_MODELS:
        raise ValueError("unknown on-scene model %r" % (model,))
    cards = []
    for row in rows or []:
        card = onscene_listing(row)
        if card and (model is None or model in card["models"]) \
                and (not state or card["state"].upper() == state.upper()):
            cards.append(card)
    return cards


# ---------------------------------------------------------------------------
# 5b. Guide cards: dated, official sources, no advice, no checker
# ---------------------------------------------------------------------------

def _card(slug, state, title, steps, sources, cautions=(), phones=()):
    return {"slug": slug, "state": state, "title": title,
            "steps": list(steps), "cautions": list(cautions),
            "phones": [{"label": a, "number": b} for a, b in phones],
            "sources": [{"label": a, "url": b} for a, b in sources],
            "checked_on": VERIFIED_ON, "disclaimer": DISCLAIMER}


_SSA = ("Social Security Administration — replace a card",
        "https://www.ssa.gov/number-card/replace-card")
_RED_CROSS = ("American Red Cross — find an open shelter",
              "https://www.redcross.org/get-help/disaster-relief-and-"
              "recovery-services/find-an-open-shelter.html")
_FIRE_STEPS = (
    "911 and the fire department first; nobody goes back inside "
    "until the fire department says so.",
    "Call the Red Cross at 1-800-733-2767, 24 hours a day, and ask "
    "the responding department or county emergency management who "
    "else is helping tonight.",
    "Then, in order: a safe place tonight, medicines and medical "
    "equipment, ID and documents, pets, utilities and the landlord "
    "or insurer, mail, and school or work.",
)
_FIRE_CAUTIONS = (
    "Never promise hotel nights, money or a placement; what is "
    "offered is decided by the responding organization.",
    "No commercial cleanup, tow or motel referrals here.",
)
_72_STEPS = (
    "Read the release papers first and report in exactly where and "
    "when they say; that deadline outranks everything else.",
    "Tonight: a place to sleep, food, medicines and treatment "
    "continuation, and a phone number where supervision can reach "
    "the person.",
    "Next: ID and documents, benefits and health coverage, then "
    "housing, work and any court or supervision appointments.",
)
_72_CAUTIONS = (
    "Do not promise an ID, benefits, housing or a job at release.",
    "Court dates are link-out only in Verified Aid; names are never "
    "searched, scraped or cached here.",
)
_MV_STEPS = (
    "Ask the school or district for its McKinney-Vento homeless "
    "liaison; every district must designate one.",
    "Rights to raise with the liaison: immediate enrollment even "
    "without records normally required, staying in the school of "
    "origin when it is in the student's best interest, "
    "transportation to that school, and free school meals.",
    "If the district disagrees, ask for its written dispute process.",
)
_MV_CAUTIONS = (
    "The liaison decides eligibility; this card is not an "
    "eligibility checker. Liaison turnover is high, so date-stamp "
    "any name you record.",
)

GUIDE_CARDS = (
    _card("nc-ivc", "NC", "North Carolina involuntary commitment (IVC)",
          ("Public information only. Under G.S. 122C-261, anyone with "
           "knowledge of the facts may appear before a clerk or "
           "assistant or deputy clerk of superior court, or a "
           "magistrate, in the county where the person resides or is "
           "found, sign an affidavit stating the facts, and petition "
           "for an order to take the person into custody for "
           "examination by a commitment examiner.",
           "The clerk or magistrate decides whether there are "
           "reasonable grounds and provides the next steps. Crisis "
           "routes first where they fit: 988, the local mobile crisis "
           "line in the directory, or 911 for immediate danger."),
          (("N.C. G.S. 122C-261",
            "https://www3.ncleg.gov/EnactedLegislation/Statutes/HTML/"
            "BySection/Chapter_122C/GS_122C-261.html"),),
          ("No eligibility checker, no legal advice, and no personal "
           "on-call numbers. Agency policy and the magistrate or "
           "clerk govern.",),
          (("988 Suicide & Crisis Lifeline", "988"),)),
    _card("va-eco-tdo", "VA", "Virginia ECO and TDO",
          ("Public information only. DBHDS: a person may be taken "
           "into emergency custody by law enforcement, or on a "
           "petition to a magistrate for a Temporary Detention Order "
           "evaluation; Emergency Custody Orders are valid for eight "
           "hours (Va. Code § 37.2-808).",
           "After an evaluation a magistrate may issue a Temporary "
           "Detention Order for up to 72 hours, extended to the next "
           "day court is open if it expires on a weekend, holiday or "
           "other closed day (§ 37.2-809). The local community "
           "services board is the emergency-services door."),
          (("Virginia DBHDS — emergency services for individuals in crisis",
            "https://dbhds.virginia.gov/emergency-services-for-"
            "individuals-in-crisis/"),),
          ("No eligibility checker, no legal advice, and no personal "
           "on-call numbers.",),
          (("988 Suicide & Crisis Lifeline", "988"),)),
    _card("nc-safe-surrender", "NC", "North Carolina safe surrender — 30 days",
          ("G.S. 7B-521: a parent may voluntarily deliver an infant "
           "reasonably believed to be not more than 30 days of age to "
           "an on-duty health care provider at a hospital, local or "
           "district health department or nonprofit community health "
           "center; an on-duty first responder (law enforcement, "
           "certified EMS, firefighter); or an on-duty social "
           "services worker or local department of social services.",
           "North Carolina designates people on duty, not places. "
           "Whoever receives the infant protects the infant and "
           "immediately notifies county DSS."),
          (("N.C. Chapter 7B, Article 5A — safe surrender of infants",
            "https://NCleg.gov/EnactedLegislation/Statutes/HTML/"
            "ByArticle/Chapter_7B/Article_5A.html"),
           ("NCDHHS — what NC law says about safe surrender",
            "https://www.ncdhhs.gov/what-nc-law-says-about-safe-"
            "surrender/open")),
          ("Do not list every fire station as attended, and do not "
           "use a stale age limit from a web list: it is 30 days.",)),
    _card("va-safe-haven", "VA", "Virginia safe haven — 30 days",
          ("Virginia DSS: a parent may safely surrender an unharmed "
           "infant 30 days old or younger to a staff member at a "
           "hospital that provides 24-hour emergency services, an "
           "attended EMS agency that employs emergency medical "
           "personnel such as some fire stations and rescue squads, "
           "or a newborn safety device at such a hospital or agency.",
           "Attended is the operative word; confirm the specific site "
           "rather than assuming a station is staffed."),
          (("Virginia DSS — Safe Haven for providers",
            "https://www.dss.virginia.gov/media/vdss/family-services/"
            "documents/Safe_Haven_for_Providers_VA_Flyer-final.pdf"),),
          ("Do not list every fire station as attended, and do not "
           "use a stale age limit from a web list: it is 30 days.",),
          (("Safe Haven hotline (on the VDSS flyer)", "1-888-510-2229"),)),
    _card("nc-house-fire", "NC", "House fire tonight — North Carolina",
          _FIRE_STEPS,
          (_RED_CROSS,
           ("ReadyNC — open shelters",
            "https://www.readync.gov/stay-informed/open-shelters")),
          _FIRE_CAUTIONS, (("American Red Cross", "1-800-733-2767"),)),
    _card("va-house-fire", "VA", "House fire tonight — Virginia",
          _FIRE_STEPS, (_RED_CROSS,), _FIRE_CAUTIONS,
          (("American Red Cross", "1-800-733-2767"), ("211 Virginia", "211"))),
    _card("nc-aps", "NC", "North Carolina adult protective services",
          ("County departments of social services receive and "
           "evaluate reports that a disabled adult is being abused, "
           "neglected or exploited, regardless of income.",
           "Report to the DSS in the county where the person lives; "
           "find that county office in the directory or through "
           "NCDHHS. 911 first for immediate danger."),
          (("NCDHHS — Adult Protective Services",
            "https://www.ncdhhs.gov/assistance/adult-services/"
            "adult-protective-services"),),
          ("Verified Aid never takes the report and holds no client "
           "records. Mandated-reporting duties are unchanged.",)),
    _card("va-aps", "VA", "Virginia adult protective services",
          ("Three ways, per DARS: an online report, the local "
           "department of social services directly, or the 24/7 "
           "toll-free hotline at (888) 832-3858.",
           "911 first for immediate danger."),
          (("Virginia DARS — file an APS report",
            "https://dars.virginia.gov/safety-security/file-a-report/"),),
          ("Verified Aid never takes the report and holds no client "
           "records. Mandated-reporting duties are unchanged.",),
          (("Virginia APS hotline, 24/7", "1-888-832-3858"),)),
    _card("nc-documents", "NC", "Replacing documents — North Carolina",
          ("Birth certificate first, from the state of birth. NC "
           "Vital Records lists a $24 search fee including one copy "
           "per three-year period, nonrefundable even if no record "
           "is found; the Register of Deeds in the county of birth "
           "is the other door. Check current fees and processing "
           "dates before sending money.",
           "Social Security card next: SSA replacement is free, may "
           "be started online, and a local office cannot print one.",
           "Then NCDMV state ID: one document verifying age and "
           "identity, proof of a Social Security number, and proof "
           "of residency (two for REAL ID). NCDMV listed $0 at age "
           "17 and up and $16.75 at 16 and under when checked; the "
           "card arrives by mail, so solve the mailing address "
           "before the visit."),
          (("NC Vital Records — order a certificate",
            "https://vitalrecords.nc.gov/order.htm"), _SSA,
           ("NCDMV — state IDs",
            "https://www.ncdot.gov/dmv/license-id/identification/"
            "Pages/default.aspx")),
          ("Fees and document lists change; the official page on the "
           "day governs. If the person has nothing, ask the issuing "
           "office what it accepts rather than guessing a waiver.",)),
    _card("va-documents", "VA", "Replacing documents — Virginia",
          ("Birth certificate first, from the state of birth. The "
           "Virginia Office of Vital Records listed $15 for each "
           "requested copy when checked, with an online system, "
           "walk-in lobby and drop-off; a legible copy of the "
           "requester's ID is required.",
           "Social Security card next: SSA replacement is free, may "
           "be started online, and a local office cannot print one.",
           "Then a Virginia DMV ID card: one proof of identity, one "
           "of legal presence, two of Virginia residency, and proof "
           "of a Social Security number if issued. DMV listed $2 "
           "per year, minimum $10 and maximum $16, when checked; "
           "the card is mailed, so solve the mailing address first."),
          (("Virginia Office of Vital Records",
            "https://www.vdh.virginia.gov/vital-records/"), _SSA,
           ("Virginia DMV — get an identification card",
            "https://www.dmv.virginia.gov/licenses-ids/id-cards/get-id")),
          ("Fees and document lists change; the official page on the "
           "day governs. If the person has nothing, ask the issuing "
           "office what it accepts rather than guessing a waiver.",)),
    _card("nc-first-72-hours", "NC", "First 72 hours after release — North Carolina",
          _72_STEPS + ("Check the current NC DAC local reentry "
                       "council list before naming one: councils have "
                       "closed and reduced services for lack of "
                       "funding, and coverage is not statewide.",),
          (("NC Department of Adult Correction — local reentry councils",
            "https://www.dac.nc.gov/local-reentry-councils"),),
          _72_CAUTIONS),
    _card("va-first-72-hours", "VA", "First 72 hours after release — Virginia",
          _72_STEPS + ("Virginia DOC reentry resources cover "
                       "identification documents, housing, employment "
                       "and benefits; the probation officer or "
                       "counselor is the door for community "
                       "residential programs.",),
          (("Virginia DOC — reentry resources",
            "https://vadoc.virginia.gov/inmates-and-supervisees/"
            "reentry-resources/"),
           ("Virginia DOC — facility release",
            "https://vadoc.virginia.gov/inmates-and-supervisees/"
            "incoming-inmates/facility-release/")),
          _72_CAUTIONS),
    _card("nc-mckinney-vento", "NC", "McKinney-Vento school rights — North Carolina",
          _MV_STEPS,
          (("NC DPI — homeless education and McKinney-Vento programs",
            "https://www.dpi.nc.gov/districts-schools/federal-program-"
            "monitoring/consolidated/title-i-part-improving-academic-"
            "achievement-disadvantaged/homeless-education-and-"
            "mckinney-vento-programs"),),
          _MV_CAUTIONS),
    _card("va-mckinney-vento", "VA", "McKinney-Vento school rights — Virginia",
          _MV_STEPS + ("Project HOPE-Virginia, administered by "
                       "William & Mary for the Virginia Department of "
                       "Education, carries a liaison finder.",),
          (("Project HOPE-Virginia", "https://projecthopevirginia.org/"),),
          _MV_CAUTIONS),
    _card("nc-responder-wellness", "NC", "For you — North Carolina responder wellness",
          ("In crisis now: 988, or 911 for immediate danger.",
           "NC Responder Assistance Initiative information and "
           "resource line, (866) 731-6901. RAI says plainly that it "
           "is not a crisis line, so it is never labeled 24/7 here. "
           "The RAI page also carries peer support and consultation, "
           "including NCLEAP.",
           "Ask any program what must be reported before talking; "
           "Verified Aid cannot grant confidentiality."),
          (("NC DPS — Responder Assistance Initiative",
            "https://www.ncdps.gov/dps-services/responder-assistance-"
            "initiative"),),
          ("A quiet separate section, never mixed into client "
           "results. No usage tracking tied to a person or agency, "
           "and no internal EAP or peer-team rosters.",),
          (("988 Suicide & Crisis Lifeline", "988"),
           ("RAI information line — not a crisis line", "(866) 731-6901"))),
    _card("va-responder-wellness", "VA", "For you — Virginia responder wellness",
          ("In crisis now: 988, or 911 for immediate danger.",
           "VALEAP, the Virginia Law Enforcement Assistance Program, "
           "offers critical incident stress management peer support "
           "and post critical incident seminars for law enforcement, "
           "fire/EMS, emergency communications, corrections and "
           "public safety personnel; contact it through its own site.",
           "Ask any program what must be reported before talking; "
           "Verified Aid cannot grant confidentiality."),
          (("VALEAP", "https://valeap.org/"),
           ("VALEAP — what we do", "https://valeap.org/what-we-do/")),
          ("A quiet separate section, never mixed into client "
           "results. No usage tracking tied to a person or agency, "
           "and no internal EAP or peer-team rosters. No VALEAP phone "
           "number was verified on 2026-12-10, so none is printed.",),
          (("988 Suicide & Crisis Lifeline", "988"),)),
)


def guide_cards(state=None, slug=None):
    """Dated guide cards, optionally one state's or one card's."""
    state = str(state or "").strip().upper() or None
    if state is not None and state not in STATES:
        raise ValueError("state must be NC, VA or None")
    cards = []
    for card in GUIDE_CARDS:
        if (state is None or card["state"] == state) \
                and (slug is None or card["slug"] == slug):
            copy = dict(card)
            copy["steps"] = list(card["steps"])
            copy["cautions"] = list(card["cautions"])
            copy["phones"] = [dict(p) for p in card["phones"]]
            copy["sources"] = [dict(s) for s in card["sources"]]
            cards.append(copy)
    return cards


def guide_card(slug):
    cards = guide_cards(slug=slug)
    return cards[0] if cards else None
