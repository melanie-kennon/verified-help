"""Rebuild Verified Aid's Census distance data. Run by hand only:

    python3 data/build_geo_data.py
    python3 data/build_geo_data.py --source-dir /tmp/census-geo

This is NOT run by the app or the tests. It downloads three official
U.S. Census Bureau files (or reads already-downloaded copies from
--source-dir), keeps only the region Verified Aid serves, and writes
data/zip_centroids.json and data/county_centroids.json.

Sources (U.S. Census Bureau, www2.census.gov):

- 2024 Gazetteer, ZIP Code Tabulation Areas (ZCTAs are based on 2020
  Census tabulation blocks):
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip
- 2024 Gazetteer, counties (2024 geography; includes Virginia's
  independent cities and the District of Columbia):
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip
- 2020 ZCTA-to-county relationship file, used ONLY to decide which
  ZCTAs touch NC, VA, SC, TN, GA, WV, or DC, so the regional cut is
  the Census Bureau's own geography, not a guessed ZIP range:
  https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt

Gazetteer page:
https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2024.html

Honesty note on the word "centroid": the Gazetteer coordinates are
INTPTLAT / INTPTLONG, the Census Bureau's representative internal
point for each area. That is the point the Bureau publishes for
labeling and approximate distance; it is not a surveyed street
address and not a mathematical centroid computed by us. Distances
built on it are straight-line, area-to-area, and approximate.

Regional cut: every ZCTA that touches NC, VA, SC, TN, GA, WV, or DC
in the 2020 relationship file, plus any five-digit ZIP that appears
in seed_resources.json (the ``zip`` field or ``service_zips``) and
exists in the Gazetteer. seed_resources.json is read, never written.
A USPS ZIP with no ZCTA (many PO-box and unique ZIPs) is simply
absent: its distance is unknown, never guessed.
"""

import argparse
import csv
import datetime
import hashlib
import io
import json
import os
import re
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

SOURCES = {
    "2024_Gaz_zcta_national.zip":
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
        "2024_Gazetteer/2024_Gaz_zcta_national.zip",
    "2024_Gaz_counties_national.zip":
        "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
        "2024_Gazetteer/2024_Gaz_counties_national.zip",
    "tab20_zcta520_county20_natl.txt":
        "https://www2.census.gov/geo/docs/maps-data/data/rel2020/"
        "zcta520/tab20_zcta520_county20_natl.txt",
}

# State FIPS -> USPS, for the region Verified Aid serves.
STATES = {"11": "DC", "13": "GA", "37": "NC", "45": "SC",
          "47": "TN", "51": "VA", "54": "WV"}


def fetch(name, source_dir):
    if source_dir:
        with open(os.path.join(source_dir, name), "rb") as handle:
            return handle.read()
    with urllib.request.urlopen(SOURCES[name], timeout=120) as response:
        return response.read()


def gazetteer_rows(blob):
    """Rows of a Gazetteer zip; its TSV pads fields with spaces."""
    archive = zipfile.ZipFile(io.BytesIO(blob))
    text = archive.read(archive.namelist()[0]).decode("utf-8-sig")
    rows = []
    for row in csv.DictReader(io.StringIO(text), delimiter="\t"):
        rows.append({key.strip(): (value or "").strip()
                     for key, value in row.items() if key})
    return rows


def seed_zips():
    path = os.path.join(REPO, "seed_resources.json")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as handle:
        listings = json.load(handle)
    found = set()
    for listing in listings:
        value = str(listing.get("zip") or "").strip()
        if re.fullmatch(r"\d{5}(-\d{4})?", value):
            found.add(value[:5])
        found.update(re.findall(
            r"\b\d{5}\b", str(listing.get("service_zips") or "")))
    return found


