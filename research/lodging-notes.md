# Hospital Lodging — research notes (Dec 25, 2026)

Output: `research/lodging.json` — **111 rows**, all `help_types: ["hospital_lodging"]`, category `shelter`, audience `families`.

- **Ronald McDonald Houses: 68**
- **Fisher Houses: 36**
- **Independent hospitality houses: 7**

## Duplicates skipped
- **Ronald McDonald House Charities of Eastern North Carolina (Greenville, NC)** — already in `seed_resources.json`. It was the ONLY existing match found: the seed has **zero** rows with `help_types` containing `hospital_lodging`, and no Fisher House / SECU Family House / hospitality-house rows at all. ("Hospitality House of Northwest NC" in the seed is a homeless shelter in Boone, not hospital lodging — left alone.)

## How each group was verified
- **Fisher Houses (all 36):** name, street address, city, ZIP and phone taken from the Fisher House Foundation's own official house directory (assets.fisherhouse.org, "Last Updated: Sunday, September 13, 2026"), fetched in full. Cost wording ("stay free of charge") is the Foundation's own wording from fisherhouse.org/about. Source on every Fisher row: `Fisher House Foundation - https://fisherhouse.org/houses/`.
- **Ronald McDonald Houses:** each chapter's existence, city, address and phone checked against the chapter's own website (stay/FAQ/contact pages), its IRS Form 990 / GuideStar chapter profile, the hospital partner's own page, or the state 211 directory listing for that chapter. Cost is stated **only** where the chapter itself publishes it (see below); every other RMHC row says "Call to ask" for cost on purpose.
- **Independents:** each house's own site/FAQ (SECU Family House UNC "How to Stay" page, familyhousews.org, hospitalityhouseofcharlotte.org "Stay" page, Caring House's own FAQ PDF, thedoorways.org, familyhouse.org FAQ page, hosp.org "Need Housing" page).

