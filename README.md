# Verified Aid

One place for every social service, every county and city, every state — verified daily.

**Built by Melanie Kennon.**

Food, clothing, shelters, domestic violence support, mental health, addiction services, utility help, childcare, legal aid, transport, jobs help, home health, and more. Pick a state, then a county, then a city — or search by ZIP code. Every listing is checked before it goes live and checked again every day.

## Safety rule — non-negotiable

Domestic violence entries **never** show a street address anywhere on this site: not in lists, not on the detail page, not in the sitemap, not in any export. Hotline + organization name + general area only. This is to keep people safe. The rule is enforced in one place in the code, `can_show_address()` in `app.py`, and every page goes through it.

If you are in danger right now, call **911**. If you feel overwhelmed, call or text **988**.

## Who it is for

Verified Aid is for professionals only: social workers, addiction counselors, and other professionals who find help **for** a person they are trying to help. It is not for individuals to pull up themselves.

Professionals sign up with their name, organization, work email, and role. The owner (Melanie) reviews every request by hand and approves it in the admin page — no account can see the directory until it is approved. Everyone else sees only a landing page explaining who the directory is for and how to request access. No resources are ever shown to a logged-out visitor, and the sitemap lists public pages only.

## Paid access — how Melanie makes money from it

Verified Aid is a **paid product**. There is no free access for anyone. Organizations subscribe through Melanie, and the subscription is what pays her for building and maintaining the directory.

The gate has three parts, and all three must hold before an account can see a single resource:

1. **Logged in** as a professional.
2. **Approved** by Melanie in the admin page.
3. **Marked paid** by Melanie in the admin page — the account's organization has an active subscription.

An approved account that is not marked paid can log in, but it lands on a page saying its organization's subscription is not active. Search, browse, resource pages, and reports all stay closed to it. If a subscription lapses, Melanie marks the account unpaid and the directory closes again — the account keeps its approval, so it opens back up the moment she marks it paid.

The public landing page has a **For organizations** section, and `/subscribe` explains what an organization gets (verified listings, full intake details, data checked every day) and how subscribing works. The price is **$29/month per organization**, set in `config.py` as `SUBSCRIPTION_PRICE_LABEL`. **Major government agencies pay more** — custom pricing arranged with Melanie directly, and the subscribe page tells them to contact her for pricing. The Stripe payment link (`STRIPE_PAYMENT_LINK`) is still empty: until Melanie creates it, the subscribe page shows the price but no payment button — it honestly says subscription setup is in progress and to contact her to subscribe. Nothing is faked. When she creates the Stripe payment link and puts it in `config.py`, the subscribe button appears on the page.

## How it works

- **Home page** — for approved professionals: search by state, county, city, or ZIP code, plus two filters: the kind of help (food, shelter, medical care, education, financial help, home health, and more) and who it is for (children, adults, seniors, women and children, families, veterans, people with disabilities, immigrants, home health patients, or anyone). National help lines that work anywhere in the US are always shown.
- **Browse** — State → County → City, or **by ZIP code**: enter a ZIP and see everything for that ZIP in ranked tiers — listings that serve that ZIP first (their own ZIP, or the ZIP is in their published service-area ZIPs, `service_zips`), then the ZIP's county, then nationwide help lines. Every result card shows its tier in plain words ("Serves ZIP 27262", "Guilford County", "Nationwide"). A listing only claims a ZIP its own published source states; where a source gives no ZIP list, the listing behaves as county-wide. If no listing carries the ZIP yet, the ZIP's county is unknown to the data and the page falls back to the same first-3-digits ZIP area.
- **Search words** — the text box matches word by word, the way a person talks ("food and shelter for women" finds food and shelter listings), with category matches ranked first. It no longer needs the exact phrase.
- **Resource pages** — a Verified badge, the verified-on and last-checked dates, phone as a tap-to-call link, and a website link when there is one. Addresses are hidden for domestic violence entries and for any resource marked `hide_address`.
- **How to get help** — every resource page shows what it takes to actually get help: who can use it, what to bring, how intake works, intake hours, cost, waitlist, languages, and accessibility. Everything shown comes from what the organization itself publishes. Where it does not say, the page says "Call to ask" — nothing is guessed.
- **Report a problem** — every resource has a report button (approved, paid professionals only). Reports go to the owner to check and fix.
- **Admin** (`/admin`) — the owner only. Sees all listings, access requests waiting for approval, approved accounts with their paid/unpaid subscription status (and buttons to mark them paid or unpaid), visitor reports, daily check history, removed listings, and new candidates — and can run the daily check now.
- **Daily check** (`check_resources.py`) — see "Keeping the list fresh" below.

