"""Tests for Census distance data and geo.py. Run with:
python3 test_geo.py

Real Census points, hand-made listings, nothing here reaches the
internet and the seed is never loaded. Distance checks are sane
bands around the real geography (Eden NC to Danville VA is about
twenty straight-line miles), not exact numbers copied out of the
code — a band fails if the data or the maths is wrong, and survives
a Census vintage refresh that moves a point a little.
"""

import json
import math
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import geo  # noqa: E402

PASSED = 0
EDEN = "27288"        # Eden, NC
DANVILLE = "24540"    # Danville, VA, across the state line
REIDSVILLE = "27320"  # Reidsville, NC
RALEIGH = "27601"     # Raleigh, NC


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def listing(name, zip_code, category="food", hide_address=0):
    return {"name": name, "zip": zip_code, "category": category,
            "hide_address": hide_address}


def names(rows):
    return [row["name"] for row in rows]


# --- the dataset is the real Census import it claims to be -----------
with open(os.path.join(geo.DATA_DIR, "zip_centroids.json")) as handle:
    zip_data = json.load(handle)
with open(os.path.join(geo.DATA_DIR, "county_centroids.json")) as handle:
    county_data = json.load(handle)
check("zip data: Census source, 2024/2020 vintage, checksum",
      zip_data["_meta"]["source"].startswith("U.S. Census Bureau")
      and "2024 Gazetteer" in zip_data["_meta"]["vintage"]
      and "2020 Census" in zip_data["_meta"]["vintage"]
      and zip_data["_meta"]["source_url"].startswith(
          "https://www2.census.gov/")
      and len(zip_data["_meta"]["source_sha256"]) == 64)
check("zip data: count matches, regional not national",
      zip_data["_meta"]["count"] == len(zip_data["zips"]) == 4367)
check("county data: Census 2024, 589 counties and equivalents",
      county_data["_meta"]["count"] == len(county_data["counties"]) == 589
      and "2024" in county_data["_meta"]["vintage"]
      and county_data["_meta"]["states"]
      == ["DC", "GA", "NC", "SC", "TN", "VA", "WV"])
check("every point sits in the served region",
      all(29 < lat < 41 and -91 < lon < -74
          for lat, lon in zip_data["zips"].values())
      and all(29 < c["lat"] < 41 and -91 < c["lon"] < -74
              for c in county_data["counties"].values()))
eden = geo.zip_centroid(EDEN)
check("Eden point is in northern North Carolina",
      eden is not None and 36.2 < eden[0] < 36.7 and -80.0 < eden[1] < -79.5)

# --- ZIP spelling ------------------------------------------------------
check("zip spellings accepted",
      geo.normalize_zip("27288") == EDEN
      and geo.normalize_zip(" 27288-1234 ") == EDEN
      and geo.normalize_zip("272881234") == EDEN
      and geo.normalize_zip(27288) == EDEN)
check("malformed zips are None, never repaired",
      all(geo.normalize_zip(bad) is None for bad in
          ("", None, "2728", "272888", "Eden", "27288-12", 2728,
           27288.0, True, ["27288"])))
check("unknown, out-of-region and no-ZCTA zips are None",
      geo.zip_centroid("90210") is None       # California, not served
      and geo.zip_centroid("28563") is None   # seed ZIP with no ZCTA
      and geo.zip_centroid("99999") is None
      and geo.zip_centroid("") is None)

# --- haversine ---------------------------------------------------------
check("haversine: same point is zero",
      geo.haversine_miles(eden, eden) == 0.0)
check("haversine: a degree of latitude is about 69 miles",
      68 < geo.haversine_miles((36.0, -79.0), (37.0, -79.0)) < 70)
for bad in (None, (91.0, 0.0), (36.0, -181.0), ("x", 0.0), (36.0,)):
    try:
        geo.haversine_miles(eden, bad)
        raise AssertionError("bad point accepted: %r" % (bad,))
    except ValueError:
        pass
check("haversine: malformed points raise, not a number", True)

# --- real distances, state line included -------------------------------
check("same ZIP is zero miles",
      geo.distance_miles(EDEN, listing("Eden", EDEN)) == 0.0)
