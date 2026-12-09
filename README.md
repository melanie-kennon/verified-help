# Verified Help

One place for every social service, every county and city, every state — verified daily.

**Built by Melanie Kennon.**

Food, clothing, shelters, domestic violence support, mental health, addiction services, utility help, childcare, legal aid, transport, jobs help, and more. Pick a state, then a county, then a city — or search by ZIP code. Every listing is checked before it goes live and checked again every day.

## Safety rule — non-negotiable

Domestic violence entries **never** show a street address anywhere on this site: not in lists, not on the detail page, not in the sitemap, not in any export. Hotline + organization name + general area only. This is to keep people safe. The rule is enforced in one place in the code, `can_show_address()` in `app.py`, and every page goes through it.

If you are in danger right now, call **911**. If you feel overwhelmed, call or text **988**.

## How it works

- **Home page** — search by state, county, city, or ZIP code, plus a category filter. National help lines that work anywhere in the US are always shown.
- **Browse** — State → County → City. National lifelines are listed on every page because they work everywhere.
- **Resource pages** — a Verified badge, the verified-on and last-checked dates, phone as a tap-to-call link, and a website link when there is one. Addresses are hidden for domestic violence entries and for any resource marked `hide_address`.
- **Report a problem** — every resource has a report button. Reports go to the owner to check and fix.
- **Admin** (`/admin`) — the owner only. Sees all listings, visitor reports, and daily check history, and can run the daily check now.
- **Daily check** (`check_resources.py`) — checks every verified listing's website once a day. A site that stops answering gets flagged for review; nothing is ever deleted.

## The name

"Verified Help" was checked on the web and no exact product with this name exists as a US social-services directory. A web check is not a trademark check — that is still to be done before launch.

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
3. Deploy the `verified-help` service from `render.yaml` (free plan).

No Stripe, no payments — this is a free directory.

## Tests

```bash
python3 test_app.py
python3 test_turso_path.py
```

## Files

- `app.py` — the Flask app: pages, search, browse, reports, admin, robots/sitemap.
- `config.py` — brand name, the 12 categories, the 50 states + DC.
- `db.py` — database connection: Turso when `TURSO_DATABASE_URL` + `TURSO_AUTH_TOKEN` are set, local SQLite otherwise. Lazy — nothing connects at import time.
- `seed.py` + `seed_resources.json` — the seed loader and the seed: 6 national lifelines + 34 real North Carolina resources (Rockingham County and Eden first). `SOURCES.md` lists every source; `GAPS.md` lists what could not be verified yet.
- `check_resources.py` — the daily checker.
- `templates/` — the pages. `base.html` carries the crisis banner on every page.
- `render.yaml` — Render service definition (free plan).
