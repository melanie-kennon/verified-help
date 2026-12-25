# State Phone Lines — research notes (Dec 25, 2026)

Chunk: quitlines, problem-gambling helplines, peer warm lines.
Output rows: `research/lines.json` (13 rows).

## IMPORTANT FINDING — national gambling number changed
The task brief said the national row is "1-800-GAMBLER." That is **no longer NCPG's
published national number**. The page actually fetched on ncpgambling.org
(About the National Problem Gambling Helpline) says the National Problem Gambling
Helpline is **1-800-MY-RESET (1-800-697-3738)**, call/text/chat 24/7/365, and an
NCPG announcement on its own site says it adopted 1-800-MY-RESET as the new
national number (the older 1-800-522-4700 stays active). Search results also
reported that 1-800-GAMBLER routing was taken back by the Council on Compulsive
Gambling of New Jersey in 2025 — so 1-800-GAMBLER is now best treated as the
**New Jersey** line (800gambler.org), NOT verified here because that page could
not be fetched (see blocker below). The national row in lines.json therefore
uses 1-800-MY-RESET, exactly as NCPG publishes it. Flagging for Melanie/parent
to confirm before import if a different convention is wanted.

## Blocker — browser page fetches rate-limited (429)
Midway through the chunk, `browser.open` began returning 429 ("exceeded the
maximum number of requests") and was treated as a hard stop for that tool —
no retries of the failed fetches were made. Rows were only created for pages
that were **actually fetched in full** before the limit. Everything else —
even where an official search snippet looked complete (TN, MD, CT, DE) — was
held back per the rule "do not trust a search snippet for the phone or the
free claim," and is listed below as a phone-check / re-fetch candidate.

## Rows added (13) — each with the page actually fetched

### Quitlines (12)
1. 1-800-QUIT-NOW - National Quitline (US, national) — CDC —
   https://www.cdc.gov/tobacco/hcp/patient-care/quitlines-and-other-resources.html
   (CDC: quitlines are confidential and free to callers; 1-800-784-8669;
   text QUITNOW to 333888)
2. SC Tobacco Quitline (SC) — SC Department of Public Health —
   https://dph.sc.gov/health-wellness/tobacco-prevention-control/tobacco-cessation/sc-tobacco-quitline-1-800-quit-now
   (free, 24/7, all SC residents; 1-800-784-8669)
3. Georgia Tobacco Quit Line (GA) — Georgia Department of Public Health —
   https://dph.georgia.gov/readytoquit
   (FREE, 24/7 incl. holidays; its own number 1-877-270-STOP / 1-877-270-7867;
   ages 13+; text READY to 21586)
4. Quit Now Kentucky (KY) — Kentucky Cabinet for Health and Family Services —
   https://www.chfs.ky.gov/agencies/dph/dpqi/cdpb/Pages/quit.aspx
   (no cost, no referral needed, 24/7, all ages; 1-800-784-8669)
5. PA Free Quitline (PA) — Commonwealth of Pennsylvania —
   https://www.pa.gov/services/health/get-help-to-quit-smoking
   (free and confidential, coaches 24/7; 1-800-784-8669)
6. New York State Quitline (NY) — NY State Department of Health —
   https://health.ny.gov/prevention/tobacco_control/campaign/quit_smoking/quit.htm
   (free and confidential; 1-866-NY-QUITS / 1-866-697-8487; hours not on the
   fetched page, so hours = "Call to ask")
7. New Jersey Quitline (NJ) — NJ Department of Health —
   https://www.nj.gov/health/fhs/tobacco/quitting
   (residents 18+; hours Mon–Fri 8–9, Sat 8–7, Sun 9–5; 1-800-784-8669;
   the fetched page did NOT call the service itself free — only the 2 free
   weeks of patches for qualifying enrollees — so cost = "Call to ask")
8. 802Quits (VT) — 802Quits / Vermont Department of Health —
   https://802quits.org/ (free, incl. free patches/gum/lozenges;
   1-800-784-8669; hours not on fetched homepage, so "Call to ask")
9. Massachusetts Quitline (MA) — Mass.gov / MA Dept. of Public Health —
   https://www.mass.gov/info-details/about-1-800-quit-now
   (free and confidential, open 24/7; residents 13+ for coaching, 18+ for
   medicines; 1-800-784-8669. Note: NAQC calls this program the
   "Massachusetts Smokers' Helpline"; the fetched Mass.gov page calls it the
   Massachusetts Quitline, so that name was used.)
