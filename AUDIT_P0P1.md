# Verified Aid P0/P1 audit — speed, search, trust, sales

Static audit of this worktree (app.py, db.py, config.py,
help_types.py search rules, INDEPTH.md, templates, static/app.js,
render.yaml, check_resources.py header/logic), 2026-12-10.
Existing app code was read, not executed, so there are no invented
timings below; the one timing given is for the new pure module.
Line numbers are this worktree's.

Blunt summary: the product idea and honesty rules are ahead of
free directories. The things that will lose a paying professional
are not missing features — they are (1) unbounded pages, (2) a few
public claims the code cannot back, (3) search that keeps junk,
and (4) an onboarding dead end with no contact address. Fix those
before adding anything new. "Outdoing free sites by a mile" is not
a claim to print; a dated coverage/freshness table a buyer can
check is worth more.

## P0 — do these first

### 1. Public claims the code cannot back (trust, sales)
- `templates/landing.html:6` "for every county and city, in every
  state" vs the real NC/VA-first coverage, and
  `_location_fields.html:15` offering six states. Replace with
  live counts (preview already computes them, `app.py:1432-1445`)
  and name the deep states. A hospital buyer who finds their
  county thin after that sentence will not renew.
- "Checked again every day / a place that closes or stops
  answering comes off the list / never sent to a place that is no
  longer good" (`landing.html:6,10`, `subscribe.html:13`,
  `preview.html:10,50`, `how_it_works.html:5,9`). The checker
  only HEAD/GETs a website; a listing with no website is
  **marked checked on the date anyway**
  (`check_resources.py:20-24`, applied ~:456-458), phones are
  never dialed, and removal needs two failed days. Two fixes,
  both needed: (a) stop stamping `last_checked` when nothing was
  checked — add/keep a separate "no website to check" state, or
  stale badges (`_resource_card.html` >90 days) can never fire
  for exactly the listings most likely to be dead; (b) copy:
  "websites re-checked daily; a site that fails two days running
  comes off; phone-only listings show when they were last
  verified and say call first." That sentence is a selling point;
  the current one is a refund argument.
- `preview.html:49` "the nearest real options" contradicts the
  no-coordinates rule everywhere else (INDEPTH.md, `app.py:1165`).
  Say "linked counties' real options".
- `preview.html:40,48` / `subscribe.html:11` "the detail on every
  listing / full intake details" vs "Call to ask" by design.
  Keep subscribe's honest second sentence, drop "full/every".
- `how_it_works.html:13` "Each listing shows its trust record:
  website-checked or phone-checked, when, and the source" —
  `resource.html:35-38` shows each only if present, and
  `check_method` may be blank. Say "when recorded", as INDEPTH.md
  already does.

### 2. Unbounded pages (speed, mobile, cost)
28 `SELECT *` in app.py; the only LIMITs are admin logs
(:2288, :2303, :2495, :2498). At 15,669 listings:
- `/search` with no filters reads, filters, and renders the whole
  directory as full cards (`app.py:1547-1600`, `search.html:22-26`;
  card template alone is 2,856 bytes before data). Same shape:
  `/browse/<state>` = state + all national (:1678-1687),
  `/admin` = every resource plus reports/candidates
  (:2280-2314, `admin.html:134-160`), `/admin/data-quality` =
  every local row (:2462-2470), home = all national cards +
  every county (:1357-1373), Right Now renders every group
  including closed (:1860-1884).
- Quick win, no schema change: paginate after ranking
  (`?page=`, 25 search / 50 browse, keep total count and all
  query args in page links), cap Right Now groups with "show all
  N" per group, make admin listings a searched/paged table
  (pending accounts and reports first — that is the daily job),
  and require a place or a topic on `/search` instead of "All
  listings". Do not paginate cheat sheets/handouts.
- Next: narrow in SQL before Python. Help type is currently
  post-filtered in Python on every row (`app.py:543-546`); stored
  codes allow `(','||COALESCE(help_types,'')||',') LIKE ?` with
  `%,code,%` (keep the Python derivation only for blank rows).
  Audience likewise (:1551-1558, and it calls `audience_list(r)`
  twice per row). Select card columns, not `*`, on list pages.

### 3. The Turso row wrapper is a hidden tax (speed)
`db.py:56-63`: every `row["name"]` does `self._columns.index(key)`
— a linear scan of ~45 columns, thousands of rows, dozens of
accesses per card, plus `_Cursor._wrap` rebuilding the column
tuple per row (:87-91). Exact fix: build
`{name: i for i, name in enumerate(columns)}` once per cursor,
share it across rows, look up in the dict. Small, testable,
probably the cheapest real speedup in the repo. Related:
`current_professional()` hits the DB in the decorator, again in
some views, again in the context processor (`app.py:453, 1215,
1759`) — cache the row on `g` for the request. A new Turso
connection is opened per request (`app.py:166-188`); measure
before pooling, but do measure. `init_db()` DDL + PRAGMAs run on
the first request of every process (:197-410), which is also the
cold-start request.