danville = geo.distance_miles(EDEN, listing("Danville", DANVILLE))
check("Eden NC to Danville VA is a plausible cross-border distance",
      danville is not None and 15 < danville < 26)
reidsville = geo.distance_miles(EDEN, listing("Reidsville", REIDSVILLE))
raleigh = geo.distance_miles(EDEN, listing("Raleigh", RALEIGH))
check("Reidsville nearer than Danville, Danville far nearer than Raleigh",
      8 < reidsville < 16 < danville < raleigh and 65 < raleigh < 95)
check("distance is symmetric across the state line",
      abs(geo.distance_miles(DANVILLE, listing("Eden", EDEN))
          - danville) < 1e-9)
check("ZIP+4 listing still measures",
      geo.distance_miles(EDEN, listing("Danville", DANVILLE + "-1234"))
      == danville)

# --- domestic violence and hidden addresses never get a distance -------
check("domestic violence: no distance, even in the same ZIP",
      geo.distance_miles(EDEN, listing("DV", EDEN,
                                       category="domestic_violence"))
      is None
      and geo.distance_miles(EDEN, listing("DV", DANVILLE,
                                           category=" Domestic_Violence "))
      is None)
check("hide_address: no distance, however it is spelled",
      all(geo.distance_miles(EDEN, listing("H", DANVILLE,
                                           hide_address=value)) is None
          for value in (1, True, "1", "true", "yes")))
check("hide_address off, however spelled, still measures",
      all(geo.distance_miles(EDEN, listing("H", DANVILLE,
                                           hide_address=value)) == danville
          for value in (0, False, "0", "", None)))
check("a row with no category fails closed",
      geo.distance_miles(EDEN, {"zip": DANVILLE}) is None
      and geo.distance_miles(EDEN, listing("X", DANVILLE, category=""))
      is None
      and geo.is_distance_hidden({"zip": DANVILLE}))
check("missing, malformed, unknown and absent listings are None",
      geo.distance_miles(EDEN, listing("X", "")) is None
      and geo.distance_miles(EDEN, listing("X", "2728")) is None
      and geo.distance_miles(EDEN, listing("X", "90210")) is None
      and geo.distance_miles(EDEN, None) is None
      and geo.distance_miles("99999", listing("X", DANVILLE)) is None
      and geo.distance_miles("", listing("X", DANVILLE)) is None)

# --- sqlite3.Row, the shape the app actually holds ---------------------
db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE r (name TEXT, zip TEXT, category TEXT, "
           "hide_address INTEGER)")
db.executemany("INSERT INTO r VALUES (?, ?, ?, ?)", [
    ("Danville pantry", DANVILLE, "food", 0),
    ("DV shelter", EDEN, "domestic_violence", 1)])
rows = db.execute("SELECT * FROM r ORDER BY rowid").fetchall()
check("sqlite Row measures like a dict",
      geo.distance_miles(EDEN, rows[0]) == danville)
check("sqlite Row domestic violence stays hidden",
      geo.distance_miles(EDEN, rows[1]) is None)
db.close()

# --- labels -------------------------------------------------------------
check("label says straight line, ZIP center, approximate",
      geo.format_miles(danville)
      == "about 20 miles (straight line, ZIP center to ZIP center, "
         "approximate)")
check("label: under a mile, one mile, whole miles only",
      geo.format_miles(0.0).startswith("less than 1 mile (")
      and geo.format_miles(1.2).startswith("about 1 mile (")
      and geo.format_miles(11.92).startswith("about 12 miles (")
      and "." not in geo.format_miles(11.92).split("(")[0])
check("label: no distance, no words",
      all(geo.format_miles(bad) == "" for bad in
          (None, -1, math.nan, math.inf, "20", True)))
check("distance note denies driving distance",
      "not driving" in geo.DISTANCE_NOTE
      and "Census" in geo.DISTANCE_NOTE)

# --- sorting -------------------------------------------------------------
mixed = [listing("Raleigh", RALEIGH),
         listing("Unknown A", ""),
         listing("Danville", DANVILLE),
         listing("DV", EDEN, category="domestic_violence"),
         listing("Eden", EDEN),
         listing("Unknown B", "90210"),
         listing("Reidsville", REIDSVILLE)]
