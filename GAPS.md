# Verified Help — Gaps

Everything below is something that could NOT be verified on 2026-12-09, or a place where coverage is thin. These are jobs for the next research pass. Nothing here was put into `seed_resources.json` as a guess.

## Address conflicts — needs a phone call to settle

- **Daymark Recovery Services, Rockingham County (Reidsville):** three different street addresses appear in sources. The SAMHSA FindTreatment.gov listing (used in the seed file) says **335 County Home Road, Reidsville, NC 27320**, phone (336) 342-8316. A Vaya Partners crisis page says **355 County Home Road**. WebMD lists **405 NC Highway 65**. All three agree on the phone number (336) 342-8316. Call Daymark to confirm the current street address before publishing directions.
- **Second Harvest Food Bank of Northwest NC:** the food bank's own site and FMCSA records say **3330 Shorefair Drive, Winston-Salem, NC 27105**. Some directories list **3655 Reed Street, Winston-Salem, NC 27107** (an older address). The seed file uses 3330 Shorefair Drive. Note also that the food bank is a warehouse that supplies pantries — it is not itself a walk-in pantry for most people.
- **NCWorks Career Center, Rockingham County:** NCWorks.gov lists phone **(336) 520-6140**; the Piedmont Triad Regional Council lists **(336) 634-5600** for the same office at 8340 NC Hwy 87, Reidsville. The seed file uses the NCWorks.gov number. Both numbers should be checked by calling.
- **Rockingham County DHHS (Social Services):** the county's own site lists the office as **411 NC Hwy 65, Reidsville, NC 27320** (mailing address P.O. Box 61, Wentworth, NC 27375). NC DHHS lists the same street address as Wentworth, NC 27375. The seed file uses Reidsville / 27320 per the county site. Either way, the phone (336) 342-1394 agrees everywhere.
- **Caswell County DSS:** NC DHHS lists **175 County Park Road, Yanceyville**. Some older directories list **175 East Church Street, Yanceyville**. Same phone (336) 694-4141 in both. The seed file uses 175 County Park Road.

## Hours not verified

- **Daymark Recovery Services, Reidsville:** no reliable current hours found. Hours are `null` in the seed file.
- **Reidsville Outreach Center:** no reliable current hours found. Hours are `null`.
- **NCWorks Career Center, Guilford County / Greensboro:** hours not confirmed from an official source in this pass. Hours are `null`.
- **Reidsville Soup Kitchen:** hours ("Daily 11:00 AM") come from a Dec 2025 community resource guide, not from the soup kitchen itself. Re-check by phone before relying on them.
- **Cooperative Christian Ministries, Eden:** sources disagree on whether the pantry is Thursday only (FindHelp, reviewed Nov 12, 2026) or Wednesday and Thursday (Cone Health guide). The seed file uses Thursday only. Call to confirm.
- **Rockingham HOPE Food Pantry:** appointment-based; no fixed public hours. That is stated in the entry, but the appointment process itself (how to book, what ID to bring) was not verified in detail.

## Counties with thin coverage

- **Caswell County:** only the county DSS office is verified so far. No verified food pantry, clothing closet, shelter, mental health, or addiction entry for Caswell yet. County Outreach Ministry in Yanceyville (225 Third Street) was mentioned in one directory but could not be verified — phone and hours unconfirmed.
- **Stokes County:** only the county DSS office is verified so far. No verified food pantry, shelter, mental health, or addiction entry for Stokes yet. Stokes County DSS runs the Crisis Intervention Program for heating/cooling emergencies, which is noted in the DSS entry.
- **Person County:** only the county DSS office is verified so far, plus the RHA mobile crisis team that covers Person County. No verified food pantry, shelter, or clothing entry for Person yet. Person County lists a "Safe Haven" domestic violence program at (336) 599-SAFE in an old (2011) county resource sheet — that number could not be verified as current and was NOT included.
- **Alamance County:** shelter and food are covered (Allied Churches, Community Services Agency), but no verified Alamance-specific mental health, addiction, domestic violence, legal aid, or jobs entry yet. Alamance DSS itself was not verified in this pass.
- **Forsyth County:** only the Second Harvest warehouse is listed. No verified Forsyth pantry, shelter, or DSS entry yet, even though Winston-Salem is the nearest big city to Eden.
- **Guilford County:** food, shelter, DSS, DV, legal aid, and jobs are covered, but no verified Guilford-specific mental health or addiction clinic entry yet (only the statewide/national crisis lines and the Vaya/RHA teams that cover the wider region).

