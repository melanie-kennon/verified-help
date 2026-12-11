# NC + VA in-depth: real help right now

Melanie, Dec 10, 2026: "real help right now on hand is the main
point for every person in every situation", plus winter shelters
and warming stations because it is cold and getting colder.

## What a professional sees

The logged-in first screen is Right Now: ZIP or county, optional
situation or kind of help, then winter shelters and warming
stations, open or answering 24/7, open now from published hours,
hours not published shown as "call" (never hidden), and closed
now. Nine situation pages (2am homeless, DV victim who will not
go to a shelter, overdose survivor, suicidal teen, older person
with no heat, jail release with nothing, child left at a scene,
stranded traveler, hospital discharge with no home) pull real
listings local first, then linked counties, then nationwide, with
first call, backups, tonight, tomorrow, a printable handout, and
a disclaimer that this does not replace 911, agency policy,
clinical judgment, or mandated reporting. The full directory
search and browse stay where they were, below the centerpiece.

Barrier filters (no ID, no insurance, walk-in, couples, pets,
wheelchair, record, sobriety, referral, children, medical,
intoxicated), referral source, drop-off, same-day, language, free,
and sorts only match explicit published values. Printable and
large-print handouts and county cheat sheets carry the date
printed. County gaps are derived from the data ("no verified
general emergency shelter listing in this county in Verified
Aid") with the linked counties' real options. The trust record
shows website- or phone-checked only when recorded, last checked,
and source. Domestic violence addresses are never shown anywhere,
including print, summaries, directions, and CSV.

ZIP results include nearby counties linked in the directory's own
data by shared local ZIPs and published service areas (Eden
surfaces Caswell). That is ZIP order, not a distance claim: the
directory holds no coordinates, and service ZIPs are never guessed.

## Schema contract

All optional, missing = unknown / call to ask. See `indepth.py`
for the exact contract: `answers_24_7`, `last_intake`,
`after_hours_phone`, `same_day`, `barriers` (seed dict, database
JSON text; yes/no only), `referral_accepts` (seed list of
police/ems/hospital/jail/school/self/agency, database JSON list),
`drop_off`, `referral_phone`, `check_method` (website/phone),
`funding_status` (dated text, never a live balance), and winter
fields `season_dates`, `temp_threshold`, `check_in_time`,
`pickup_points`, `season_status`. Help types gained
`winter_shelter` and `warming_station` (60 types). A winter
listing is confirmed only when `season_status` plainly says so.

Hours are parsed conservatively in Eastern time. Only a fully
read plain weekly schedule or 24/7 statement answers open/closed;
seasons, monthly days, holidays, appointments, closures, and
mixed program text are unknown.

Data patches apply with `tools/apply_data_patch.py`: dry run by
default, exact name+phone+county+state match, unmatched reported,
barriers merged, domestic violence addresses refused.

## Upgrades built

Saved listings and saved searches per account (no client data),
session-only recently viewed, copy referral summary, email/text
through the professional's own apps (mailto/sms, nothing sent or
stored by the site), large print, Spanish menus with listing data
left in English, skip link / landmarks / focus / print CSS, ZIP
SQL narrowing and indexes, external directions (never DV),
language and cost filters, open-now / last-checked / name sorts,
stale and re-check badges, better report reasons, admin
data-quality by county, provider correction requests reviewed by
hand, owner-only county CSV, keyboard shortcuts (`/` and `R`),
security headers, cross-site POST refusal, SameSite cookies,
login throttle, password minimum, public-only robots and meta,
admin action log.

## Deferred, with reasons

- Distance and nearest-by-miles: no coordinates or ZIP centroid
  dataset in the repo; inventing distances would be a lie. A real
  Census adjacency/centroid import is the clean next step and can
  replace shared-ZIP linking.
- PWA/offline directory: caching a paid, gated directory on shared
  work devices is a security risk. Printable cheat sheets cover
  the offline need safely.
- Professional CSV export: a scraping door around the paid
  directory. Owner-only CSV is built.
- Full Spanish listing data: machine-translated intake rules
  cannot be called verified. Menus are Spanish; data stays as
  published.
- Counts caching: indexes and grouped counts are fast enough, and
  stale trust numbers are worse than a query.
- Token CSRF on every form: SameSite=Lax plus Origin refusal cover
  browser forgery today; token plumbing should land with its own
  test pass, not inside this merge.
- Live beds/funds, claimed listings, closed-loop referrals,
  HIPAA/EHR, client records, public directory: hard no.

## Merging after Wave 24

This branch never touched `seed_resources.json`, `README.md`,
`GAPS.md`, or `SOURCES.md`. The likely conflicts are none in data
files; code conflicts only if main also changed `app.py`,
`config.py`, `help_types.py`, `seed.py`, or templates. After
merging, the live database needs the new columns (the app adds
them on first use), the winter re-tag runs in the background
backfill, and researched patches should go through
`tools/apply_data_patch.py` and then the usual delta load — note
the delta loader must include the new columns, because seed
insert-only loading refreshes in-depth fields but a custom delta
script may not.

## Meals in any form — standing rule (Melanie, Dec 10, 2026 19:44)

Every county pass must list ANY spot offering lunch/dinner (or
breakfast) for people experiencing homelessness, in any form:
soup kitchen, church meal, bag/sack/boxed lunch (even a peanut
butter sandwich), soup truck/van, mobile meal, grab-and-go,
sandwich ministry, shelter meal open to non-residents. Record
days, hours, location/door, and who can get it; residents-only
meals say so. All carry `hot_meals` ("Meals / Hot Meals / Bag
Lunches"); the classifier and search match bag/sack/boxed lunch,
soup truck, mobile meals, grab-and-go, sandwich, and direct
meal phrases in description or intake text, never a food bank
that only supplies partner meal programs.