ordered = geo.sort_by_distance(mixed, EDEN)
check("sort: nearest first across the state line, unknown last",
      names(ordered) == ["Eden", "Reidsville", "Danville", "Raleigh",
                         "Unknown A", "DV", "Unknown B"])
check("sort: unknown group keeps its incoming order",
      names(ordered)[4:] == ["Unknown A", "DV", "Unknown B"])
check("sort: equal distances are stable",
      names(geo.sort_by_distance(
          [listing("First", DANVILLE), listing("Second", DANVILLE),
           listing("Eden", EDEN)], EDEN))
      == ["Eden", "First", "Second"])
check("sort: unknown origin keeps the original order",
      names(geo.sort_by_distance(mixed, "99999")) == names(mixed))
check("sort: a new list, the caller's list untouched",
      ordered is not mixed and names(mixed)[0] == "Raleigh"
      and geo.sort_by_distance([], EDEN) == [])

# --- nearby ZIPs ---------------------------------------------------------
near = geo.nearest_zips(EDEN, limit=8)
check("nearest zips: sorted, origin left out, limit kept",
      len(near) == 8 and EDEN not in [code for code, _ in near]
      and [m for _, m in near] == sorted(m for _, m in near)
      and all(m > 0 for _, m in near))
check("nearest zips cross into Virginia",
      any(code.startswith("24") for code, _ in near[:5]))
check("nearest zips: radius cap and bad input",
      all(m <= 12 for _, m in geo.nearest_zips(EDEN, 50, max_miles=12))
      and geo.nearest_zips("99999") == []
      and geo.nearest_zips(EDEN, limit=0) == [])
within = geo.zips_within(EDEN, 25)
check("zips within: origin included at zero, all inside the radius",
      within[0] == (EDEN, 0.0) and len(within) > 10
      and all(m <= 25 for _, m in within)
      and DANVILLE in [code for code, _ in within])
check("zips within: bad radius or origin is empty",
      geo.zips_within(EDEN, -1) == [] and geo.zips_within(EDEN, "25") == []
      and geo.zips_within("99999", 25) == [])

# --- counties ------------------------------------------------------------
check("county: seed spelling and Census name agree",
      geo.county_centroid("NC", "Rockingham")
      == geo.county_centroid("nc", "Rockingham County")
      and geo.county_centroid("VA", "Danville")
      == geo.county_centroid("VA", "Danville city"))
check("county: Virginia city and county of one name stay apart",
      geo.county_centroid("VA", "Richmond")
      != geo.county_centroid("VA", "Richmond County")
      and geo.county_centroid("VA", "Fairfax")
      != geo.county_centroid("VA", "Fairfax City")
      and geo.county_centroid("VA", "Roanoke")
      != geo.county_centroid("VA", "Roanoke County"))
check("county: Charles City, DC, and names that do not exist there",
      geo.county_centroid("VA", "Charles City") is not None
      and geo.county_centroid("DC", "District of Columbia") is not None
      and geo.county_centroid("NC", "Danville") is None
      and geo.county_centroid("WV", "Tazewell") is None
      and geo.county_centroid("NC", "") is None
      and geo.county_centroid(None, "Rockingham") is None)
nearby = geo.counties_within(EDEN, 30)
check("counties within: Rockingham NC and Danville VA, nearest first",
      nearby[0]["name"] == "Rockingham County"
      and nearby[0]["state"] == "NC"
      and ("VA", "Danville city")
      in [(c["state"], c["name"]) for c in nearby]
      and [c["miles"] for c in nearby]
      == sorted(c["miles"] for c in nearby)
      and all(c["miles"] <= 30 and len(c["geoid"]) == 5 for c in nearby))
check("nearest counties and bad input",
      geo.nearest_counties(EDEN, 3) == nearby[:3]
      and geo.nearest_counties("99999") == []
      and geo.counties_within(EDEN, math.inf) == [])

print("\n%d checks passed." % PASSED)
