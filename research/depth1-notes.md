# Depth I research notes — Dec 25, 2026 add-everything pass

Chunk: medical equipment lending closets outside NC/VA, crisis pet fostering/boarding, Laundry Love / laundry.
Output rows: `depth1.json` — **18 rows total**

## Counts per type
- Medical equipment loans (`medical_equipment_loans`): **7**
- Pet fostering / crisis boarding (`pet_fostering_boarding`): **6**
- Laundry (`hygiene_showers_laundry`, all Laundry Love): **5**

## Method note
Every row was verified by actually fetching the org's own page with browser.open (fetches were rate-limited early on, so pages were opened one at a time). Search snippets were used only to find candidates, never as the source of a fact in a row. Seed check first: `seed_resources.json` already had RedRover Relief grants (Urgent Care + Safe Escape), 7 pet_fostering rows (Fredericksburg SPCA, Richmond SPCA, Humane Rescue Alliance DC, STARelief CT, Asheville Humane, Alexandria AWLA, Fairfax County), medical equipment only in NC/VA (plus Mission Central PA), and no Laundry Love rows by name — none of the 18 rows below duplicate a seed name.

## Rows added, with source

### Medical equipment loans (7)
1. **FODAC (Tucker, GA)** — https://fodac.org/home/ — own homepage: "free or low-cost wheelchairs and other home medical equipment," 4900 Lewis Rd, Tucker GA 30083, (770) 491-9014. Cost written as "free or low-cost" in their own words — NOT listed as plain free. (fodac.org root hit a robot-check screen; the /home/ page fetched fine.)
2. **REquipment (statewide MA)** — Mass.gov/MassAbility page https://www.mass.gov/info-details/assistive-technology-available-inventory-and-resources — "REquipment offers Massachusetts residents no-cost… durable medical equipment… lifts, shower chairs, wheel chairs." Own site dmereuse.org was firewall-blocked to the fetcher, so the state page that runs the program is the source. No phone on that page — phone left blank (see phone-check list).
3. **Maryland Durable Medical Equipment Re-Use (Cheltenham, MD, statewide)** — Maryland Dept. of Aging, https://aging.maryland.gov/pages/DME.aspx + the program's own request form/FAQ on aging.maryland.gov — free at no cost, any age/income, 11701 Crain Highway, Cheltenham MD 20623, 240-230-8000, pickup by appointment only, no delivery, complex items need a health professional's part of the form.
4. **Spartanburg Shares (Spartanburg, SC)** — https://www.spartanburgshares.org — own homepage header: "Free Medical Loan Closet for Spartanburg County Residents," 137 South Dean Street, hours Tue 9–1 / Thu 2–6 / 1st & 3rd Sat 10–1, photo ID required, no pickup/delivery. Phone not on the fetched homepage — left blank (see phone-check list).
5. **FAAST Device Loan Program (statewide FL)** — https://faast.org/services/short-term-device-loans/ — own page: borrow 15–35 days, "This service is free!", shipping paid both ways, up to 4 devices, FL residents only, help desk 1-844-353-2278, HQ 2145 Delta Blvd Ste 200, Tallahassee FL 32303. Note: this is assistive-technology devices broadly (includes mobility), same kind of program as the VATS device-loan rows already in the seed for VA.
6. **TechOWL Lending Library (statewide PA)** — Temple University Institute on Disabilities page https://disabilities.temple.edu/node/146 (techowlpa.org itself was robot-blocked) — "Using the lending library is completely free," 5-week loans, up to 3 items, shipping covered, 1-800-204-7428, Mon–Fri 8:30–4:30, 1301 Cecil B. Moore Ave, Philadelphia PA 19122.
7. **Tennessee Technology Access Program / TTAP (statewide TN)** — https://www.tn.gov/humanservices/ds/ttap/ttap-programs.html — own state page: device loans (long/short-term) at five centers; reuse devices "provided at no charge." Phone/address from TTAP's main tn.gov page (1-833-772-8347, 710 James Robertson Pkwy, Nashville TN 37243). Cost wording kept careful: free stated only for reuse; loans say call to ask.

### Pet fostering / crisis boarding (6)
8. **Ahimsa House (statewide GA)** — https://ahimsahouse.org/about-us/what-we-do/ — own page: services anywhere in Georgia, "all services are completely free of charge," pets housed via foster homes and boarding facilities while owners reach safety from DV, 24-hour crisis line 404-452-6248.
9. **The Crate Escape Erie — Crisis Comfort (Erie County, PA)** — https://www.crateescapeerie.com/crisis-comfort — own page: free temporary boarding + fostering 30 days or less for mental-health crisis, homelessness, rehab; Erie County residents only; caseworker/organization referral required. No phone or street address on the page — both left blank (phone-check list).
10. **Humane Society of Harrisburg Area — SafeHaven (Harrisburg, PA)** — https://humanesocietyhbg.org/get-assistance/safe-haven/ — own page: free up to 30 days of board, vaccinations, food/water for dogs/cats of people staying at YWCA Greater Harrisburg or DV Services of Cumberland & Perry Counties shelters; referral via shelter hotlines 800-654-1211 / 800-852-2102; org phone (717) 564-3320, 7790 Grayson Road, Harrisburg PA 17111.
11. **Cleveland APL — Crisis Safety Net (Cuyahoga County, OH)** — https://clevelandapl.org/crisis-safety-net/ — own page: crisis foster care up to 30 days for DV, homelessness, hospitalization; must be working with a case manager; 216-377-1633. The org page does NOT state a cost, so cost is blank — a news article said free/90 days, but that conflicted with the org page (30 days), so only org-page facts were used.
12. **York County SPCA — SafePet (York, PA)** — https://ycspca.org/blog/how-animals-enter-the-care-of-the-york-county-spca/ — own page: "SafePet Program: Emergency boarding for pets of individuals fleeing domestic violence, loss of housing, or entering medical care," 3159 Susquehanna Trail N, York PA 17406, (717) 764-6109. "Free" supported by the SPCA's own annual report ("free refuge") and PA 211 (free with partner-agency referral) — both noted in the row's cost field.
13. **Operation Foster, formerly PACT for Animals (national, all 50 states)** — https://operationfoster.org — own homepage: temporary foster homes for military facing deployment and pet owners undergoing medical treatment, all 50 states. Homepage states no cost and no phone — cost and phone left blank (phone-check list). Not in seed (seed has RedRover, not PACT/Operation Foster).