### 4. Hosting is the speed ceiling (speed, sales)
`render.yaml`: free plan, gunicorn defaults (one sync worker),
`--timeout 120`. One slow `/search` or admin page blocks every
other customer; free instances sleep. A $15/mo professional tool
used at 2am cannot sleep. Quick win: paid instance,
`--workers 2 --threads 4` (check Turso client thread behaviour
first — the fork warning at `app.py:171-177` is real; threads
after fork, never a connection made at import), a `/healthz`
that does not touch the directory, and gzip (no compression or
`Cache-Control` anywhere in app.py). Bootstrap CSS is a
render-blocking third-party request with no SRI
(`base.html:10`); self-host it or drop it — the site's own JS is
1,068 bytes and the layout is simple. Self-hosting also removes a
third party seeing every professional's IP.

### 5. Search quality (this piece + exact integration)
Current faults, all in `app.py:1071-1142, 1565-1596` and
`help_types.py:1171-1286`:
- Substring scoring: "rent" matches *current/parent*, "car"
  matches *care*, "men" matches *women/mental*; any score > 0
  keeps the row (:1575-1581), so one common word floods results.
- Stop words delete the meaning: `no, not, off, out` (:1071-1081)
  turns "no heat", "lights cut off", "no ID" into mush; `24/7`
  tokenises to `24`, `7`.
- Regex synonyms broaden: "food stamps" also matches pantries
  (`\bfood\b`), "domestic violence shelter" also matches general
  shelter (`\bshelter\b`), "gas voucher"/"gas bill" cross doors.
- Non-ZIP ties sort national first (:1589-1593) — a local search
  should not lead with a national line on a tie.
- `sort=last_checked` uses `reverse=True` on the whole tuple, so
  name order is backwards too (:711-714). County/city LIKE does
  not escape user `%`/`_` (:1524-1530). `q` is unbounded.
  A ZIP typed in the text box is not recognised as a place.

`search_quality.py` (new, pure stdlib) fixes the query side:
195 phrases + 179 specific words -> `config.HELP_TYPES` codes,
longest phrase consumes its words, intents
(tonight/open_now/24_7/same_day/winter/after_hours), conservative
typos (5+ letters, same first letter, distance 1, or 2 at 7+
letters, unique closest only), `did_you_mean`, ZIP extraction.
Measured ~0.7 ms/call on a typo query. Interface:
`expand_query(q) -> {tokens, codes, intents, suggestion,
corrections, phrases, zip, original}` where `tokens` are only
residual name/place words.

Exact integration for the parent:
1. `x = expand_query(q)`; `help_codes = x["codes"] or
   htmod.search_help_types(q)` — fallback, **never union**, or
   the broadening returns. `tokens = x["tokens"]`.
2. If `x["zip"]` and no `zip=` arg, treat it as the ZIP place.
3. When codes are present, keep a row only on a code match or a
   name/place token match; description substring may rank, not
   admit. Match tokens on word boundaries (or tokenised fields),
   not `in`.
4. Intents rank and offer, never hide: tonight/24_7/open_now
   boost 24/7 then open then unknown (unknown stays, labelled
   call); winter boosts winter/warming and shows the season
   label. Show chips: "Showing: Power Bill Help · tonight" with
   an X to clear, and "Did you mean *shelter eden*?" as a link.
5. Zero results must do work (`search.html:28` currently says
   try wider / 211): name what was understood, offer the same
   topic in linked counties, the county gap if there is one,
   Right Now, and 211. That page is where free sites are useless
   and this one can be visibly better.

### 6. Onboarding dead end (onboarding, sales)
- "Tell Melanie" / "contact Melanie" (`subscription_inactive.html:12`,
  `_pricing.html:26-28`) with **no contact address anywhere**.
  Add one monitored address in the footer and on pricing,
  signup-thanks, and inactive pages. Same for major-government
  pricing — currently unbuyable.
- No email either direction: signup (`app.py:2162-2195`) notifies
  nobody, approval/paid (:2394-2440) notify nobody,
  `signup_thanks.html:5` says "check back later". Until mail
  exists, say the real expected wait and what to do next, and
  give admin a pending-count badge. Mail is P1, the copy is P0.
- Order of operations is muddled: subscribe page says pay then
  request (:19-27), inactive page implies request then pay.
  Pick one (request first, pay on approval — nobody should pay
  for an account that may be refused) and say it in three steps
  everywhere, including what happens if refused and how to
  cancel/refund. There are no terms, cancellation, or refund
  words at all; organisations cannot buy without them.