## Coverage (Dec 9, 2026 expansion)

**2,574 resources** in the seed, all verified from real sources on Dec 9–10, 2026 — nothing invented. 8 national entries, plus local entries in 5 states:

- **North Carolina: 2,014 entries, all 100 counties covered.** Every county has at least its DSS office. The deepest counties are Buncombe (16), Craven (15), Rockingham (15), Vance (15), and Wake (15). **Forsyth County deep pass done Dec 10, 2026: 7 → 48 entries**, including the small local layer (The Dwelling's winter shelter network, City with Dwellings, Sunnyside Ministry, the Shalom Project, Clemmons Food Pantry, Triad Dream Center, church food ministries) — see `GAPS.md` for what could not be verified and for Bethesda Center's October 2026 pause, which its listing states plainly. **Guilford County deep pass done Dec 10, 2026: 10 → 46 entries** — Greensboro's Interactive Resource Center, Weaver House's sister programs (Pathways, Partnership Village), Mary's House, Room at the Inn, Trillium, the county Behavioral Health Center, Fellowship Hall, ADS, Guilford Child Development, Senior Resources of Guilford, GTA — and a real High Point layer (Open Door Ministries, Leslie's House and West End's winter/White Flag shelters, Salvation Army High Point, ADS High Point, Caring Services, HPTS), so ZIP 27262 now returns 10 listings that serve that ZIP directly. **NC deepening wave 1 (Dec 10, 2026)** is raising the thinnest counties to the Forsyth standard, county by county: **Surry County deep pass done: 3 → 45 entries** (Shepherd's House, The Ark in Elkin, Yokefellow Ministry, Foothills and Tri-County food ministries, YVEDDI's DV program and transportation, Daymark, Grace Clinic, senior centers). **Stokes County deep pass done: 4 → 46 entries** (East Stokes Outreach Ministry, King Outreach Ministry, YVEDDI's Stokes DV office and Head Start sites, Daymark Stokes, LifeBrite Community Hospital of Stokes, King and Walnut Cove senior centers). **Davidson County deep pass done: 5 → 50 entries** (First Hope Ministries, Cooperative Community Ministry, Pastor's Pantry, Family Services of Davidson County, Daymark, Kintegra / Davidson Medical Ministries, Smart Start, DC Rides). **Davie County deep pass done: 2 → 43 entries** (Storehouse for Jesus' food, clothing and medical ministries, Family Promise, Just Hope, Davie Center for Violence Prevention, Daymark, YVEDDI transit and CSBG, Smart Start, Head Start). **Person County deep pass done: 4 → 39 entries** (Christian Help Center, Safe Haven of Person County — verified at its current crisis line 336-599-7233, not the unverified 2011 number — Freedom House Recovery Center, Person Family Medical Center, PATS transit). **Randolph County deep pass done: 6 → 46 entries** (Christians United Outreach Center, Our Daily Bread Soup Kitchen, Shelter of Hope, Lydia's Place, Family Crisis Center and Emmy's House, Randolph Senior Adults Association and RCATS, Merce Clinic). **Anson County deep pass done: 3 → 32 entries** (Anson Crisis Ministry, Feed My Lambs, the Anson County DV Coalition & Rape Crisis Center, Homes of Hope, Daymark Anson, ACTS transit, Council on Aging). **Cabarrus County deep pass done: 3 → 43 entries** (Cooperative Christian Ministry's pantry network and My Father's House shelter, Salvation Army Center of Hope, CVAN, Cabarrus Health Alliance, Daymark Cabarrus, Cabarrus Meals on Wheels, CK Rider and CCTS transit). **Caswell County deep pass done: 4 → 32 entries** (Caswell County Parish, County Outreach Ministry — verified in this pass after an earlier note said it couldn't be — Family Services DV, Caswell Family Medical Center, RHA, CATS transit, senior Meals on Wheels). **Lincoln County deep pass done: 4 → 41 entries** (Christian Ministry of Lincoln County, East Lincoln Christian Ministry and its Closet, Amy's House DV shelter, Hesed House of Hope, Kintegra, Monarch, TLC transit). **Montgomery County deep pass done: 3 → 37 entries** (eight church and community food pantries from the county's 2026 guide, Esther House's Montgomery DV office, Daymark Montgomery, Goshen Medical Center-Star FQHC, RCATS Montgomery line, Head Start in Troy and Candor). **Richmond County deep pass done: 3 → 47 entries** (Place of Grace / Richmond County Rescue Mission, New Horizons DV, 13 church pantries from the Extension list, Daymark and its children's crisis center, Samaritan Colony, Sandhills Community Action, ART transit). **Wave 1 is complete: all 12 counties raised to the Forsyth standard.** No NC county is left at DSS-only; the remaining wave-1 counties started at DSS plus one food bank (see `GAPS.md`). **NC deepening wave 2 (Dec 10, 2026)** continues with the next 12 thinnest counties: **Burke County deep pass done: 6 → 49 entries** (Meeting Place Mission's Suzy Fitzgerald Emergency Shelter and Burkemont Men's Transitional House, House of Refuge Ministries, Burke United Christian Ministries' pantry, soup kitchen, clothing closet and crisis help, Catawba Valley Healthcare and its mobile crisis team, High Country Community Health, Good Samaritan Clinic, four more Medicare home-health agencies). **Haywood County deep pass done: 6 → 48 entries** (Haywood Pathways Center's emergency, family and Cold Grace cold-weather shelters, Helping Hands of Haywood, Haywood Christian Ministry, the Healthy Haywood church pantry layer — Grace Episcopal, First UMC Waynesville's Friendship House, Community Kitchen Canton, Morningstar UMC — Balsam Center crisis facility, Appalachian Community Services mobile crisis, Blue Ridge Health and Meridian FQHC sites, Meals on Wheels Haywood). **Union County deep pass done: 4 → 49 entries** (Community Shelter of Union County, Turning Point's DV and sexual-assault lines and Cassie's Place, Common Heart's church pantry network, Union County Crisis Assistance Ministry, Community Health Services free clinic, Atrium Health Resource Medical FQHC, Matthews Free Medical Clinic, HealthQuest pharmacy help). **Hyde County deep pass done: 5 → 31 entries** — and it corrected a standing error: **Hyde County Hotline, Inc.** (Engelhard) is a real in-county domestic-violence and sexual-assault program with a 24-hour crisis line (252-925-2500) and a confidential emergency shelter in Hyde County, plus Ruth's House serving Hyde from Washington; the food layer is B.R.A.C.E. Community Outreach, Ocracoke's Bread of Life pantry and three Food Bank mobile stops; Hyde County Transit and the NCDOT ferry line cover transport; Integrated Family Services runs 24/7 mobile crisis. Hyde still has no general homeless shelter (see `GAPS.md`). **Moore County deep pass done: 5 → 47 entries** (Friend to Friend's DV crisis line and Serenity House, Team Workz, Bethany House and Bethesda recovery residences, Interfaith Food Pantry Aberdeen, West End UMC and Vass pantries, Meals on Wheels of the Sandhills, Trillium, Sandhills Community Action, Moore County Department of Aging — and a closure caught: the Southern Pines Salvation Army is permanently closed, noted in `GAPS.md`). **Rowan County deep pass done: 5 → 49 entries** (Family Crisis Council's 24/7 DV line, Rowan Helping Ministries' food pantry, Jeannie's Kitchen and homebound delivery, Daymark's Rowan Center and its 24/7 behavioral health urgent care, Vaya Partners, a dozen church and community pantries from the county's own list, Joseph's Closet, Rufty-Holmes senior services, Meals on Wheels of Rowan). **Cleveland County deep pass done: 4 → 48 entries** (Abuse Prevention Council's DV/sexual-assault line and its Lighthouse and Beacon shelters, Cleveland County Rescue Mission, Cleveland Crisis & Recovery Center's 24/7 walk-in crisis care, Kintegra FQHC sites in Shelby and Kings Mountain, seven church pantries and soup kitchens from the Second Harvest partner list, U-CAN of Lawndale). **Gaston County deep pass done: 4 → 49 entries** (the Shelter of Gaston County's 24-hour DV line 704-852-6000 at the Cloninger Center, With Friends youth shelter, Salvation Army Gastonia's shelter and cold-weather beds, Catherine's House transitional housing, and a crisis ministry in nearly every town — Gastonia, Belmont, Bessemer City, Cherryville, Mt. Holly, Dallas, McAdenville — plus Gaston County Adult & Aging Services' own intake line). **Rutherford County deep pass done: 5 → 50 entries** (Grace of God Rescue Mission — the county's only general homeless shelter, with its community meals and recovery program — Yokefellow Service Center, Chase Corner Ministries, BASICS Christian Ministries, three soup kitchens, Blue Ridge Health's Rutherford Health Center, Vaya Partners, Rutherford County Transit with its published senior/disabled free-trip rule). **Stanly County deep pass done: 5 → 44 entries** (Homes of Hope's Community Inn — the county's only emergency overnight shelter — and its family transitional housing, Esther House's verified 24/7 crisis line 704-961-7500, Stanly County Community Ministries' pantries, Community Tables and clothing vouchers, the John P. Murray free clinic with fully published eligibility, SCUSA Transit). **Yadkin County deep pass done: 5 → 50 entries** (YVEDDI's Family Violence & Sexual Assault Program with its 24/7 line 336-679-2072, Yadkin Christian Ministries, Tri-County Christian Ministry with its published ZIP-limited service area, Daymark Yadkin, Hands of Hope medical clinic, Solus Christus and The Ark shelter referrals, a five-closet clothing layer). Yadkin has no in-county homeless shelter (see `GAPS.md`). **Alexander County deep pass done: 6 → 51 entries** (Christian Crisis Center, Hiddenite Community Helpers, Stony Point Christian Ministries, the Taylorsville addiction cluster — RHA, the ARMS opioid treatment program, the county PORT team — I-CARE community action and Head Start, Greenway's free-fare Taylorsville bus). Alexander has no in-county homeless shelter; the nearest verified shelter row is Safe Harbor Rescue Mission in Hickory (see `GAPS.md`). **Wave 2 is complete: all 12 counties raised to the Forsyth standard.** **NC deepening wave 3 (Dec 10, 2026)** continues with the next 12 thinnest counties, starting with Melanie's home county: **Bertie County deep pass done: 7 → 41 entries** (Good Shepherd Food Pantry of Bertie County, Bertie County Rural Health Association FQHC sites, Roanoke Chowan Community Health Center, CADA Head Start and community services, Choanoke Public Transportation, JobLink). Bertie has no verified general homeless shelter (see `GAPS.md`). **Gates County deep pass done: 7 → 39 entries** (Gates Emergency Ministries, Gateway Community Health Centers, Garden of Hope House women's shelter in Elizabeth City, Gates County Transit, Eastern Indian Community Head Start, Gates Veteran Services). **Rockingham County deep pass done: 18 → 54 entries** (Melanie's home county — Home of Refuge Outreach seasonal shelter in Eden, Rockingham County Help for the Homeless permanent housing for disabled homeless residents, eleven more food pantries and soup kitchens, Rockingham HOPE and Cooperative Christian Ministries, Daymark and ADTS, SKAT/RCATS transit). Rockingham still has no verified year-round general homeless shelter (see `GAPS.md`). **Tyrrell County deep pass done: 6 → 26 entries** (Inner Banks Hotline — Tyrrell's own DV program, verified at last — Tyrrell County Food Pantry, Martin-Tyrrell-Washington District Health, EIC Head Start, Tyrrell County Transit). Tyrrell still has no verified general homeless shelter (see `GAPS.md`). **Swain County deep pass done: 6 → 48 entries** (Cherokee Indian Hospital Authority and Analenisgi behavioral health, EBCI Public Health & Human Services, Four Square Community Action, Swain Community Hospital, Qualla Boundary Head Start, Vecinos farmworker health). Swain has no verified in-county homeless shelter (see `GAPS.md`).
- **Virginia: 113 entries, 27 of 133 counties/cities.** **South Carolina: 157 entries, 29 of 46 counties.** **Tennessee: 153 entries, 24 of 95 counties.** **Georgia: 129 entries, 21 of 159 counties.** Those four states are partial — the next passes keep going county by county.
- **Home health (added Dec 9, 2026): 304 agency entries** — NC 199 (at least one real agency in **all 100 counties**), VA 27 (every covered county/city), SC 33 (all 29 covered counties), TN 24 (all 24 covered counties), GA 21 (all 21 covered counties). Medicare-certified agencies come from Medicare Care Compare profiles; the rest are state-licensed agencies from the NC DHSR licensed-facility list. Intake fields (Medicare rules, cost) are filled only where the source publishes them. **Plus 12 patient resources** tagged for **home health patients** (people already receiving care at home): Medicare Care Compare and 1-800-MEDICARE coverage/rights information nationally, and for each of the 5 states the official home-health complaint line and the state long-term care ombudsman.
- **By kind of help:** food 531, home health 340, shelter 159, domestic violence support 185, mental health 215, legal aid 96, jobs 102, utility help 66, addiction treatment 89, childcare 87, clothing 53, transport 48, medical 130, financial help 55, education 55, other (mostly DSS offices) 363.
- **By who it serves:** every entry carries an audience tag (children, adults, seniors, women and children, families, veterans, people with disabilities, immigrants, or everyone), derived only from what the organization itself says it serves; county/state social-services agencies are tagged "everyone". Professionals can filter by kind of help **and** who it is for.
- **Intake details:** 2,039 of the 2,574 entries carry at least one verified intake field (eligibility, what to bring, how intake works, intake hours, cost, waitlist, languages, accessibility). Where the organization does not publish a detail, the page says "Call to ask" — never a guess.
- **Domestic violence rule, applied to all 183 DV entries:** no street address, ever. Every DV entry has a real intake contact (hotline, text line, website, or public email). The three Tennessee Family Justice Centers shipped with street addresses in the research files; those addresses were stripped before merge to match the existing Guilford County Family Justice Center, which lists city + phone only.
- **One row per county:** a regional organization that serves several counties (a food bank, a crisis line) has one row per county it serves, so the county filter finds it everywhere it operates. The seed loader's duplicate key is name + phone + county.
- **County deep passes — standing rule:** a county pass is not complete with only the major organizations and main numbers anyone can find. Every pass must include the small local layer — church food pantries and clothing closets, seasonal and winter shelters, small nonprofits, mutual-aid groups — each verified from a real source, or explicitly logged in `GAPS.md` as not verified. Forsyth County is the first deep pass, Guilford County the second.