### Laundry Love (5)
14. **Laundry Love South Florida — Hollywood, FL** — All Saints Episcopal Church page https://allsaintsfl.org/laundry-love-sf/ — The Laundry Spot, 1410 N. Federal Highway, Hollywood 33020, 2nd Tuesday monthly 3:00–5:30 PM. Page: volunteers fund the machines so guests wash/dry their own laundry; free detergent and socks. No phone published (email only) — phone blank.
15. **Laundry Love South Florida — Pompano Beach, FL** — same source page — The Sock Monster Laundromart, 45 S. Pompano Parkway, Pompano Beach FL 33069, 3rd Wednesday monthly 4–6 PM.
16. **Laundry Love South Florida — Oakland Park, FL** — same source page — Oasis Laundry, 3560 N. Andrews Ave, Oakland Park FL 33309, 4th Wednesday monthly 4–6 PM.
17. **Laundry Love — Delaware, OH** — First Presbyterian Church page https://delfpc.org/mission-outreach/laundry-love/ — "free laundry washing service," Super Wash, 256 S Sandusky St, Delaware OH 43015, 2nd & 4th Mondays, registration on arrival, church phone (740) 363-1205.
18. **Laundry Love — Norcross, GA** — Pleasant Hill Presbyterian Church page https://pleasanthillpc.org/mission/mission-and-outreach/ — "we offer free laundry services every month at the laundromat at 2880 Simpson Circle in Norcross, GA," quarters and detergent donated. Church phone 770-497-0233 is from the church's own site bulletins. No ZIP or set day published on the page — ZIP blank, hours say call for the next date.

## Unverified / phone-check candidates (no row added)
- **REquipment (MA)** — row added from Mass.gov, but its own site (dmereuse.org / requipmentma.org) blocked the fetcher; phone (commonly listed as 1-800-261-9841) NOT verified on a fetched page — phone-check before adding a number.
- **Spartanburg Shares (SC)** — phone (864) 504-3699 appears in directories and a church resource page but not on the fetched homepage — phone-check.
- **The Crate Escape Erie (PA)** — no phone or street address published on its Crisis Comfort page — phone-check for both.
- **Operation Foster (national)** — no phone and no cost statement on its homepage — phone-check; also confirm whether owners pay any pet expenses before ever calling it free (a news article said owners cover food/vet/transport — do not list as free).
- **Cleveland APL Crisis Safety Net** — cost not stated on the org page — phone-check if "free" can be claimed.
- **FODAC (GA)** — a one-time $25 registration fee is reported by third-party guides; FODAC's own fetched homepage only says "free or low-cost," so the row uses that wording. Phone-check the fee before stating it.
- **Laundry Love Augusta, GA** (St. Augustine's Episcopal, 1931 Walton Way, last Wednesday 3–5 PM, 706-495-0406) — only source found was a school-district resource spreadsheet, not the church's own page — phone-check / find the church page first.
- **Laundry Love Cincinnati, OH** (Westwood / Walnut Hills / Clifton, 513-815-6718) — only third-party guides found, no partner's own page fetched — phone-check.
- **Isle of Palms Fire Department Medical Loan Closet (SC)** and **Hospice & Community Care "Caring Closet" (Rock Hill, SC)** — surfaced only in a third-party list (seniorsmobility.org); their own pages were not fetched in this pass — phone-check candidates.
- **Animal Friends Pittsburgh — Emergency Boarding** and **Paws Across Pittsburgh SAFE (Tarentum, PA)** — known only from PA 211 listings in this pass; own pages not fetched — phone-check candidates.
- **VHA Helping Hands (The Villages, FL)** — a local giving map said its own page reports loans currently suspended — skipped on purpose; recheck before ever adding.

## Notable gaps
- **No lending closet verified for KY, WV, NJ, NY, CT, RI, VT, NH, ME, DE, or DC in this pass.** The pattern found: most small church/Lions closets in those states either publish no page of their own or appear only in third-party lists, which the rules don't accept. The statewide assistive-technology loan/reuse programs (the model that worked for PA, FL, TN, MD, MA) likely exist in most of those states too (every state has an AT Act program) — a follow-up pass aimed just at state AT program pages would probably fill KY/WV/NJ/NY/CT/VT/NH/ME/DE/DC quickly.
- **SC medical depth is thin** — Spartanburg Shares appears to be the only loan closet in SC publishing its own full page; the state AT program (SCATP) reuse route was only seen in third-party guides this pass.
- **Pet crisis programs are mostly PA/OH/GA here** — no verified program found this pass for FL, SC, TN, KY, NY, NJ, MD, or New England; many SPCAs run "safe haven" boarding but don't publish it on their own site (referral-only and unlisted), so they land on the phone-check list by design.
- **Laundry Love's own location finder (laundrylove.org/find-a-location) is a JavaScript store-locator** — the fetch returned no location data, so every laundry row here came from a local partner's own page instead, per the rules. States with Laundry Love chapters but no fetched partner page this pass (e.g., SC, NC-adjacent chapters, TN, KY) are still open.
