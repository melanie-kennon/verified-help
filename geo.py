"""Real, approximate distances for Verified Aid.

Dec 10, 2026: the directory held no coordinates, so it made no
distance claim at all (see INDEPTH.md, "Deferred"). This module is
the clean next step that note asked for: a real Census import, so a
professional in Eden can see that Danville, across the state line,
is closer than most of North Carolina.

Data — U.S. Census Bureau Gazetteer Files, retrieved 2026-12-10
(page: https://www.census.gov/geographies/reference-files/
time-series/geo/gazetteer-files.2024.html):

- ``data/zip_centroids.json`` — 2024 Gazetteer ZIP Code Tabulation
  Areas (ZCTAs are based on 2020 Census tabulation blocks),
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip
  cut to the ZCTAs that touch DC, GA, NC, SC, TN, VA, or WV in the
  Census Bureau's own 2020 ZCTA-to-county relationship file
  (https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt),
  plus any ZIP in the seed that has a ZCTA. No ZIP range is guessed.
- ``data/county_centroids.json`` — 2024 Gazetteer counties (2024
  geography, including Virginia's independent cities and DC),
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip

``data/build_geo_data.py`` rebuilds both and records the source
checksums in each file's ``_meta``. The coordinates are INTPTLAT /
INTPTLONG, the Bureau's representative internal point for an area —
"centroid" in the file names is the usual shorthand for that point,
not a centroid we computed and never a street address.

What a distance here means, and what it does not:

- Straight line (haversine) from one ZIP area's Census point to
  another's. Not driving miles, not minutes, not a route. A river,
  a mountain, or a missing bridge can make the drive far longer, so
  every label says "approximate" out loud.
- A ZCTA is the Census Bureau's area version of a USPS ZIP. PO-box
  and unique ZIPs often have no ZCTA, and a listing's ZIP may be a
  mailing ZIP. Missing, malformed, or unknown reads as None —
  unknown is shown as unknown, never filled in from a nearby ZIP,
  a city name, or a guess.
- Domestic violence never gets a distance. ``distance_miles``
  returns None for category ``domestic_violence`` and for any
  ``hide_address`` listing, exactly the rule ``app.can_show_address``
  applies to street addresses, and it fails closed when a row does
  not carry its category at all. A miles figure is a location claim;
  a shelter's location is not ours to narrow down. Callers must pass
  the whole row (at least ``zip``, ``category``, ``hide_address``),
  never a bare ZIP pulled off a listing.

Pure standard library, no network, data loaded lazily and cached on
first use, so importing this module costs nothing.
"""

import functools
import json
import math
import os
import re

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Mean Earth radius in miles (6371.0088 km), for haversine only.
EARTH_RADIUS_MILES = 3958.7613

DISTANCE_NOTE = ("Distances are approximate straight lines from ZIP "
                 "center to ZIP center (U.S. Census Bureau), not "
                 "driving distance.")

_ZIP_RE = re.compile(r"^(\d{5})(?:-?\d{4})?$")

# The seed's own spelling where a bare Virginia name is ambiguous
# between a county and an independent city, read off the listings
# themselves (Dec 10, 2026): bare Franklin / Richmond / Roanoke are
# the cities (the counties are spelled "Franklin County" etc.), and
# bare Fairfax is the county (the city is spelled "Fairfax City").
_COUNTY_ALIASES = {
    ("VA", "fairfax"): "Fairfax County",
    ("VA", "franklin"): "Franklin city",
    ("VA", "richmond"): "Richmond city",
    ("VA", "roanoke"): "Roanoke city",
    ("DC", "washington"): "District of Columbia",
    ("DC", "dc"): "District of Columbia",
}


def _field(resource, name):
    """resource[name] for a dict or a database row, else None.

    Same contract as indepth.field; repeated here so this module
    stays importable on its own.
    """
    if resource is None:
        return None
    try:
        return resource[name]
    except (KeyError, IndexError, TypeError, ValueError):
        return None


@functools.lru_cache(maxsize=1)
def _zips():
    with open(os.path.join(DATA_DIR, "zip_centroids.json"),
              encoding="utf-8") as handle:
        return {code: (float(point[0]), float(point[1]))
                for code, point in json.load(handle)["zips"].items()}