10. QuitNowRI - Rhode Island Nicotine Helpline (RI) — RI Department of Health —
    https://health.ri.gov/tobacco/quitnowri
    (free, no insurance needed, every RI resident; 1-800-784-8669;
    hours not on fetched page, so "Call to ask")
11. Maine QuitLink (ME) — Maine CDC —
    https://www.maine.gov/dhhs/mecdc/healthy-living/substance-use-and-behavioral-health/tobacco-use-prevention-and-treatment
    (free, confidential; 1-800-QUIT-NOW; hours not on fetched page, so
    "Call to ask")
12. Tobacco Free Florida - Quit Your Way (FL) — Tobacco Free Florida / FL Dept. of Health —
    https://tobaccofreeflorida.com/quityourway
    (free tools and services; Phone Quit 1-877-U-CAN-NOW / 1-877-822-6669,
    24/7 coach access; free 4-week patches/gum/lozenges if medically
    appropriate and 18+)

### Problem gambling (1)
13. National Problem Gambling Helpline (US, national) — National Council on
    Problem Gambling — https://www.ncpgambling.org/help-treatment/about-the-national-problem-gambling-helpline/
    (1-800-MY-RESET / 1-800-697-3738; call, text and chat 24/7/365;
    confidential; not a crisis line — 911/988 for crisis; translation in
    240+ languages. The fetched page says no payment or insurance info is
    required but does not use the word "free," so cost = "Call to ask" and
    the description states only what was published.)

### Peer warm lines (0 added — see candidates)
No warmline page could be fetched before the 429 stop, so no warmline rows
were created rather than building them from snippets.

## NOT verified — phone-check / re-fetch candidates

### Quitlines (fetch the state health dept / program page first)
- TN — Tennessee Tobacco QuitLine, 1-800-QUIT-NOW, tnquitline.com. An official
  tn.gov snippet described it as free with Mon–Fri 7am–10pm / Sat 9am–6pm /
  Sun 10am–4pm CT hours, but the tn.gov page fetch failed with 429 and was
  not retried. Snippet only — do not import from this note.
- MD — Maryland Tobacco Quitline, 1-800-QUIT-NOW, via
  health.maryland.gov "Smoking Stops Here" adults page. Fetch failed (429),
  not retried. Snippet only.
- CT — Connecticut Quitline, 1-800-QUIT-NOW, committoquitCT.com. Official
  CT DPH (portal.ct.gov) snippet said free, 24/7, all CT residents — page
  never fetched. Snippet only.
- DE — Delaware Quitline, 1-866-409-1858 (its own number, not 1-800-QUIT-NOW),
  via dhss.delaware.gov / HealthyDelaware.org. Snippets said free to DE
  residents — page never fetched. Snippet only.
- OH — Ohio Tobacco Quit Line. Its own site (ohio.quitlogix.org) WAS fetched,
  but the fetched text named the program and said "Free, Convenient, Safe &
  Secure" without printing a phone number or hours, so no row was made.
  Re-fetch an Ohio Dept. of Health page that prints 1-800-QUIT-NOW and hours.
- NH — QuitNow-NH (quitnownh.org) — name confirmed in NAQC-based listings
  only; state page never fetched.
- DC — DC Quitline — no official page found/fetched in this chunk.
- WV — West Virginia Tobacco Quitline — no official page found/fetched.

### Problem gambling (fetch the state council/program page first)
- NJ — Council on Compulsive Gambling of New Jersey, 1-800-GAMBLER
  (1-800-426-2537), 800gambler.org — now the NJ line, not the national one
  (see finding above). Not fetched.
- FL — Florida Council on Compulsive Gambling, 888-ADMIT-IT (888-236-4848),
  gamblinghelp.org. Multiple secondary sources agree; council page not fetched.
  Note: other secondary sources list a newer state-funded 1-833-PLAYWISE —
  the council's own page must settle which number to publish.
- SC — South Carolina Gambling Helpline, 1-877-452-5155 (DAODAS). Secondary
  sources only; state page not fetched.
