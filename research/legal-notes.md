# Legal clinics + voucher/notary passes — Dec 25, 2026

## Part 1 — Legal clinics (legal.json, 15 new rows)

All verified on the organization's own pages (fetched, not just snippets). None of the names were already in seed_resources.json.

**NC — complete for the named schools** (NCCU Law Clinics were already in the seed, so skipped):
- UNC School of Law — Military and Veterans Law Clinic (919-962-2888). UNC's own Legal Help page says most other UNC clinics take cases ONLY from referring organizations, so the veterans clinic is the honest public door; the Institute for Innovation number (919-445-0695, business/nonprofit) is in the row text.
- Duke Law — Children's Law Clinic (free, own page states it).
- Wake Forest Law — Legal Clinics (clinics phone 336-758-4949 from WFU Law Library's own clinic guide; cost stated as "call to ask" because WFU's current pages do not print the word "free" for the general clinic program).
- Campbell Law — Blanchard Community Law Clinic (works through partner agencies — intake says so plainly) and Richardson Family Education Law Clinic (free, own page states it).
- Elon Law — Humanitarian Immigration Law Clinic (free, own page states it).
- Legal Aid of North Carolina — Listen & Learn Clinics: LANC publishes these free clinics on its own site (legalaidnc.org/clinics) with topics and Zoom registration; they are online-only now (Facebook Live + Zoom), general information only, no individual advice. This is a clinic-format row the LANC office rows do not cover.

**VA** (Washington and Lee's Community Legal Practice Center and William & Mary's Puller Veterans Benefits Clinic were already in the seed, so skipped):
- UVA Women's Center Free Legal Clinic — a true scheduled clinic: 30-minute appointments, 2nd and 4th Wednesday each month, community members welcome, verified on UVA's own page.
- University of Richmond — Intellectual Property & Transactional Law Clinic (free, direct online application, waitlist noted) and Access to Justice Clinic (free; referral-only intake stated plainly).
- George Mason — M-VETS (free veterans/servicemembers clinic; phone 703-993-8214 and Arlington address from GMU's own pages).
- William & Mary — Community Law Clinic (new fall 2025; general clinics phone 757-221-3780).

**Other coverage states (spot coverage, as time allowed):**
- USC Joseph F. Rice School of Law — Pro Bono Clinic (Columbia SC). Its own page said **closed for new applicants, expects to reopen early 2027** — that is written in the row's waitlist field.
- University of Tennessee Winston College of Law — Legal Clinic (Knoxville TN, (865) 974-2331).
- Athens Access to Justice — Pop-Up Legal Clinics (Athens GA; schedule posted on its own site, Fall 2026 dates listed there).

Not added, with reasons:
- UGA / UT / USC general clinic lists beyond the rows above — only the programs with a clear public door and contact were taken.
- Duke Start-Up Ventures Clinic, Duke Civil Justice Clinic, UVA Law's in-house clinics, W&M Immigration/Tax clinics — real, but no public phone/intake could be verified on the school's own clinic pages in this pass; good candidates for a follow-up pass.
- NC Bar Foundation Wills for Heroes — event-based, dates announced per event, no standing published schedule found on the foundation's own site in this pass.

## Part 2 — Voucher pass (15 updates in legal-updates.json, kind "voucher")

Searched the whole seed for hotel/motel voucher, gas voucher, bus pass/token language (~420 rows mention "voucher" in some way; most are Section 8 Housing Choice Vouchers and were excluded).

Tagged only rows whose own text says the org **gives** the help. `add_sentence` was added only where the voucher help is buried mid-description (Children's Center of Transylvania County, Roof Above, Williamsburg DHS, Durham Early Head Start, Central Intake Roanoke, ACCORD, Project LINK).

Counted as passes: bus tokens (Roanoke Central Intake, ACCORD, Project LINK / FRED) — the text says tokens, and the notes/sentences say "tokens," not "passes."

Excluded on purpose:
- Rows that say the opposite or nothing firm: "hotel vouchers not verified published," "no motel voucher guaranteed," "does not include hotel/motel assistance" (Hampton DSS, the ForKids/Regional Housing Crisis Hotline rows, STOP rows, James City County Housing, Valley Homeless Connection, Salvation Army Staunton).
- Gas **cards** alone, with no voucher/pass wording: Robeson County Church and Community Center, Thrive Virginia (2 rows), Family Promise of Shenandoah County.
- Motel **stays** the org runs itself rather than vouchers: Family Promise of Shenandoah County, Brunswick County Homeless Coalition, Moments of Hope, Helping Hands of Franklin County ("motel for homeless (temporary)" — wording too loose to tag).
- Asheville Rides Transit — a discounted bus pass you apply to buy from the transit agency is not emergency voucher help.
- New River Community Action VA CARES — text says a general "transportation voucher" with no hotel/gas/bus specifics; left untagged.
- Duplicate seed rows (RARA appears 5 times with the same name+phone; the Roanoke bus-token text also appears under "Roanoke Homeless Assistance Team and Central Intake") get one update each by name+phone match.

## Part 3 — Notary pass (9 updates in legal-updates.json, kind "notary")

One update per library **system**, matched to a main-branch seed row, only where the system's own services/FAQ page publishes notary service **and** its cost:

- NC (5): Orange County Public Library (free, by appointment), Catawba County Library (free, Newton/Southwest/Claremont), Onslow County Public Library (free, by appointment), Ashe County Public Library / Appalachian Regional Library ($10 per principal signature, as published), Wilson County Public Library (free, limited schedule).
- VA (4): Virginia Beach Public Library (free, by appointment), Williamsburg Regional Library (free), York County Public Library (free, by appointment), Handley Regional Library System (free, limited).

Checked and skipped silently per the rules (nothing about notary on the system's own services pages, or notary mentioned with **no published cost**, so no sentence could name the cost): Charlotte Mecklenburg Library, Forsyth County Public Library (NC), Wake County Public Libraries, Suffolk Public Library (notary appears only in a 211 Virginia listing, not on the library's own page), Central Rappahannock Regional Library (notary by appointment is published, but no cost is published on its notary page), Colonial Heights Public Library (notary published on the city FAQ, no cost published), Chesterfield County Public Library (free notary at the Central/Law Library is mentioned in a Richmond Public Library law-library handout, not verified on CCPL's own page in this pass — worth a phone check).

This pass checked the major NC/VA systems and every system where a notary mention surfaced; it did not open a services page for every one of the ~300 library branch rows in the seed. Smaller NC/VA systems not checked individually are a follow-up pass, not a claim that they have no notary.

## Phone-check candidates

- USC Rice Law Pro Bono Clinic (Columbia SC) — no phone is published on its clinic page, and it was closed for new applicants with an early-2027 reopening expected. A quick call to the law school in January 2027 could confirm the reopening date and a public phone.
- Chesterfield County Public Library (VA) — free notary at Central Library is claimed in another library's handout; one call to (804) 751-2275 would confirm it for a notary update.
- NC Bar Foundation Wills for Heroes — free will clinics for first responders/veterans, dates announced per event; check for a published 2027 schedule before adding.
- Duke Law Civil Justice Clinic and UVA Law clinics (e.g., Immigration Clinic, which routes intake through Legal Aid Justice Center) — real free clinics with no public clinic phone found on the schools' own pages; a call to the law schools' main clinic offices would settle intake.
- Legal-aid clinic calendars announced only on social media (seen for several local legal aid societies and bar groups during this pass) were NOT used, per the rules — those dates need a phone check before they can become rows.