- Signup validation: `"@" in work_email`, 8-char password, no
  length caps, no honeypot/throttle, and "that email already has
  a request" enumerates accounts (:2173-2190). Correction form
  already shows the honeypot pattern (:2123-2150). Cap fields,
  real email shape, honeypot + per-IP throttle, neutral message.
  Preserve typed fields on error (templates re-render blank).
- First login: no "start here". One dismissible panel — set your
  county/ZIP, try Right Now, print a cheat sheet, save a search —
  plus remembering the last place in the session so a deputy does
  not retype the ZIP all shift.

### 7. Security quick wins
Already good: DV address rule in one place (`app.py:116-129`),
parameterised SQL, CSP/headers (:1307-1325), SameSite, Origin
refusal, login throttle, owner-only CSV, no client data.
- No `Cache-Control`: a paid directory on a shared work computer
  should send `private, no-store` on authenticated pages (and
  public preview/pricing may cache briefly). Highest-value header
  still missing. Add `Permissions-Policy` and HSTS
  `includeSubDomains` when the domain is settled.
- `COOKIE_SECURE` is opt-in and not in render.yaml (:92-97);
  default it on when not local, or set it in the dashboard and
  record that it was done. Fallback secret key in code (:85-87):
  refuse to boot in production without `SECRET_KEY` rather than
  signing sessions with a published string. `PERMANENT_SESSION_
  LIFETIME` is set but `session.permanent` never is, so the
  7 days is fiction — decide and test.
- Login throttle is in-memory per process and keyed on
  `request.remote_addr` (:1327-1339): behind Render's proxy and
  with >1 worker it is weaker than it looks. Use ProxyFix with a
  known hop count, and move counters to the DB when workers > 1.
- Logout and language are GET (:2227, :1341); CSRF is Origin-only
  and a POST with no Origin passes (:1292-1304). INDEPTH.md
  already defers tokens; at minimum make logout POST.
- Listing websites are rendered as hrefs unchecked
  (`_resource_card.html`, `resource.html:20`): allow only
  http/https at render or ingest (`javascript:` in seed data
  should be impossible, not just unlikely).
- CSV export (:2517-2551): prefix cells starting `= + - @` to
  stop spreadsheet formula injection. Report reason is unbounded
  and unwhitelisted, and a removed listing can still be reported
  (:1771-1796). Saved searches are uncapped in count and `q` can
  carry whatever was typed despite the warning (:2064-2084) —
  cap count/length. Admin is one shared password, no second
  factor (:2246-2265); accept for now, but it guards paid flags
  and CSV, so it belongs on the P1 list in writing.
- `app.run(debug=True)` (:2640-2645) is local-only, but gate it on
  an env var so a copied start command cannot ship the debugger.

## P1 — next, in order

### Sales proof a buyer can verify (no hype, no fake social proof)
- Preview (`app.py:1419-1486`) runs ~13 queries including 8 sample
  lookups per visit and is the page most likely to be shared:
  cache counts 10-15 minutes (INDEPTH.md defers counts caching
  for trust; a labelled "counted HH:MM" cache keeps the trust
  and survives being linked), one query for samples.
- Add, all derived and dated: listings by county for NC/VA (the
  buyer checks *their* county), % with published hours / intake /
  barriers / last intake, freshness distribution **after** the
  no-website stamp fix, last daily-check date and flagged/removed
  counts from `resource_checks`, and a plain "what is not here
  yet" list. Honest gaps are the differentiator; free sites hide
  them.
- Show one real task end to end with sample listings (2am, ZIP,
  first call, backup, handout) instead of eight unrelated cards.
- Procurement pack: one page — no client data, DV rule, security
  headers, hosting, cancellation, invoice/PO/W-9 route, who
  answers email. Price is clear (`_pricing.html`); add what a
  seat is, that seats are named, and an annual option only if
  Melanie wants one. No testimonials, logos, or "trusted by"
  until they are real and permitted.
