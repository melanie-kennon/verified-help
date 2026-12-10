# Verified Aid P0/P1 + On Scene — Dec 10, 2026

## UX rule
User friendly, calm, not chaotic, more information without clutter.
Gated nav is only Tonight / Search / Situations / More (plus account/language).
44px targets, plain words, mobile first, detail in expanders.

## Built
- `/tonight`: one ZIP/county → warm place, hot meal, crisis, Coordinated Entry,
  NWS weather/threshold call-to-confirm, what-to-bring + document guides,
  printable/large print with 30-day expiry.
- Distance: Census ZIP-center approximate straight line in search, ZIP,
  Right Now, Tonight, border. 35-mile SQL-narrowed radius crosses NC/VA
  (Eden surfaces Danville). DV/hidden never distance, never radius-admitted
  (radius itself must not narrow location), shown first in distance sort.
- Coordinated Entry banner/routing or honest missing message.
- `/proof`, `/proof/<state>/<county>`: public counts only, definitions,
  missing kinds, correction promise, no paid placement; no names/phones.
- Source/date/method (missing named) every card/detail; call script expanders.
- `/more`, `/border`, `/modes[/<slug>]` police/EMS/jail/discharge/school/library,
  `/patrol-sheet/<state>/<county>` short URL verifiedaid.org + expiry,
  `/season-calendar`, `/benefits`, `/changes` default 7 days.
- `/on-scene`: gated NWS NC/VA alerts + tonight low vs thresholds (4s timeout,
  feed-down official link, no stale-as-today), explicit crisis receiving/
  co-response listings, official link-outs, guide cards. FEMA only with
  disaster mode (`?disaster=1` gated or VERIFIED_AID_DISASTER_MODE=1),
  no capacity/population. `/wellness` separate.
- Admin `/admin/phone-checks`, mark phone-checked date/method/audit (no calls
  by app), `POST /admin/changes/refresh` baseline then address-free diffs.
- Search quality exact audit rule: precise codes, fallback only, never union;
  text ZIP, whole words, description ranks not admits when codes exist,
  intents rank not hide, chips/did-you-mean/useful zero, 25/page.
- Quick wins: db row index dict, g-cached professional, `/healthz`,
  authenticated private no-store, honest public claims, checker no longer
  stamps no-website/network-failed rows, CSV formula + DV ZIP/address blank,
  http/https hrefs only. Spanish chrome; listing data English as published.

## New tables / env / data
`init_db()` creates `listing_snapshots`, `listing_changes` + place index on
first use (SQLite and Turso path; parent should verify live after merge).
No seed change. Delta loaders must not overwrite snapshots/changes.
`VERIFIED_AID_CONTACT` optional monitored mailbox — shown only if valid;
do not publish a placeholder. `VERIFIED_AID_DISASTER_MODE=1` optional.
Census: `data/zip_centroids.json`, `data/county_centroids.json`,
`data/build_geo_data.py`, `data/README.md` (2024 Gazetteer, see geo.py).

## Deferred / hard no
- Trial/demo county/free access: NOT built. Melanie paid-only; needs her
  explicit decision.
- Generated QR/PDF: no qrcode/reportlab locally; print-to-PDF + short URL.
- PWA/offline sync, email alerts, professional CSV, full Spanish listing data,
  CSRF tokens, admin 2FA, hosting/workers, FTS/normalized tables,
  VDOT/NCDOT permissions.
- Never: client records, closed-loop/EHR/HIPAA, live beds/funds/capacity,
  eligibility promises, outages, scanner/CAD/calls, unit locations, warrants,
  mugshots/inmate/offender, diversion/ER waits, stitched closure/boil/cooling
  lists, court scraping, commercial tow/locksmith/bail/motel/cleanup/hazmat,
  personal officer/magistrate/chaplain/clinician numbers, Knox, DV/foster
  addresses, hidden Red Cross layers, restricted bed boards.

## Risks
Radius/state season/admin queries need live timing check; NWS/FEMA runtime
only (tests mocked); checker may leave older phone method beside newer website
date — review method semantics; pagination changes broad result pages;
public proof reveals counts/gaps by design; weather is forecast, always
call to confirm. Screenshots: generic subagent has no browser tooling;
HTML checks done, screenshots not possible here.