@functools.lru_cache(maxsize=1)
def _counties():
    with open(os.path.join(DATA_DIR, "county_centroids.json"),
              encoding="utf-8") as handle:
        return json.load(handle)["counties"]


def normalize_zip(value):
    """A five-digit ZIP string, or None.

    Accepts "27288", "27288-1234", "272881234", surrounding spaces,
    and a five-digit int. Everything else — blank, "2728", a float,
    free text — is None, because a repaired ZIP is a guessed place.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return str(value) if 10000 <= value <= 99999 else None
    if not isinstance(value, str):
        return None
    match = _ZIP_RE.match(value.strip())
    return match.group(1) if match else None


def zip_centroid(zip_code):
    """(latitude, longitude) of a ZIP area's Census point, or None.

    None means the ZIP is malformed, outside DC/GA/NC/SC/TN/VA/WV,
    or has no ZCTA (many PO-box ZIPs). Never an approximation of a
    neighbouring ZIP.
    """
    code = normalize_zip(zip_code)
    return _zips().get(code) if code else None


def haversine_miles(a, b):
    """Straight-line miles between two (latitude, longitude) points.

    Raises ValueError on a malformed or out-of-range point, rather
    than returning a number nobody should trust.
    """
    points = []
    for point in (a, b):
        try:
            lat, lon = float(point[0]), float(point[1])
        except (TypeError, ValueError, IndexError, KeyError):
            raise ValueError("not a (latitude, longitude) point: %r"
                             % (point,))
        if not (math.isfinite(lat) and math.isfinite(lon)
                and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("point out of range: %r" % (point,))
        points.append((lat, lon))
    (lat1, lon1), (lat2, lon2) = points
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    h = (math.sin(math.radians(lat2 - lat1) / 2) ** 2
         + math.cos(phi1) * math.cos(phi2)
         * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_MILES * math.asin(min(1.0, math.sqrt(h)))


def _truthy(value):
    """hide_address as the database (1/0) or the seed may spell it."""
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "y")
    return bool(value)


def is_distance_hidden(resource):
    """True when no distance may be shown for this listing.

    Domestic violence and hide_address, the same rule as
    app.can_show_address — plus fail-closed: a row with no category
    cannot be cleared, so it gets no distance either.
    """
    category = _field(resource, "category")
    if not isinstance(category, str) or not category.strip():
        return True
    if category.strip().lower() == "domestic_violence":
        return True
    return _truthy(_field(resource, "hide_address"))


def distance_miles(origin_zip, resource):
    """Approximate straight-line miles, or None when unknown/hidden.

    ``resource`` is a whole listing, dict or sqlite3.Row, carrying
    at least ``zip``, ``category``, and ``hide_address``. None for
    domestic violence, hide_address, a row with no category, and a
    missing, malformed, or unknown ZIP on either end. The state
    line is not special: Eden NC to Danville VA is just a distance.
    """
    if is_distance_hidden(resource):
        return None
    origin = zip_centroid(origin_zip)
    target = zip_centroid(_field(resource, "zip"))
    if origin is None or target is None:
        return None
    return haversine_miles(origin, target)


def format_miles(miles):
    """Plain label for a distance, or "" when there is none.

    "about 20 miles (straight line, ZIP center to ZIP center,
    approximate)". Whole miles on purpose: a decimal would claim a
    precision a ZIP area does not have.
    """
    if isinstance(miles, bool) or not isinstance(miles, (int, float)):
        return ""
    if not math.isfinite(miles) or miles < 0:
        return ""
    if miles < 1:
        words = "less than 1 mile"
    else:
        whole = int(miles + 0.5)
        words = "about %d %s" % (whole, "mile" if whole == 1 else "miles")
    return "%s (straight line, ZIP center to ZIP center, approximate)" % words


def sort_by_distance(rows, origin_zip):
    """A new list, nearest known distance first, unknown last.

    Stable: equal distances and the whole unknown group keep the
    order they came in, so a caller can sort by relevance first.
    Domestic violence and hide_address listings are unknown here —
    a caller showing crisis help must not let this bury them; keep
    them in their own group or keep the unsorted order for them.
    An unknown origin ZIP returns the rows in their original order.
    """
    rows = list(rows)
    distances = [distance_miles(origin_zip, row) for row in rows]
    order = sorted(
        range(len(rows)),
        key=lambda i: (distances[i] is None,
                       distances[i] if distances[i] is not None else 0.0,
                       i))
    return [rows[i] for i in order]


def _ranked(origin_zip, points):
    """[(key, miles), ...] nearest first, or None for a bad origin."""
    origin = zip_centroid(origin_zip)
    if origin is None:
        return None
    ranked = [(key, haversine_miles(origin, point))
              for key, point in points]
    ranked.sort(key=lambda item: (item[1], item[0]))
    return ranked


def nearest_zips(origin_zip, limit=10, max_miles=None):
    """[(zip, miles), ...] nearest other ZIP areas, [] if unknown.

    The origin ZIP itself is left out. ``max_miles`` caps the radius
    before ``limit`` is applied.
    """
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        return []
    ranked = _ranked(origin_zip, _zips().items())
    if ranked is None:
        return []
    origin = normalize_zip(origin_zip)
    ranked = [(code, miles) for code, miles in ranked
              if code != origin
              and (max_miles is None or miles <= max_miles)]
    return ranked[:limit]


def zips_within(origin_zip, miles):
    """[(zip, miles), ...] within a radius, origin included.

    For narrowing a search before it hits the database. [] when the
    origin is unknown or the radius is not a usable number.
    """
    if (isinstance(miles, bool) or not isinstance(miles, (int, float))
            or not math.isfinite(miles) or miles < 0):
        return []
    ranked = _ranked(origin_zip, _zips().items())
    if ranked is None:
        return []
    return [(code, dist) for code, dist in ranked if dist <= miles]


def _county_key(name):
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


@functools.lru_cache(maxsize=1)
def _county_index():
    """(state, normalized name) -> GEOID, full and bare names.

    A bare name ("Rockingham", "Danville", "Charles City") is only
    indexed when it is unambiguous in its state; the four ambiguous
    Virginia names go through _COUNTY_ALIASES, the seed's spelling.
    """
    index, bare = {}, {}
    for geoid, county in _counties().items():
        index[(county["state"], _county_key(county["name"]))] = geoid
        stem = re.sub(r"\s+(county|city)$", "", county["name"],
                      flags=re.IGNORECASE)
        bare.setdefault((county["state"], _county_key(stem)),
                        []).append(geoid)
    for key, geoids in bare.items():
        if len(geoids) == 1:
            index.setdefault(key, geoids[0])
    for key, official in _COUNTY_ALIASES.items():
        geoid = index.get((key[0], _county_key(official)))
        if geoid:
            index[key] = geoid
    return index


def county_centroid(state, county):
    """(latitude, longitude) of a county's Census point, or None.

    Takes the seed's spelling ("NC", "Rockingham"; "VA", "Danville";
    "VA", "Richmond County") or the Census name ("Rockingham
    County", "Danville city"). A county that does not exist in that
    state is None, never the same name one state over.
    """
    if not isinstance(state, str) or not county:
        return None
    geoid = _county_index().get((state.strip().upper(),
                                 _county_key(county)))
    if not geoid:
        return None
    entry = _counties()[geoid]
    return (float(entry["lat"]), float(entry["lon"]))


def counties_within(origin_zip, miles):
    """Counties whose Census point is within a radius, nearest first.

    Each entry is {"geoid", "state", "name", "miles"} with the
    Census name ("Rockingham County", "Danville city"), which is not
    always the seed's spelling — county_centroid reads both. A
    county point is a rough centre: a big county can touch the
    radius while its point sits outside it, so treat this as
    "nearby counties", not a boundary test. [] for a bad origin.
    """
    if (isinstance(miles, bool) or not isinstance(miles, (int, float))
            or not math.isfinite(miles) or miles < 0):
        return []
    return [entry for entry in _ranked_counties(origin_zip)
            if entry["miles"] <= miles]


def _ranked_counties(origin_zip):
    ranked = _ranked(origin_zip,
                     [(geoid, (float(c["lat"]), float(c["lon"])))
                      for geoid, c in _counties().items()])
    if ranked is None:
        return []
    return [{"geoid": geoid, "state": _counties()[geoid]["state"],
             "name": _counties()[geoid]["name"], "miles": dist}
            for geoid, dist in ranked]


def nearest_counties(origin_zip, limit=10):
    """The nearest county points, same shape as counties_within."""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        return []
    return _ranked_counties(origin_zip)[:limit]