def write_json(name, meta, key, entries):
    """One entry per line: compact, but a diff still means something."""
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("{\n")
        handle.write('"_meta": %s,\n' % json.dumps(meta, indent=1,
                                                   sort_keys=True))
        handle.write('"%s": {\n' % key)
        items = sorted(entries.items())
        for index, (entry_key, value) in enumerate(items):
            comma = "," if index < len(items) - 1 else ""
            handle.write("%s: %s%s\n" % (json.dumps(entry_key),
                                         json.dumps(value), comma))
        handle.write("}}\n")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",
                        help="read the three Census files from here "
                             "instead of downloading them")
    args = parser.parse_args()

    blobs = {name: fetch(name, args.source_dir) for name in SOURCES}
    digests = {name: hashlib.sha256(blob).hexdigest()
               for name, blob in blobs.items()}
    retrieved = datetime.date.today().isoformat()

    national = {}
    for row in gazetteer_rows(blobs["2024_Gaz_zcta_national.zip"]):
        national[row["GEOID"]] = [float(row["INTPTLAT"]),
                                  float(row["INTPTLONG"])]

    regional = set()
    text = blobs["tab20_zcta520_county20_natl.txt"].decode("utf-8-sig")
    for row in csv.DictReader(io.StringIO(text), delimiter="|"):
        if (row["GEOID_COUNTY_20"][:2] in STATES
                and row["GEOID_ZCTA5_20"]):
            regional.add(row["GEOID_ZCTA5_20"])

    from_seed = seed_zips()
    keep = sorted((regional | from_seed) & set(national))
    zips = {code: national[code] for code in keep}

    counties = {}
    for row in gazetteer_rows(blobs["2024_Gaz_counties_national.zip"]):
        if row["USPS"] in STATES.values():
            counties[row["GEOID"]] = {
                "state": row["USPS"], "name": row["NAME"],
                "lat": float(row["INTPTLAT"]),
                "lon": float(row["INTPTLONG"])}

    common = {
        "source": "U.S. Census Bureau Gazetteer Files",
        "gazetteer_page":
            "https://www.census.gov/geographies/reference-files/"
            "time-series/geo/gazetteer-files.2024.html",
        "coordinates":
            "INTPTLAT/INTPTLONG, the Census Bureau's representative "
            "internal point for the area; approximate, straight-line "
            "use only, never a street address",
        "retrieved": retrieved,
        "states": sorted(STATES.values()),
        "rebuilt_by": "data/build_geo_data.py",
    }
    zip_meta = dict(common, **{
        "vintage": "2024 Gazetteer; ZCTAs based on 2020 Census "
                   "tabulation blocks",
        "source_url": SOURCES["2024_Gaz_zcta_national.zip"],
        "source_sha256": digests["2024_Gaz_zcta_national.zip"],
        "regional_cut_url": SOURCES["tab20_zcta520_county20_natl.txt"],
        "regional_cut_sha256":
            digests["tab20_zcta520_county20_natl.txt"],
        "regional_cut":
            "ZCTAs touching DC GA NC SC TN VA WV in the 2020 "
            "ZCTA-to-county relationship file, plus any ZIP in "
            "seed_resources.json that has a ZCTA; USPS ZIPs with no "
            "ZCTA are absent and read as unknown",
        "count": len(zips),
        "format": "five-digit ZCTA -> [latitude, longitude]",
    })
    county_meta = dict(common, **{
        "vintage": "2024 Gazetteer counties (2024 geography, "
                   "including Virginia independent cities and DC)",
        "source_url": SOURCES["2024_Gaz_counties_national.zip"],
        "source_sha256": digests["2024_Gaz_counties_national.zip"],
        "count": len(counties),
        "format": "county GEOID (state+county FIPS) -> "
                  "{state, name, lat, lon}; name is the Census name, "
                  "e.g. 'Rockingham County', 'Danville city'",
    })

    for path, count in (
            (write_json("zip_centroids.json", zip_meta, "zips", zips),
             len(zips)),
            (write_json("county_centroids.json", county_meta,
                        "counties", counties), len(counties))):
        print("%s: %d entries, %d bytes"
              % (path, count, os.path.getsize(path)))
    missing = sorted(from_seed - set(national))
    print("seed ZIPs with no ZCTA (distance unknown): %d %s"
          % (len(missing), " ".join(missing)))


if __name__ == "__main__":
    main()
