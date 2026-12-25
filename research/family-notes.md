# Family chunk notes — Dec 25, 2026 add-everything pass

Groups: car seats, children/families of incarcerated parents, service animals, baby formula depth pass (NC/VA diaper rows).

**Method note:** `browser.open` was rate-limited (429) for this whole run, so pages could not be fetched directly. Every fact below was verified from the search-indexed text of the organization's own page (or the official state/locator page named), crawled within the last few days in almost all cases. No facts were taken from snippets of unrelated third-party roundups; where a detail rests on a weaker source, that is flagged on the row below. Nothing already in `seed_resources.json` was re-added (the seed had **zero** rows for car_seat_help, incarcerated_families, and service_animal_help).

**Counts:** 34 new rows — car seats 17, incarcerated families 8, service animals 9. Formula updates: 10 (separate file).

---

## 1. Car seats (17 rows, help_types ["car_seat_help"])

One state-program row per coverage state where a state page publishes a program. NC and VA are the deepest (distribution programs); most other states publish fitting-station/check programs, and the row says plainly which it is.

| Row | Source |
|---|---|
| Buckle Up NC — Permanent Car Seat Checking Stations (NC) | buckleupnc.org/program/permanent-checking-stations/ — hundreds of PCS locations in nearly all 100 counties; certified technicians; checks free (per NC DOT / program pages) |
| Virginia Department of Health — Safety Seat Program (VA) | vdh.virginia.gov LISSDEP flyer (Dec 2024) — statewide, free for eligible families, phone 1-800-732-8333, eligibility (VA resident, child ≤7 or last trimester, WIC/SNAP/Medicaid/TANF/FAMIS income-eligible, training required) |
| Safe Kids South Carolina (SC) | dph.sc.gov Safe Kids SC page — DPH is lead agency, distributes car seats to coalitions/partners, inspection stations free (appointment at many) |
| Georgia Child Occupant Safety Project — Mini-Grant (GA) | dph.georgia.gov COSP page + DPH press release — seats in 143 counties via local partners; phone 404-463-1487 from DPH release |
| Florida CPS Fitting Stations — FDOT/OPRC (FL) | techtransfer.ce.ufl.edu (UF, for FDOT) fitting-stations page — FDOT funds seats distributed by certified technicians to caregivers in need; locator page tells families to contact a station about free/reduced-cost seats |
| Tennessee CPS Fitting Stations — THSO (TN) | tn.gov THSO release + Tennessee Child Passenger Safety Center (Meharry) brochure — statewide fitting stations via tntrafficsafety.org/cps; center phone 855-425-1137 |
| Kentucky Child Passenger Safety Program (KY) | kentuckyhighwaysafety.com CPS page (KY Office of Highway Safety, 502-564-1438) — free checkup events; technician referrals via Norton Children's |
| Ohio Buckles Buckeyes (OH) | Ohio Department of Health program as published on county health dept pages (Fairfield County page used) — seats for WIC-income-guideline families in all 88 counties, education session required; some county sites ask a small donation/fee, so cost says call your county site |
| Pennsylvania TIPP Car Seat Loan Programs (PA) | pakidstravelsafe.org (PA Traffic Injury Prevention Project, PennDOT contract) — loan programs funded by child-restraint fines, 200+ fitting stations, 1-800-CAR-BELT = 1-800-227-2358 |
| New York CPS Program — GTSC (NY) | trafficsafety.ny.gov — free inspections at permanent fitting stations/check events; local education & distribution programs for low-income families; coordinator phone 518-474-2279, 6 Empire State Plaza Rm 410B, Albany 12228 |
| Maryland Kids in Safety Seats (MD) | health.maryland.gov (MDH) — low-cost car seat program, sliding fee scale by household size/income (Garrett County KISS brochure), free in-person/virtual checks, helpline 800-370-7328 weekdays 8:30–5 |
| Delaware Fitting Stations — OHS (DE) | ohs.delaware.gov/child-passenger-safety/ — free car seat checks open to the public, appointment via OHS |
| Project Safe-Child (DC) | ddot.dc.gov/freecarseat — free seat voucher program for DC residents with government ID, free boosters (age 4+, 30 lbs+), installations/inspections at DMV/MPD sites; DDOT HQ 250 M St SE; DMV site contact 202-729-7028 |
| Massachusetts CPS Education and Assistance Program (MA) | mass.gov (Office of Grants and Research) FFY2026 solicitation — free seats to low-income families **through local agencies**; the program states it does not provide seats directly to individuals, and the row says so |
| Be Seat Smart (VT) | Vermont Dept. of Health program; VT Legislature data brief (Feb–Mar 2024) — free seats/boosters for low-income Vermonters as funding allows, assistance stations statewide, contact 802-363-0091, beseatsmart.org |
| Be Seat Smart NH (NH) | NH EMSC / CHaD Injury Prevention Center page — Be Seat Smart NH is coordinated through Children's Hospital at Dartmouth; published as information/check help only (no seat distribution published), cost "call to ask" |
| Maine Car Seat Distribution (ME) | maine.gov Bureau of Highway Safety distribution page — income-eligible (eWIC / MaineCare / TANF / SNAP letter + Maine residency proof), appointment only, may be a waiting list; Bureau phone 207-626-3840 |