- OH — Ohio Problem Gambling Helpline, 1-800-589-9966. Not fetched.
- PA — Pennsylvania Problem Gambling Helpline, 1-800-GAMBLER. Not fetched.
- NY — New York HOPEline, 1-877-8-HOPENY (1-877-846-7369). Not fetched.
- MD — Maryland Problem Gambling Helpline, 1-800-GAMBLER / mdproblemgambling.com. Not fetched.
- DE — Delaware Problem Gambling Helpline, 1-888-850-8888. Not fetched.
- WV — Problem Gamblers Help Network of West Virginia, 1-800-GAMBLER, 1800gambler.net. Not fetched.
- MA — Massachusetts Problem Gambling Helpline, 1-800-327-5050. Not fetched.
- CT — Connecticut Council on Problem Gambling, 1-888-789-7777. Not fetched.
- TN — Tennessee REDLINE / problem gambling help, 1-800-889-9789. Not fetched.
- KY — Kentucky Council on Problem Gambling, 1-800-GAMBLER. Not fetched.
- GA — Georgia Council on Problem Gambling, 404-985-6785 (secondary sources);
  Georgia has no clear state-run gambling helpline of its own — GA Lottery /
  DBHDD pages point to the Georgia Crisis and Access Line 1-800-715-4225 and
  the national helpline. Needs a decision + fetch.
- RI, VT, NH, ME, DC — no state-specific gambling helpline verified in this
  chunk; the national 1-800-MY-RESET row covers them in the meantime.

### Peer warm lines (verify on warmline.org directory and/or the operator's own page)
Already in seed for NC, VA, and parts of MD (see skipped list) — the gaps:
- GA — Georgia Peer2Peer Warmline (Georgia Mental Health Consumer Network),
  1-888-945-1414, said to be 24/7 in the NAMI warmline directory — not fetched.
- GA — CARES Warmline, 1-844-326-5400, daily 8:30am–11pm ET (NAMI directory) — not fetched.
- CT — Community Warmline (203-732-2004) and JoinRiseBe Young Adult Warm Line —
  in the NAMI directory; CT DMHAS warm-lines page not fetched.
- MA — Boston Peer Support Line 1-877-733-7563; Western Mass Peer Support Line
  1-888-407-4515; Kiva Centers Peer Support Line — NAMI directory only, not fetched.
- NH — Stepping Stone Warmline 1-888-582-0920 (NAMI directory) — not fetched.
- NJ — Peer to Peer Recovery Warmline 1-877-292-5588 (NAMI directory) — not fetched.
- KY — Participation Station Peer Warmline 1-877-840-5167, Mon–Sat 5–9pm
  (secondary listing) — not fetched.
- OH — Cuyahoga County / Thrive Peer Recovery warmline 440-886-5950 and the
  Cincinnati Warm Line 513-931-9276 (secondary listings) — not fetched.
- PA — Peer Support Warmline (Allegheny County) 1-866-661-9276 (secondary
  listing) — not fetched; PA has many county warmlines, no single statewide
  one confirmed.
- FL — No current statewide peer warmline confirmed; a secondary source said
  Florida's statewide warmline closed in 2024. MHA SETH Line (954-578-5640,
  Mon–Fri 6–10pm ET) appears in the NAMI directory — regional only, not fetched.
- SC, TN, DE, DC, WV, RI, ME, VT — no peer warmline verified in this chunk;
  check warmline.org's directory state by state on a re-run.

## Already in the seed — skipped (per brief, confirmed by grep of seed_resources.json)
- QuitlineNC (NC), Quit Now Virginia (VA)
- NC Peer Warmline, Virginia Peer-Run Warm Line (Mental Health Virginia),
  Blue Ridge Behavioral Healthcare - Peer Warm Line (VA; listed in seed as
  "Blue Ridge Peer Warm Line"), ReadyKids Teen Warmline (VA),
  Worcester County Health Department - Peer Warm Line (MD),
  Anne Arundel County Crisis Response System - Community Warmline (MD)
- NC Problem Gambling Program Helpline (More Than a Game) — seed name for the
  brief's "NC Problem Gambling Helpline" — and Virginia Problem Gambling Helpline
- Gamblers Anonymous rows: GA - Meetings and Hotline (national), GA - Greensboro,
  GA - Winston-Salem