## Keeping the list fresh — the daily process

Places in this field open, close, move, and change numbers all the time, so the list is checked every day and old listings fall away:

- **One failed day:** a listing whose website does not answer is flagged, but it stays on the public list. A one-day network blip never hides a good listing.
- **Two failed days in a row:** the listing comes off the public list (status `removed`). The row is never deleted — the removal goes into the removed log with the reason and the date, so the listing can come back if the place reopens.
- **A place that reopens:** removed listings are still checked every day. If the website answers again, the listing comes back as verified and the removed log records when it was restored.
- **Disconnected phones and confirmed closures:** the checker cannot call a phone number, so those come off through a professional's report ("Report a problem" → reason "closed") and the owner removing the listing by hand from the admin page. It goes into the same removed log with the owner's reason.
- **New listings:** new places are found during research passes — new 211 entries, new food bank partners, small outfits found in community guides — and logged in the new-candidates table (`check_resources.add_candidate()` or the form on the admin page). The owner reviews each candidate and adds it to the directory if it is real. Small organizations count: church food pantries, tiny nonprofits, mutual-aid groups, community closets, and small local ministries all belong here when they can be verified from a real source.
- **Last-checked date:** every listing shows its last-checked date, and the daily check runs over the whole list (verified, flagged, and removed) every time.

