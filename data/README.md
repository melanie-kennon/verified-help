# Distance data

Real U.S. Census Bureau points, retrieved 2026-12-10, so Verified
Aid can say "about 20 miles" across the state line instead of
guessing. `geo.py` is the only reader; `build_geo_data.py` rebuilds
both files by hand (never at app or test time) and records the
source checksums in each file's `_meta`.

- `zip_centroids.json` — 4,367 ZIP Code Tabulation Areas from the
  2024 Gazetteer (ZCTAs are based on 2020 Census tabulation blocks):
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip
  The regional cut is the Census Bureau's own 2020 ZCTA-to-county
  relationship file (every ZCTA touching DC, GA, NC, SC, TN, VA, or
  WV), plus any seed ZIP that has a ZCTA — no ZIP range is guessed:
  https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt
- `county_centroids.json` — 589 counties and county-equivalents
  (Virginia independent cities and DC included) from the 2024
  Gazetteer counties file:
  https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip

Gazetteer page:
https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2024.html

The coordinates are INTPTLAT / INTPTLONG, the Bureau's
representative internal point for an area. "Centroid" in the file
names is shorthand for that published point, not a centroid we
computed and never a street address. Distances are straight-line,
ZIP area to ZIP area, and approximate — not driving miles.

A USPS ZIP with no ZCTA (many PO-box and unique ZIPs; 57 of the
seed's listing ZIPs on 2026-12-10) is absent on purpose: its
distance is unknown, never filled in from a nearby ZIP. Domestic
violence and `hide_address` listings never get a distance at all;
that rule lives in `geo.distance_miles`, not in this data.