## Categories with no verified entry yet

- **Childcare:** no verified childcare help entry for any county in scope yet. NC DHHS child care subsidy is mentioned inside the DSS entries, but there is no standalone childcare resource (for example, a Child Care Resource & Referral office) verified.
- **Clothing:** only one entry — the Salvation Army Family Store in Reidsville (a low-cost shop, not a free clothing closet). No verified free clothing closet in Eden, Greensboro, Burlington, or the smaller counties yet. Help, Inc. and the Salvation Army both mention clothing help for their own clients, but no standalone free clothing program was verified.
- **Shelter (homeless):** only two entries — Weaver House (Greensboro, adults) and Allied Churches (Burlington, men/women/families). No verified homeless shelter in Rockingham County itself yet. The Salvation Army of Rockingham County mentions emergency shelter "when available," but no bed count, intake hours, or confirmed current availability was found.
- **Utility help:** only one entry — Salvation Army Eden. The county DSS offices run LIEAP and the Crisis Intervention Program, but the current LIEAP application window, income limits, and funding status were not verified for any county in this pass.
- **Jobs:** only two NCWorks centers. No verified Rockingham-specific job training, resume, or re-entry program beyond NCWorks yet.
- **Transport:** only one entry — ADTS (Rockingham County). No verified public transit entry for Guilford (GTA / PART), Alamance (ACTA / Link Transit), Caswell, Stokes, or Person yet.

## Places mentioned but NOT verified — do not add without checking

- **Eden First Church of the Brethren food pantry** (730 Church Street, Eden) — mentioned in a community Facebook post as every-other-Thursday; no official page, phone, or hours verified.
- **Spray United Methodist Church — With Our Neighbors** (803 Morgan Road, Eden) — mentioned in the same post as 3rd Saturday monthly; not verified.
- **Draper Christian Church pantry** (1122 W Fieldcrest Road, Eden) — mentioned in the same post; phone given in a comment (336-635-8932) could not be verified.
- **Life's Blessings Soup Kitchen** (145 N Fieldcrest Road, Eden) — mentioned in the same post; not verified.
- **Calvary Baptist Church mobile market** (7860 NC Hwy 87, Reidsville) — mentioned in the same post as 2nd Saturday; not verified.
- **The Lord's Pantry, Eden** — appears in an old (2013) United Way guide; no current phone, address, or hours verified.
- **LOT 2540, Eden** — appears in an old United Way guide; no current details verified.
- **Person County Safe Haven** (domestic violence) — (336) 599-SAFE appears only in a 2011 county resource sheet. Do not publish until the number is confirmed as live.
- **Family Service of the Piedmont — High Point office** — hotline (336) 889-7273 is well documented, but it was left out of this seed because the scope was Rockingham + Guilford first; it is a real program and should be added in the next pass (hotline only, no shelter address).

## Other states

- **All 49 states besides North Carolina:** no state-level entries yet. The national lifelines (988, SAMHSA, National DV Hotline, 211, Crisis Text Line, FindTreatment.gov) cover all states, but no state-specific or county-level entries exist outside NC. That is the biggest gap overall and the main work for the next passes: one state at a time, same verification rule.

## Verification process gaps

- No phone calls were made in this pass. Every entry rests on web sources only. Before launch, the highest-priority entries (Help, Inc., Daymark, Salvation Army Eden/Reidsville, Rockingham HOPE, Cooperative Christian Ministries) should be confirmed by a live phone call.
- Hours change often, especially around holidays. Every entry with hours should be re-checked in the daily verification pass the product promises.
- The seed file uses `verified_on` / `last_checked` of 2026-12-09 for all entries. That is the date of this research pass, not a promise that each program was open that day.