## The name

"Verified Aid" was checked on the web and no exact product with this name exists as a US social-services directory. A web check is not a trademark check — that is still to be done before launch.

## Running it locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000. The database (`verifiedhelp.db`) and the starter seed are created on first use.

To load more seed data:

```bash
python3 seed.py
```

The loader only adds resources that are not already there (same name + phone), so it is safe to re-run after the seed file grows. The bigger state-by-state seed is merged into `seed_resources.json` later.

To run the daily check by hand:

```bash
python3 check_resources.py
```

## Admin login

The owner password comes from the `ADMIN_PASSWORD` environment variable, set on the host. There is no password in this repo and no demo admin login on a live site. For local testing only, set `ALLOW_DEMO_LOGINS=1` and the demo password `admin123` works. The session key comes from `SECRET_KEY`.

## Deploying (not done yet)

This repo is deploy-ready but **not deployed**. To go live:

1. Create the Turso database and set `TURSO_DATABASE_URL` + `TURSO_AUTH_TOKEN` in the Render dashboard.
2. Set `ADMIN_PASSWORD` and `SECRET_KEY` in the Render dashboard (both `sync: false` in `render.yaml`, so Render never overwrites them).
3. Deploy the `verified-aid` service from `render.yaml` (free plan).
4. To start charging: the price is set ($29/month per organization — major government agencies are custom-priced). Create a Stripe payment link and set `STRIPE_PAYMENT_LINK` in `config.py`, then redeploy. Until then the subscribe page shows the price, says setup is in progress, and organizations contact Melanie directly — see "Paid access" above.

## Tests

```bash
python3 test_app.py
python3 test_turso_path.py
```

## Files

- `app.py` — the Flask app: pages, search, browse, reports, admin, robots/sitemap.
- `config.py` — brand name, the 16 categories, the audience tags, the 50 states + DC, and the subscription settings (`SUBSCRIPTION_PRICE_LABEL` is set to "$29/month per organization"; `STRIPE_PAYMENT_LINK` stays empty until Melanie creates the Stripe link).
- `db.py` — database connection: Turso when `TURSO_DATABASE_URL` + `TURSO_AUTH_TOKEN` are set, local SQLite otherwise. Lazy — nothing connects at import time.
- `seed.py` + `seed_resources.json` — the seed loader and the seed: 8 national entries + 1,363 local resources across NC, VA, SC, TN, and GA (see "Coverage" above). `SOURCES.md` lists every source family; `GAPS.md` lists what could not be verified yet. The loader is idempotent on name + phone + county, so a regional org keeps one row per county it serves.
- `check_resources.py` — the daily checker.
- `templates/` — the pages. `base.html` carries the crisis banner on every page.
- `render.yaml` — Render service definition (free plan).