## RMHC rows where the chapter's own published cost wording was used
- Piedmont Triad (Winston-Salem): no charge; ~$10/day suggested donation (chapter staff statement).
- Triangle — Durham, Chapel Hill, WakeMed/Raleigh: chapter FAQ says verbatim the house "does not charge families to stay," donation optional, never based on ability to donate. Durham = live 50+ miles away + hospital referral, rooms confirmed day of arrival. Chapel Hill = 35+ miles. WakeMed = 25+ miles, child inpatient at WakeMed New Bern Ave campus.
- Charlotte: chapter describes its rooms/meals as no-cost; eligibility = child under 22, live 20+ miles away, referral from the medical facility.
- Atlanta: requested contribution $20/night, families served regardless of ability to pay (chapter GuideStar profile). Row is the new Briarcliff Rd house (110 bedrooms, near Arthur M. Blank Hospital); the chapter also runs a house near the Scottish Rite campus — one row only, noted in the description.
- Greenville SC (RMHC of the Carolinas): optional $10/night contribution (Greenville News, quoting the house).
- Louisville: chapter's own stay page — "Families stay free of charge."
- Lexington (Bluegrass): chapter stay/questions pages — families never charged, no one turned away for inability to give; referral by hospital social worker/doctor; background check + photo ID for adults.
- Cincinnati & Dayton (now one chapter, Ronald McDonald House Southwest Ohio, merged early 2026): chapter GuideStar wording "little to no cost" — cost field says that, no invented rate.
- Pittsburgh: $20/night contribution requested, no one turned away (stated on Family House Pittsburgh's own RMH-partner page on familyhouse.org).
- Scranton: chapter's Form 990 — "temporary no cost housing."
- Burlington VT: house's own page — "Our services are free of charge" (page also mentions a deposit; row says call to ask about the deposit).
- Charlottesville: 211 Virginia + chapter describe it as low-cost lodging; no rate published → "call for the current nightly rate."
- All other RMHC rows: cost = "Call to ask" (chapter did not publish a rate on the page checked).

## Independent houses — published rates used
- SECU Family House at UNC Hospitals (Chapel Hill): $54/night standard room, $72/night suite (house's own How to Stay page); 50+ miles + UNC care-team referral; adults 18+ only; no walk-ins.
- SECU Family House Winston-Salem: $45/nightly fee requested, Family Assistance Fund for those who can't pay (house's own site + Wake Forest Baptist page).
- Hospitality House of Charlotte: $75/night + tax standard, $90 + tax suite (house's own Stay page — note Atrium Health's older lodging page still says $40; the house's own current page wins); medical-staff referral required; referral ≠ room, waitlist with a call by noon on arrival day.
- SECU Caring House (Durham): $45/night per Caring House's own FAQ (Duke's older patient guide says $40 — flagged here; house's own number used); Duke Cancer Institute adult outpatients + caregivers only, no children under 18, referral needed for first stay.
- The Doorways (Richmond, formerly Hospital Hospitality House of Richmond): suggested $15/night donation + $30 refundable deposit, nobody turned away for inability to pay; hospital-partner referral; live 30+ miles away; open 24/7.
- Family House Pittsburgh: room-type rates from the house's own FAQ page ($99–$150, marked effective 8/1/26 on that page); Family Assistance Program discounts; patients must be accompanied by a caregiver.
- Hospitality Homes (Boston): host-home program, no street address — published mailing address is P.O. Box 15265, Boston, MA 02215 (used as the address, explained in the description); no cost, $25/night donation suggested; 50+ miles, active treatment, background check, 30-day limit.

## Special-case rows
- **Fisher House for Families of the Fallen (Dover AFB, DE)** — NOT general hospital lodging; it serves families of fallen service members at the Dover mortuary. Eligibility/description say so plainly.
- **Ronald McDonald House at WakeMed (Raleigh)** — guest rooms inside WakeMed Children's Hospital (3000 New Bern Ave); phone (919) 350-7777 is the number the chapter's own WakeMed FAQ page gives for reaching house staff at the front desk.
- **Ronald McDonald House Philadelphia** — two houses (3925 Chestnut St and 100 E. Erie Ave), one row each, both with the chapter phone (215) 387-8406 from the chapter's Idealist/chapter profile. Chapter rule: families travel 25+ miles.
- **Fort Liberty Fisher House** — directory lists it under its Fort Bragg name/address (3120 Loop Rd, Fort Bragg, NC); row named Fort Liberty with the published address kept.

## Could NOT verify — left out on purpose (gaps for a later pass)
- **Ronald McDonald House of Washington, DC** (3727 14th St NE) — address seen in an RMHC chapter-network list, but I could not confirm the house's own phone from the chapter's page in this pass, so no row. The Falls Church (Northern Virginia) house is in.
- **Ronald McDonald House of the Palm Beaches (West Palm Beach, FL)**, **RMH of West Georgia (Columbus, GA)**, **RMH Erie (PA)**, **RMH of the Greater Hudson Valley (Valhalla, NY)**, **RMH Toledo / Northwest Ohio**, **RMH Tri-State (Paducah, KY — 240 Berger Rd seen, phone not confirmed)**, **RMH of Augusta GA phone/address** — Augusta IS included but its address/phone came from an RMHC directory PDF rather than the chapter's own page; worth a phone check.
- **Fisher House at Durham VA (NC)** and **Hampton VA (VA)** — VA announced Durham as an approved future Fisher House site in 2021, but neither house appears in the Foundation's current official directory, so neither was listed. Do not add until they appear in the fisherhouse.org directory.
- **New Hampshire** has no Ronald McDonald House and no Fisher House (families use Boston/Portland) — nothing to add.
- A few RMHC phones came from the chapter's IRS 990 / state charity registry where the chapter site was bot-blocked (e.g., rmhclt.org Charlotte returned a robot-check page; phone (704) 335-1191 is the chapter HQ number shown on its filings/listings). Worth a spot phone check before publishing.
- Hours for most houses are "Call to ask" — most chapters do not publish front-desk hours, and no live-availability wording was used anywhere.