**Car seat gaps (no row, honestly thin):**
- **NJ** — the NJ Division of Highway Traffic Safety publishes car seat *checks* only in what could be verified; no state distribution/loan program page verified. Gap.
- **WV** — WV Governor's Highway Safety Program CPS work was only mentioned on secondary pages; no state program page verified. Gap / phone-check candidate.
- **CT** — no state CPS program page verified in this pass. Gap.
- **RI** — no state CPS program page verified in this pass. Gap.
- Safe Kids coalition rows beyond SC were not added separately — the state rows above already route families to the coalition/fitting-station finders (BuckleUpNC finder includes Safe Kids coalitions; SC row is the Safe Kids state lead). Adding individual coalition rows without their own published program pages would have duplicated the state rows.

## 2. Incarcerated families (8 rows, help_types ["incarcerated_families"])

Supply is honestly thin — these are the named, published programs that checked out.

| Row | Source |
|---|---|
| Families Doing Time — Center for Community Transitions (Charlotte, NC) | centerforcommunitytransitions.org — EKWIP school-based support groups for kids with incarcerated parents, caregiver support, case management, family support groups/events; 5825 Old Concord Rd, Charlotte 28213 (org's own newsletter). No current phone verified on the org's site — phone left blank rather than using an old tax-filing number |
| Our Children's Place of Coastal Horizons (NC, statewide) | coastalhorizons.org Our Children's Place page — statewide, serves all NC counties, Parent Days, MATCH transportation help; program phone 919-904-4286 (org's own program materials), Coastal Horizons 910-343-0145, 615 Shipyard Blvd, Wilmington 28412 |
| Assisting Families of Inmates (Richmond, VA) | afoi.org — video visitation (home + 10 visitor centers), low-cost prison bus transportation, free DJJ juvenile transportation, Milk & Cookies (MAC) school program, family support groups; 220 Hull St Ste 100, Richmond 23224; 804-643-2401 (also on VA DOC's visitor-center list) |
| Prison Fellowship — First Chance Network (national, is_national=1) | prisonfellowship.org — First Chance Network links families to churches/nonprofit partners (mentoring, events, caregiver support, referrals); focus cities include Baltimore (in coverage). **Angel Tree is Christmas-seasonal and was left OUT on purpose, per Melanie's seasonal rule** — the row's description says so and covers only the year-round network/family work. No phone published on the pages checked, so phone is blank |
| Foreverfamily (Atlanta, GA) | Org profile (Idealist, org-submitted) + foreverfam.org — after-school program, summer camp, Family Visitation Program prison trips (GA women's prisons + men's transitional center, three Saturdays a month), DeKalb/Fulton; 404-825-2191 and 352 University Ave SW Ste W-104, Atlanta 30310 from the org's Benevity listing. *Weaker sourcing than the others — details rest on the org's own submitted profiles, not a fetched program page* |
| Hour Children (NY) | hourchildren.org prison-based family services page — Bedford Hills/Taconic nursery (mothers live with infants up to 18 months), children's visiting transportation statewide, playrooms, parenting education/advocacy; phone/address (718-433-4274, 36-11 12th St, Long Island City 11106) from the National Resource Center on Children & Families of the Incarcerated directory |
| Amachi Pittsburgh (PA) | amachipgh.org + PA 211 listing — mentoring ≥4 hrs/month for ≥1 year for Allegheny County kids with an incarcerated parent/close relative; Amachi Ambassadors for ages 14–18; 1830 Forbes Ave Fl 2, Pittsburgh 15219; 412-281-1288 |
| ScholarCHIPS (Washington, DC) | scholarchipsfund.org — scholarships, mentoring, mental health supports for students with an incarcerated parent/caregiver; GPA 2.0+, graduating seniors/college students; serves DC/MD/VA (Rutgers NRCCFI directory); PO Box 56404, Washington DC 20040. Its own site says 2026 scholarship funding can't be guaranteed — the row says that plainly |

**Phone-check candidates / not added:**
- **NH Family Connections Center** (NH Dept. of Corrections) — real and long-running (parenting classes, recorded books, video visits, family days in NH state prisons), but current contact details could not be verified from a current DOC page in this pass (DOC sources found were old annual reports). Phone-check candidate.
- **Girl Scouts Beyond Bars, Osborne Association (NY), POPS the Club, We Got Us Now, DC Project Connect** — named in directories but not verified on their own current program pages in this pass. Not added.
- Most other coverage states (SC, FL, TN, KY, OH, NJ, DE, WV, MA, VT, ME, CT, RI) had **no named, published children-of-incarcerated-parents program** that verified — real gap, not stretched.

## 3. Service animals (9 rows, help_types ["service_animal_help"])

All are Assistance Dogs International member/accredited programs (ADI named in each org's own materials) verified on the org's own site. Every row states the wait plainly.

| Row | Wait (as published) | Cost (as published) |
|---|---|---|
| paws4people (Wilmington, NC) | **No waiting list** — rolling applications; reply in 6–8 weeks on next step (org FAQ) | Call to ask — costs explained during the application process. Phone 1-888-762-7297 (1-888-762-PAWS), mailing 1121C-324 Military Cutoff Rd, Wilmington 28405 |
| Saint Francis Service Dogs (Roanoke, VA) | Waitlist capped at 20 and **at capacity — applications temporarily closed, expected to reopen spring 2027** (org's How to Apply page) | Application fee exists; amounts are in the org's application packet — cost says call to ask. 540-342-3647, 8232 Enon Dr, Roanoke 24019, Mon–Fri 9–5 |
| Service Dogs of Virginia (Charlottesville, VA) | Waitlist **about 2–3 years; applications currently closed**, hoping to reopen January 2028 (org's How to Apply page) | Part 1 free; Part 2 $100 non-refundable fee. VA residents only. No phone verified — blank |
| The Seeing Eye (Morristown, NJ) | Wait depends on the right dog match — "call to ask" (org FAQ) | **$150 first dog / $50 successor / $1 veterans**, includes dog, training, room & board, round-trip travel, lifetime follow-up; nobody denied for lack of funds. 973-539-4425 |
| Guiding Eyes for the Blind (Yorktown Heights, NY) | Varies — "call to ask" (org apply page) | **Free**; graduates pay ~$80–$100/mo food/supplies; **$600/year vet-care stipend** (org apply page — this is also a service-animal vet-care help fact). 888-987-2188, 611 Granite Springs Rd 10598 |
| Guide Dog Foundation (Smithtown, NY) | **Average 9–18 months after acceptance** (org application page) | **Free**, incl. travel, lodging, training, lifetime aftercare. 631-930-9070. (Sister program America's VetDogs noted in the description) |
| Fidelco Guide Dog Foundation (Bloomfield, CT) | Long wait — "call to ask"; each dog takes ~2 years to breed/train/place (org site) | **Free**, incl. yearly follow-up visits and 24/7 hotline. 860-243-5200 (admissions 860-243-4044 opt. 2), 103 Vision Way, Bloomfield 06002 |
| NEADS (Princeton, MA) | **Average 1–4 years** after application/interview/acceptance; applications open program-by-program (org apply page) | Clients asked to raise **$12,000** (org's current application-process page; an older FAQ figure of $8,000 also appears on the site — the newer page was used); **veterans: no charge, no fundraising requirement**. 978-422-9064, PO Box 1100, Princeton 01541 |
| Dogs Inc, formerly Southeastern Guide Dogs (Palmetto, FL) | **Average 6–12 months** application to match (org guide dog page) | **Free** — and for guide dogs, premium food, **annual veterinary care and monthly flea/tick preventatives are free too**, plus financial help for unexpected vet costs (org page — also a vet-care help fact). 941-729-5665, 4210 77th St E, Palmetto 34221 |

**Service-animal vet-care help:** no standalone vet-care program verified on its own site in this pass; the published help found is built into two rows above — Guiding Eyes' $600/year vet stipend and Dogs Inc's free annual vet care + unexpected-vet-cost help. Fidelco's free follow-up/24-7 support is also in its row.
**Not added:** Canine Companions and other national ADI members with no campus in a coverage state (the brief asked for coverage-state placements); ECAD (CT) and other smaller programs were not verified on their own pages in this pass.

## 4. Formula updates (10, in formula-updates.json)

Checked the NC/VA seed rows with help_types containing diapers_baby_supplies (58 rows). Only rows whose **own site** publishes formula help got an update. All 10 match_name + match_phone pairs were checked against the seed and match exactly.

| Seed row matched | What its own site publishes |
|---|---|
| Diaper Bank of North Carolina — Greater Triad Branch; Diaper Help (Caswell); Diaper Help (Yadkin); Diaper Help (Vance); Lower Cape Fear Branch; Greater Charlotte Branch (6 rows) | ncdiaperbank.org programs page has a **Formula** section: "We fill the formula gap. WIC only supplements the monthly supply of formula…" — DBNC distributes infant formula through its partners |
| Babies Need Bottoms — Diaper Bank; Babies Need Bottoms — Diaper Bank (serves McDowell County) (2 rows) | babiesneedbottoms.org — distributes canisters of infant formula when available and runs Emergency Diaper and Formula Assistance through partners |
| Huddle Up Moms — Support Shop and Diaper Bank (Roanoke, VA) | huddleupmoms.org Support Shop page — "Clothing, Baby Items, Formula, etc. Requests for other items are welcomed… donation-based, NOT guaranteed, depends on current inventory" — the sentence says exactly that |
| Rockingham Pregnancy Care Center — Material Resources and Pregnancy Help (Eden, NC) | rpccares.com — "Through our Learn to Earn program, you can earn points toward diapers, formula, and baby clothing… material resources… through their first birthday" |

**Checked, no formula published on the org's own site — skipped silently (no update):** Pampered Pantry / Iredell County Partnership for Young Children (own guidelines list diapers/pull-ups and wipes only); Commonwealth Catholic Charities baby/diaper closets (cccofva.org lists diapers and baby clothes, no formula); Children's Council of Watauga County (own Family Toolbox page lists diapers/wipes only; formula appears on its site only as a donation wish-list item, and a university resource page — not the org publishing formula help); Donor Diapers, Charlottesville (formula mention found only on a UVA HR handout, not Donor Diapers' own site); Salem Pregnancy Care Center (formula appears only in a third-party company profile, not verified on spcclife.org in this pass — phone-check candidate if Melanie wants it chased). The remaining NC/VA diaper rows are general food/clothing/utility programs whose own pages do not publish formula help.

## Unverified / left out on purpose
- **Angel Tree (Prison Fellowship)** — Christmas-seasonal; left out per Melanie's rule that seasonal help is added in its season. Noted here and in the Prison Fellowship row.
- Anything that could not be tied to the org's own published page (or the official state/locator page named in the brief) was left out and is listed above as a gap or phone-check candidate rather than stretched into a row.