- Comparison copy, if any, must be checkable and dated ("we show
  last intake and barrier rules where published; check any
  directory you use now") — never named-competitor claims nobody
  re-verified this month.

### Mobile and accessibility
- Nav wraps up to eight links plus a greeting (`base.html:41-62`)
  before any content, on every phone screen. Collapse to
  Right Now / Situations / Search / Saved + a `<details>` "More"
  (no JS needed). Crisis banner is right; keep it.
- Cards print full descriptions (`_resource_card.html`); clamp to
  ~3 lines in lists, full text on the listing. Phone number
  should be the biggest tap target on the card, and
  after-hours/referral numbers should be `tel:` too
  (`_compact_card.html:16-17` does one, not the other;
  `resource.html:29,62` neither).
- Heading order: cards are `<h5>` under an `<h1>`
  (`_resource_card.html:3`, `_sample_card.html:9`) — use h2/h3 as
  `_compact_card.html:6` does. No `aria-current`, form errors are
  flashes not tied to fields, no `autocomplete` anywhere
  (name/email/organization/current-password/new-password),
  search ZIP lacks `inputmode="numeric"` (`index.html:62`, the
  other ZIP boxes have it), admin tables have no responsive
  wrapper and placeholder-only labels (`admin.html:205-213`),
  long website URLs overflow (`resource.html:20`).
- `static/app.js`: single-key `r` shortcut fires outside inputs
  (WCAG 2.1.4; also surprises screen-reader users) — require a
  modifier or drop it, keep `/`. Copy button sets "Copied" even
  if the clipboard promise rejects, with no live region.
- Spanish chrome sets `<html lang="es">` while nearly all content
  is English (`base.html:2,66`) — screen readers will mispronounce
  listings. Either mark the English main `lang="en"` or finish
  the chrome; do not machine-translate data (INDEPTH.md is right).
- Check badge/muted contrast (`bg-success`, `bg-primary`,
  `text-muted` on #f4f7fb) with a real checker; not measured here.

### Admin and data quality
- Admin home should be a work queue, not the directory: pending
  accounts (age in hours), unhandled reports, flagged listings,
  corrections, last check result, then search-to-a-listing.
  Reject deletes an account with no confirm and no record beyond
  the audit line (:2405-2412); remove/restore/paid likewise have
  no confirm. Add confirms and keep rejected emails hashed or
  logged so a re-request is recognisable.
- Data-quality page loads every row to count (:2455-2502): do it
  in SQL `GROUP BY state, county` with SUM(CASE...), keeping the
  Python hours-parse only for the unreadable count, or cache it
  nightly. Sort counties by missing-hours % so it is a work list,
  and link each count to the listings behind it.
- No way to edit a listing in admin — only remove/restore. Every
  correction therefore waits on a data patch. A narrow, audited
  edit for phone/hours/status (never a DV address field at all)
  is the highest-value admin feature.
- Duplicate detection (same phone + county, same name + ZIP) as a
  report, not an auto-merge. Freshness queue: phone-only listings
  oldest first, since the daily checker cannot see them.

### Product depth that free sites do not have
- Remembered place + "my counties"; saved searches already exist.
- "What changed in my county this week" from checks/removed log —
  retention, and proof the subscription is alive.
- Call script per listing (the published intake fields as
  questions, "call to ask" items first) — cheap, from data held.
- Print: cheat sheet is strong; add a one-page wallet card of
  24/7 numbers per county. Keep dates printed.
- Search logging only as aggregate, no query text tied to an
  account, or not at all: query text can contain a person's
  situation. If zero-result topics are counted, count codes only.

## Deferred, with reasons
- Distance/nearest, PWA/offline, professional CSV, full Spanish
  data, live beds/funds, closed-loop referrals, client records:
  INDEPTH.md's reasons stand. Census adjacency is still the clean
  distance step; shared-ZIP linking (`app.py:726-779`) also does a
  `service_zips LIKE '%zip%'` scan per home ZIP, so adjacency
  would be a speed fix too.
- Normalised help-type/audience tables and FTS5: right long-term,
  but Turso/SQLite parity and the delta loader make it its own
  migration with its own tests. SQL `LIKE` narrowing + pagination
  first; measure; then decide.
- CSRF tokens on every form, admin 2FA, email notifications,
  Stripe webhooks (paid flag stays manual until approval order is
  settled), SSO/SCIM, API: real, but each needs its own pass and
  none blocks the next ten customers. Webhooks in particular must
  never auto-activate an unapproved account.
- Typo correction against organisation/place names: needs a
  vocabulary from the DB and a privacy/accuracy review; a wrong
  "correction" of a shelter name is worse than none.
- Semantic/LLM search: cost, latency, and unverifiable ranking in
  a safety directory. The phrase table is auditable, which is the
  point.

## What was measured, and what was not
Measured: file/query shapes above; 28 `SELECT *`, 4 LIMITs;
`static/app.js` 1,068 B; card template 2,856 B;
`search_quality.expand_query` ~0.7 ms/call (2,000 calls, typo
query); 19 standalone tests pass. Not measured: any live or local
app timing, Turso latency, contrast ratios, or real-device
rendering — existing code was read only in this piece. Parent
should time `/search`, `/browse/NC`, `/admin`, `/preview`, and a
cold start before and after P0 2-4, and put the numbers here.
