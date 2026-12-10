"""Verified Aid — one directory of social services, State ->
County -> City, every state, verified daily.

Built by Melanie Kennon, Eden NC. For professionals only: every
profession that helps people — social workers, law enforcement,
dispatch, EMS and fire, hospital discharge staff, school staff,
clergy, victim advocates, reentry and veterans workers, aging
and disability staff, counselors, and more — finding help FOR a
person in front of them. It is not for the general public, and it
never stores client information.

Real help right now is the center of the logged-in site: who is
open now, who answers 24/7, last intake, after-hours numbers,
barrier rules, situation pages, printable handouts, and honest
county gaps. Unknown hours say so; nothing is guessed, and there
is no live bed or funds board.

Professionals sign up with their name, organization, work email
and role, and the owner (Melanie) approves each account before
it can see anything. The public side is only a landing page —
no resources are shown to anyone who is not a logged-in,
approved professional.

Access is PAID. Verified Aid is a paid product, and an account
can use the directory only when it is logged in AND approved by
Melanie AND marked paid. An approved account that is not paid
sees a page saying the subscription is not active — never a
resource. The owner marks accounts paid or unpaid in the admin
page. Melanie's prices and the separate individual and
organization Stripe payment links live in config.py. A checkout
button or QR code appears only for a real link that has been set.

Safety rule, non-negotiable: domestic violence entries NEVER
show a street address anywhere — not in lists, not on the detail
page, not in the sitemap, not in any export. Hotline +
organization name + general area only, plus a real way to reach
them for intake. The rule is enforced in one place,
can_show_address(), and every template goes through it.

Every resource also carries intake details — who can use it,
what to bring, how intake works, hours, cost, waitlist,
languages, accessibility — only where the organization itself
publishes them. Where it does not say, the page says
"Call to ask". Nothing is guessed.

Admin: the owner (Melanie) only. The password comes from the
ADMIN_PASSWORD setting on the host, never from this file. The
demo login only exists for local testing, when
ALLOW_DEMO_LOGINS=1 is set on the host.

Run it locally with:  python3 app.py
"""

import csv
import datetime
import hmac
import io
import os
import re
import threading
import time
from urllib.parse import parse_qsl, quote, urlencode
from functools import wraps

from flask import (
    Flask, flash, g, redirect, render_template, request,
    Response, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db as dbmod
import help_types as htmod
import indepth as idmod
import seed as seedmod
import situations as sitmod

app = Flask(__name__)
# A real site on the internet needs a long random secret key kept private.
# It comes from the SECRET_KEY setting on the host. The fallback is only
# for running it on Melanie's own computer.
app.secret_key = os.environ.get(
    "SECRET_KEY", "verified-help-dev-key-change-this-before-going-live"
)
# Session cookie hardening: JavaScript cannot read it, and it is
# not sent on cross-site POSTs. Secure (HTTPS-only) turns on with
# COOKIE_SECURE=1 on the host, so local http testing still works.
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
    PERMANENT_SESSION_LIFETIME=datetime.timedelta(days=7),
)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "verifiedhelp.db")

# Demo admin login, local testing only. It is never used on a live
# site unless ALLOW_DEMO_LOGINS=1 is set on the host.
DEMO_ADMIN_PASSWORD = "admin123"

CATEGORIES = config.CATEGORIES
STATES = config.STATES
AUDIENCES = config.AUDIENCES
HELP_TYPES = config.HELP_TYPES


def demo_logins_enabled():
    """True only when demo logins are turned on for local testing."""
    return os.environ.get("ALLOW_DEMO_LOGINS") == "1"


# ---------------------------------------------------------------------------
# Safety rule — domestic violence addresses are never shown
# ---------------------------------------------------------------------------

def can_show_address(resource):
    """True when this resource's street address may be shown.

    Never true for domestic violence entries, and never true when
    the resource is marked hide_address. Every template and every
    export goes through this one function.
    """
    if resource is None:
        return False
    if resource["category"] == "domestic_violence":
        return False
    if resource["hide_address"]:
        return False
    return bool((resource["address"] or "").strip())


def has_intake_contact(resource):
    """True when a resource gives at least one real way to reach
    it for intake: a phone/hotline number or a website.

    Every domestic violence entry must have one — a person in
    danger needs a way to call, text, or reach the intake page,
    even though no address is ever shown.
    """
    if resource is None:
        return False
    return bool((resource["phone"] or "").strip()
                or (resource["website"] or "").strip())


def tel_link(phone):
    """A tel: number for a phone string, or None when it is not
    something you can dial (for example "Text HOME to 741741")."""
    if not phone:
        return None
    if any(ch.isalpha() for ch in phone):
        return None
    digits = "".join(ch for ch in phone if ch.isdigit())
    if not digits:
        return None
    return digits


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

_db_ready = False


def get_db():
    """Open a database connection for this request, or reuse the open one."""
    if "db" not in g:
        # Turso when TURSO_DATABASE_URL and TURSO_AUTH_TOKEN are set,
        # otherwise the local SQLite file. See db.py.
        g.db = dbmod.connect(DB_PATH)
        # First use in this process: make sure the tables exist and
        # the seed is loaded. This runs here, inside the worker that
        # will use the connection — never at import time. The Turso
        # client spins up a Rust tokio runtime when it is created,
        # and a runtime made before gunicorn forks its workers
        # deadlocks in the child: the worker hangs and never answers
        # a request.
        global _db_ready
        if not _db_ready:
            _db_ready = True
            try:
                init_db()
            except Exception as exc:  # noqa: BLE001 - keep serving
                _db_ready = False
                print("warning: could not set up the database: %s" % (exc,))
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tables and load the starter seed, if needed."""
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            phone TEXT,
            website TEXT,
            address TEXT,
            city TEXT,
            county TEXT,
            state TEXT,
            zip TEXT,
            hours TEXT,
            verified_on TEXT,
            last_checked TEXT,
            status TEXT DEFAULT 'verified',
            source TEXT,
            is_national INTEGER DEFAULT 0,
            hide_address INTEGER DEFAULT 0,
            eligibility TEXT,
            what_to_bring TEXT,
            intake_how TEXT,
            intake_hours TEXT,
            cost TEXT,
            waitlist TEXT,
            languages TEXT,
            accessibility TEXT,
            consecutive_failures INTEGER DEFAULT 0,
            last_failure_date TEXT,
            audience TEXT,
            service_zips TEXT,
            help_types TEXT,
            answers_24_7 TEXT,
            last_intake TEXT,
            after_hours_phone TEXT,
            same_day TEXT,
            barriers TEXT,
            referral_accepts TEXT,
            drop_off TEXT,
            referral_phone TEXT,
            check_method TEXT,
            funding_status TEXT,
            season_dates TEXT,
            temp_threshold TEXT,
            check_in_time TEXT,
            pickup_points TEXT,
            season_status TEXT
        );
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY,
            resource_id INTEGER,
            reason TEXT,
            note TEXT,
            created_at TEXT,
            handled INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS resource_checks (
            id INTEGER PRIMARY KEY,
            checked_at TEXT,
            total INTEGER,
            flagged INTEGER,
            notes TEXT
        );
        CREATE TABLE IF NOT EXISTS resource_check_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            status TEXT NOT NULL DEFAULT 'idle',
            run_token TEXT,
            check_date TEXT,
            started_at TEXT,
            heartbeat_at TEXT,
            finished_at TEXT,
            max_resource_id INTEGER DEFAULT 0,
            total INTEGER DEFAULT 0,
            checked INTEGER DEFAULT 0,
            flagged INTEGER DEFAULT 0,
            removed INTEGER DEFAULT 0,
            restored INTEGER DEFAULT 0,
            last_error TEXT
        );
        CREATE TABLE IF NOT EXISTS removed_log (
            id INTEGER PRIMARY KEY,
            resource_id INTEGER,
            name TEXT,
            reason TEXT,
            removed_at TEXT,
            restored_at TEXT
        );
        CREATE TABLE IF NOT EXISTS new_candidates (
            id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            city TEXT,
            county TEXT,
            state TEXT,
            source_url TEXT,
            notes TEXT,
            created_at TEXT,
            reviewed INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS professionals (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            organization TEXT NOT NULL,
            work_email TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            approved INTEGER DEFAULT 0,
            paid INTEGER DEFAULT 0,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY,
            professional_id INTEGER NOT NULL,
            resource_id INTEGER NOT NULL,
            created_at TEXT,
            UNIQUE (professional_id, resource_id)
        );
        CREATE TABLE IF NOT EXISTS saved_searches (
            id INTEGER PRIMARY KEY,
            professional_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            query_string TEXT NOT NULL,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS correction_requests (
            id INTEGER PRIMARY KEY,
            organization TEXT NOT NULL,
            county TEXT,
            state TEXT,
            contact_email TEXT,
            correction TEXT NOT NULL,
            source_url TEXT,
            created_at TEXT,
            reviewed INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS admin_actions (
            id INTEGER PRIMARY KEY,
            action TEXT NOT NULL,
            detail TEXT,
            created_at TEXT
        );
    """)
    db.commit()
    # Migration for databases created before the intake fields
    # existed: add any missing intake column. Fresh databases get
    # them from the CREATE TABLE above.
    existing = {row[1] for row in db.execute(
        "PRAGMA table_info(resources)").fetchall()}
    for column in ("eligibility", "what_to_bring", "intake_how",
                   "intake_hours", "cost", "waitlist", "languages",
                   "accessibility", "consecutive_failures", "audience",
                   "service_zips", "help_types",
                   *idmod.INDEPTH_FIELDS):
        if column not in existing:
            if column == "consecutive_failures":
                db.execute("ALTER TABLE resources ADD COLUMN %s"
                           " INTEGER DEFAULT 0" % column)
            else:
                db.execute("ALTER TABLE resources ADD COLUMN %s TEXT"
                           % column)
    if "last_failure_date" not in existing:
        db.execute("ALTER TABLE resources ADD COLUMN"
                   " last_failure_date TEXT")
        # Under the old checker, a listing carrying failures was
        # last checked on its failure date. This keeps a same-day
        # rerun after the upgrade from counting as a second day.
        db.execute(
            "UPDATE resources SET last_failure_date = last_checked"
            " WHERE COALESCE(consecutive_failures, 0) > 0")
    db.commit()
    # Migration for databases created before paid access existed:
    # professional accounts gain a paid flag, defaulting to unpaid.
    pro_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(professionals)").fetchall()}
    if "paid" not in pro_columns:
        db.execute("ALTER TABLE professionals ADD COLUMN paid"
                   " INTEGER DEFAULT 0")
    db.commit()
    # Which professional reported a problem, when known, so the
    # owner can ask a follow-up. Never client information.
    report_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(reports)").fetchall()}
    if "professional_id" not in report_columns:
        db.execute("ALTER TABLE reports ADD COLUMN"
                   " professional_id INTEGER")
    # Indexes for the searches professionals actually run: ZIP,
    # county, category, and status first. Safe on SQLite and Turso.
    for statement in (
            "CREATE INDEX IF NOT EXISTS idx_resources_status_zip"
            " ON resources (status, zip)",
            "CREATE INDEX IF NOT EXISTS idx_resources_place"
            " ON resources (status, state, county, city)",
            "CREATE INDEX IF NOT EXISTS idx_resources_category"
            " ON resources (status, category)",
            "CREATE INDEX IF NOT EXISTS idx_favorites_pro"
            " ON favorites (professional_id)",
            "CREATE INDEX IF NOT EXISTS idx_saved_searches_pro"
            " ON saved_searches (professional_id)"):
        db.execute(statement)
    db.commit()
    count = db.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
    if count == 0:
        added, _skipped = seedmod.load_seed(db)
        print("seeded %d resources" % added)
    # Help types for listings that predate the column. Reading a
    # listing derives its types when the column is blank (see
    # help_types.help_type_list), so the site is correct the
    # moment this deploys; the backfill just makes the tags
    # durable. Local SQLite is fast enough to fill in right here.
    # Turso is over the network, so its backfill runs in a
    # background thread in committed batches — a web request
    # never waits on it, and re-running it changes nothing.
    if dbmod.using_turso():
        _start_help_type_backfill()
    else:
        htmod.backfill_help_types(db)


_help_type_backfill_started = False


def _start_help_type_backfill():
    """Fill blank help_types on Turso in the background, once per
    process. Batched and idempotent; failures only print, because
    blank rows still read correctly by deriving their types."""
    global _help_type_backfill_started
    if _help_type_backfill_started:
        return
    _help_type_backfill_started = True

    def run():
        try:
            conn = dbmod.connect(DB_PATH)
            try:
                n = htmod.backfill_help_types(conn)
                if n:
                    print("help types backfilled for %d listings" % n)
            finally:
                conn.close()
        except Exception as exc:  # noqa: BLE001 - keep serving
            print("warning: help type backfill did not finish: %s"
                  % (exc,))

    threading.Thread(target=run, daemon=True,
                     name="help-type-backfill").start()


# ---------------------------------------------------------------------------
# Template helpers
# ---------------------------------------------------------------------------

@app.context_processor
def inject_helpers():
    pro = current_professional()
    return {
        "categories": CATEGORIES,
        "states": STATES,
        "can_show_address": can_show_address,
        "has_intake_contact": has_intake_contact,
        "audience_names": audience_names,
        "audiences": AUDIENCES,
        "help_types": HELP_TYPES,
        "help_type_names": help_type_names,
        "tel_link": tel_link,
        "is_pro": pro is not None,
        "pro_can_use": pro_can_use_directory(pro),
        "pro_name": (pro["name"] if pro is not None
                     else session.get("professional_name") or ""),
        "category_name": lambda code: CATEGORIES.get(code, "Other"),
        "state_name": lambda code: STATES.get(code, code),
        "using_turso": dbmod.using_turso(),
        "barrier_defs": idmod.BARRIERS,
        "referral_sources": idmod.REFERRAL_SOURCES,
        "barrier_rows": idmod.barrier_rows,
        "barriers_of": idmod.barriers_of,
        "referral_accepts_of": idmod.referral_accepts_of,
        "open_label": idmod.open_label,
        "open_status": idmod.resource_open_status,
        "is_24_7": is_24_7,
        "trust_label": idmod.trust_label,
        "season_label": idmod.season_label,
        "season_confirmed": idmod.season_confirmed,
        "is_winter": is_winter,
        "stale_days": idmod.stale_days,
        "county_label": county_label,
        "directions_url": directions_url,
        "professions": PROFESSIONS,
        "t": t,
        "ui_language": ui_language(),
        "eastern_now": idmod.now_eastern(),
    }


def public_where():
    """Only verified or flagged resources are shown to the public.

    A flagged listing stays visible — it only comes off the
    public list after a second failed daily check (status
    'removed'). A one-day blip never hides a good listing.
    """
    return "status IN ('verified', 'flagged')"


def audience_list(resource):
    """The audience codes a resource serves, as a list.

    Blank means the resource serves anyone ("everyone"). A
    resource tagged for a specific group matches that group's
    filter; a resource tagged "everyone" matches every filter.
    """
    if resource is None:
        return ["everyone"]
    raw = (resource["audience"] or "").strip()
    if not raw:
        return ["everyone"]
    codes = [c.strip() for c in raw.split(",") if c.strip()]
    return codes or ["everyone"]


def audience_names(resource):
    """Display names for who a resource serves."""
    return [AUDIENCES.get(code, code) for code in audience_list(resource)]


def help_type_names(resource):
    """Display names for every type of help a listing offers.

    A listing can offer many kinds of help at once — a community
    action agency might do rent, power bills, and food together.
    Stored tags win; a blank column derives from the listing's
    own verified words, so older listings work before backfill.
    """
    return [HELP_TYPES[code] for code in htmod.help_type_list(resource)
            if code in HELP_TYPES]


def requested_help_type():
    """The ?help_type= filter, only when it is a real type."""
    code = (request.args.get("help_type") or "").strip()
    return code if code in HELP_TYPES else ""


def filter_by_help_type(rows, code):
    if not code:
        return rows
    return [r for r in rows if code in htmod.help_type_list(r)]


def place_label(resource):
    """A short place label: city, county, state — or Nationwide."""
    if resource["is_national"]:
        return "Nationwide"
    parts = [p for p in (resource["city"], resource["county"],
                         resource["state"]) if p]
    return ", ".join(parts) if parts else "Nationwide"


# ---------------------------------------------------------------------------
# Right now, barriers, referral, gaps — real help on hand
# ---------------------------------------------------------------------------
# Melanie, Dec 10, 2026: "real help right now on hand is the main
# point for every person in every situation." These helpers power
# the logged-in centerpiece. Every answer comes from a published
# field: open-now only from hours the conservative parser fully
# reads (indepth.py), barriers only from explicit yes/no, gaps
# only from what the directory does and does not hold. Unknown is
# shown as unknown, never hidden and never guessed.

PROFESSIONS = (
    "social workers and case managers, law enforcement and "
    "sheriffs, dispatch, EMS and fire, hospital discharge and ER "
    "staff, school counselors and staff, clergy, victim advocates, "
    "addiction and mental health counselors, probation, jail and "
    "reentry staff, veterans officers, aging and disability staff, "
    "child and adult protective services, public defenders and "
    "court staff, librarians, and shelter and outreach staff")


def requested_time():
    """The moment open-now is judged at: now in Eastern time, or a
    ?at=2026-12-10T02:00 a professional picked to plan ahead.
    A picked time is read as Eastern time, like all listed hours."""
    raw = (request.args.get("at") or "").strip()
    if raw:
        try:
            picked = datetime.datetime.fromisoformat(raw)
        except ValueError:
            picked = None
        if picked is not None:
            if picked.tzinfo is None:
                return picked.replace(tzinfo=idmod.EASTERN)
            return picked.astimezone(idmod.EASTERN)
    return idmod.now_eastern()


def requested_indepth_filters():
    """Validated right-now / barrier filters from the query string.

    barrier= may repeat; each key needs the explicit published
    value in indepth.BARRIERS (yes, except no-sobriety-rule and
    no-referral-needed, which need an explicit no).
    """
    referral = (request.args.get("referral") or "").strip().lower()
    language = (request.args.get("language") or "").strip().lower()
    sort = (request.args.get("sort") or "").strip().lower()
    return {
        "open_now": request.args.get("open_now") == "1",
        "answers_24_7": request.args.get("answers_24_7") == "1",
        "same_day": request.args.get("same_day") == "1",
        "drop_off": request.args.get("drop_off") == "1",
        "free": request.args.get("free") == "1",
        "barriers": [k for k in request.args.getlist("barrier")
                     if k in idmod.BARRIERS],
        "referral": referral if referral in idmod.REFERRAL_SOURCES
        else "",
        "language": language if language in ("spanish", "interpreters")
        else "",
        "sort": sort if sort in ("open_now", "last_checked", "name",
                                 "zip") else "",
    }


def is_24_7(resource):
    """True when 24/7 is published: the explicit answers_24_7
    field, or hours that plainly say 24/7 / 24-hour hotline."""
    if idmod.clean_yes_no(idmod.field(resource, "answers_24_7")) == "yes":
        return True
    return idmod.parse_hours(resource["hours"] or "") == "always"


def language_matches(resource, wanted):
    """Only what the languages field publishes. Spanish means the
    field says Spanish; interpreters means it says interpreter,
    translation, multilingual, or language assistance."""
    text = (resource["languages"] or "").lower()
    if wanted == "spanish":
        return "spanish" in text or "español" in text
    if wanted == "interpreters":
        return any(w in text for w in (
            "interpreter", "translation", "multilingual",
            "language assistance", "languages"))
    return True


def listed_free(resource):
    """True only when the cost field plainly says free / no fee /
    no cost. "Free to apply" and thrift prices do not count."""
    text = (resource["cost"] or "").strip().lower()
    return bool(re.match(
        r"(free|no fee|no cost|no charge|free of charge)"
        r"(\.|,|;| for | to eligible| to clients| to families|"
        r" to residents| services| help|$)", text))


def apply_indepth_filters(rows, filters, when):
    """(kept, unknown_hours_excluded). An open-now filter keeps
    only listings whose published hours read as open; the count of
    unknown-hours listings it set aside is returned so the page
    can say so out loud instead of hiding them."""
    unknown_excluded = 0
    kept = []
    for r in rows:
        if filters["answers_24_7"] and not is_24_7(r):
            continue
        if filters["same_day"] and idmod.clean_yes_no(
                idmod.field(r, "same_day")) != "yes":
            continue
        if filters["drop_off"] and idmod.clean_yes_no(
                idmod.field(r, "drop_off")) != "yes":
            continue
        if filters["free"] and not listed_free(r):
            continue
        if filters["barriers"] and not idmod.matches_barriers(
                r, filters["barriers"]):
            continue
        if filters["referral"] and filters["referral"] not in \
                idmod.referral_accepts_of(r):
            continue
        if filters["language"] and not language_matches(
                r, filters["language"]):
            continue
        if filters["open_now"]:
            status = idmod.resource_open_status(r, when)
            if status == "unknown":
                unknown_excluded += 1
                continue
            if status != "open":
                continue
        kept.append(r)
    return kept, unknown_excluded


def status_rank(resource, when):
    """24/7 first, then open, then unknown (call), then closed."""
    if is_24_7(resource):
        return 0
    return {"open": 1, "unknown": 2, "closed": 3}[
        idmod.resource_open_status(resource, when)]


def sort_listings(rows, sort, when):
    """Explicit sorts a professional can pick. There is no
    distance sort: the directory holds no coordinates, so ZIP
    order (serves the ZIP, county, nearby, nationwide) is the
    honest closest-first, and it is labeled that way."""
    if sort == "open_now":
        return sorted(rows, key=lambda r: (
            status_rank(r, when), (r["name"] or "").lower()))
    if sort == "last_checked":
        return sorted(rows, key=lambda r: (
            r["last_checked"] or "", (r["name"] or "").lower()),
            reverse=True)
    if sort == "name":
        return sorted(rows, key=lambda r: (r["name"] or "").lower())
    return rows


def county_label(county, state):
    if not county:
        return state or ""
    if state == "VA" or county.endswith(("County", "City")):
        return "%s, %s" % (county, state)
    return "%s County, %s" % (county, state)


def linked_counties(db, places, limit=8):
    """Counties linked to these places in the directory's own data.

    A county is linked when its listings share a local ZIP code or
    published service-area ZIP with the home county — for example
    Caswell listings that serve a Rockingham ZIP. Local ZIPs are
    ZIPs at least two home listings carry, so one regional office
    in a far city cannot link half the state. This is labeled
    honestly on the page as counties linked by shared ZIPs and
    service areas; it is not a distance claim, and no ZIP is ever
    guessed. Ranked by how many ZIPs are shared.
    """
    places = {(c, s) for c, s in places if c}
    if not places:
        return []
    cache = g.setdefault("linked_counties_cache", {})
    key = (tuple(sorted(places)), limit)
    if key in cache:
        return cache[key]
    home_zips = set()
    for county, state in places:
        rows = db.execute(
            "SELECT zip, COUNT(*) AS n FROM resources"
            " WHERE county = ? AND state = ? AND is_national = 0"
            " AND zip != '' AND " + public_where() + " GROUP BY zip",
            (county, state)).fetchall()
        local = {r["zip"] for r in rows
                 if r["n"] >= 2 and len(r["zip"] or "") == 5}
        home_zips |= local or {r["zip"] for r in rows
                               if len(r["zip"] or "") == 5}
    scores = {}
    if home_zips:
        marks = ", ".join("?" * len(home_zips))
        clauses = ["zip IN (%s)" % marks]
        params = sorted(home_zips)
        for z in sorted(home_zips):
            clauses.append("service_zips LIKE ?")
            params.append("%" + z + "%")
        rows = db.execute(
            "SELECT county, state, zip, service_zips FROM resources"
            " WHERE is_national = 0 AND county != '' AND "
            + public_where() + " AND (" + " OR ".join(clauses) + ")",
            params).fetchall()
        for r in rows:
            place = (r["county"], r["state"])
            if place in places:
                continue
            shared = home_zips & (
                {r["zip"]} | set(service_zips_list(r)))
            if shared:
                scores.setdefault(place, set()).update(shared)
    linked = sorted(scores, key=lambda p: (-len(scores[p]), p))[:limit]
    cache[key] = linked
    return linked


def place_clause(places):
    """(SQL, params) matching any (county, state) in places."""
    places = sorted(places)
    if not places:
        return "0", []
    sql = " OR ".join("(county = ? AND state = ?)" for _ in places)
    return "(" + sql + ")", [v for pair in places for v in pair]


def listings_for_places(db, places, include_nearby=True,
                        include_national=True):
    """(rows, scope, nearby) for a county/ZIP place.

    scope maps listing id -> 0 local, 1 linked county, 2 nationwide.
    """
    nearby = linked_counties(db, places) if include_nearby else []
    local_sql, local_params = place_clause(places)
    clauses, params = [local_sql], list(local_params)
    if nearby:
        sql, p = place_clause(nearby)
        clauses.append(sql)
        params += p
    if include_national:
        clauses.append("is_national = 1")
    rows = db.execute(
        "SELECT * FROM resources WHERE " + public_where()
        + " AND (" + " OR ".join(clauses) + ")"
        + " ORDER BY state, county, city, name", params).fetchall()
    scope = {}
    for r in rows:
        if (r["county"], r["state"]) in places and not r["is_national"]:
            scope[r["id"]] = 0
        elif r["is_national"]:
            scope[r["id"]] = 2
        else:
            scope[r["id"]] = 1
    return rows, scope, nearby


def resolve_location(db, zip_code="", state="", county=""):
    """(places, label, problem) from a ZIP or a county + state.

    A ZIP resolves from the listings' own zip + county data. A
    county must really be in the directory; a typo gets an honest
    message, never a guessed county.
    """
    zip_code = (zip_code or "").strip()
    state = (state or "").strip().upper()
    county = (county or "").strip()
    if len(zip_code) == 5 and zip_code.isdigit():
        places = resolve_zip_places(db, zip_code)
        if places:
            return places, "ZIP " + zip_code, ""
        return set(), "ZIP " + zip_code, (
            "No listing in the directory carries ZIP %s yet, so its "
            "county cannot be read from the data. Pick the county "
            "instead, or call 211." % zip_code)
    if county and state in STATES:
        row = db.execute(
            "SELECT DISTINCT county FROM resources WHERE state = ?"
            " AND lower(county) = lower(?) AND " + public_where(),
            (state, county)).fetchone()
        if row is not None:
            places = {(row["county"], state)}
            return places, county_label(row["county"], state), ""
        return set(), county_label(county, state), (
            "The directory has no verified listings for %s yet."
            % county_label(county, state))
    return set(), "", ""


def type_matches(resource, codes):
    """The first code in `codes` this listing really offers, or
    None. A broad category counts for its own code (a domestic
    violence listing is domestic violence help)."""
    offered = set(htmod.help_type_list(resource))
    offered.add(resource["category"])
    for code in codes:
        if code in offered:
            return code
    return None


# The kinds of help a county page checks for an honest gap. A gap
# is "no verified listing in Verified Aid", never a claim that
# nothing exists in the world.
GAP_CHECKS = [
    ("emergency_shelter",
     "general emergency shelter (not counting domestic violence "
     "shelter)"),
    ("winter_shelter", "winter / cold-weather shelter"),
    ("warming_station", "warming station / center"),
    ("domestic_violence", "domestic violence help"),
    ("crisis_suicide_help", "crisis / suicide help"),
    ("detox", "detox"),
    ("food_pantry_groceries", "food pantry / groceries"),
    ("rental_assistance", "rental assistance"),
    ("power_bill_help", "power bill help"),
    ("transportation", "transportation"),
    ("legal_aid", "legal aid"),
    ("medical_care", "medical care"),
]


def _gap_matches(resource, code):
    if code == "emergency_shelter" \
            and resource["category"] == "domestic_violence":
        return False
    return type_matches(resource, [code]) is not None


def county_gaps(db, state, county, local_rows):
    """Honest gaps for one county, derived from the data.

    For each essential kind of help with no verified local listing:
    the gap in plain words plus the linked counties' real listings
    of that kind (up to three), or an honest "none in the linked
    counties either". Nothing is hard-coded per county.
    """
    missing = [(code, label) for code, label in GAP_CHECKS
               if not any(_gap_matches(r, code) for r in local_rows)]
    if not missing:
        return []
    nearby = linked_counties(db, {(county, state)})
    nearby_rows = []
    if nearby:
        sql, params = place_clause(nearby)
        nearby_rows = db.execute(
            "SELECT * FROM resources WHERE " + public_where()
            + " AND is_national = 0 AND " + sql
            + " ORDER BY state, county, name", params).fetchall()
    order = {place: i for i, place in enumerate(nearby)}
    gaps = []
    for code, label in missing:
        options = [r for r in nearby_rows if _gap_matches(r, code)]
        options.sort(key=lambda r: (
            order.get((r["county"], r["state"]), 99),
            (r["name"] or "").lower()))
        gaps.append({"code": code, "label": label,
                     "options": options[:3], "nearby": nearby})
    return gaps


def is_winter(resource):
    """Winter shelter or warming station, by help type or by a
    researched season record (season_status / season_dates)."""
    if set(htmod.help_type_list(resource)) & {"winter_shelter",
                                               "warming_station"}:
        return True
    try:
        return bool(resource["season_status"]
                    or resource["season_dates"])
    except (KeyError, IndexError, TypeError):
        return False


def referral_summary(resource):
    """A short plain-text referral a professional can copy, text,
    or email. Built only from fields that may be shown: a domestic
    violence address can never be in it, because can_show_address
    decides here exactly as on every page. No client information
    is ever added."""
    lines = [resource["name"],
             "%s — %s" % (CATEGORIES.get(resource["category"], "Other"),
                          place_label(resource))]
    if resource["phone"]:
        lines.append("Phone: " + resource["phone"])
    after = idmod.field(resource, "after_hours_phone")
    if after:
        lines.append("After hours: " + after)
    if resource["website"]:
        lines.append("Website: " + resource["website"])
    if can_show_address(resource):
        lines.append("Address: %s, %s %s %s" % (
            resource["address"], resource["city"] or "",
            resource["state"] or "", resource["zip"] or ""))
    if resource["hours"]:
        lines.append("Hours: " + resource["hours"])
    if idmod.field(resource, "last_intake"):
        lines.append("Last intake: " + idmod.field(resource,
                                                   "last_intake"))
    for label, name in (("Who can use it", "eligibility"),
                        ("What to bring", "what_to_bring"),
                        ("How intake works", "intake_how")):
        if resource[name]:
            lines.append("%s: %s" % (label, resource[name]))
    for label, name in (("Season", "season_dates"),
                        ("Temperature rule", "temp_threshold"),
                        ("Check-in", "check_in_time"),
                        ("Pickup points / transport", "pickup_points")):
        if idmod.field(resource, name):
            lines.append("%s: %s" % (label, idmod.field(resource, name)))
    if idmod.season_label(resource):
        lines.append(idmod.season_label(resource))
    trust = idmod.trust_label(resource)
    if trust:
        lines.append("Verified Aid: " + trust + ". Call to confirm.")
    return "\n".join(lines)


def directions_url(resource):
    """An external directions link, or None. Never for a listing
    whose address may not be shown — domestic violence included."""
    if not can_show_address(resource):
        return None
    query = ", ".join(p for p in (resource["address"],
                                  resource["city"],
                                  resource["state"],
                                  resource["zip"]) if p)
    return ("https://www.google.com/maps/search/?api=1&query="
            + quote(query))


def audit(db, action, detail=""):
    """One admin action, logged. The log holds what the owner did
    to accounts and listings — never passwords or client data."""
    try:
        db.execute(
            "INSERT INTO admin_actions (action, detail, created_at)"
            " VALUES (?, ?, datetime('now'))", (action, str(detail)))
    except Exception:  # noqa: BLE001 - a log must not block the action
        pass


def safe_next(raw, fallback="/"):
    """A same-site path to return to, or the fallback."""
    raw = (raw or "").strip()
    if raw.startswith("/") and not raw.startswith("//"):
        return raw
    return fallback


# ---------------------------------------------------------------------------
# Spanish site chrome (honest scope)
# ---------------------------------------------------------------------------
# The toggle translates the site's own labels and navigation only.
# Listing data stays in English, exactly as organizations publish
# it, and the page says so. Machine-translating verified intake
# rules and calling them verified would be a lie a professional
# could act on.

SPANISH = {
    "Find Help": "Buscar ayuda",
    "Right Now": "Ahora mismo",
    "Situations": "Situaciones",
    "Browse by State": "Ver por estado",
    "Saved": "Guardado",
    "How Verification Works": "Cómo se verifica",
    "Request Access": "Solicitar acceso",
    "Log in": "Iniciar sesión",
    "Log out": "Cerrar sesión",
    "In danger right now? Call": "¿En peligro ahora? Llame al",
    "Feeling overwhelmed? Call or text":
        "¿Se siente abrumado? Llame o envíe un texto al",
    "Real help right now": "Ayuda real ahora mismo",
    "Find help near you": "Encuentre ayuda cerca de usted",
    "Search": "Buscar",
    "Skip to content": "Saltar al contenido",
}


def ui_language():
    return "es" if session.get("ui_language") == "es" else "en"


def t(text):
    return SPANISH.get(text, text) if ui_language() == "es" else text


# ---------------------------------------------------------------------------
# Search: natural-language words and ZIP-first tiers
# ---------------------------------------------------------------------------
# A professional types the way a person talks: "food and shelter
# for women". The old search matched that whole sentence as one
# LIKE phrase and found nothing. Now the words are matched one by
# one (filler words dropped), and listings matching more words —
# especially in their category — rank first.
#
# ZIP codes are places, not exact matches: each ZIP has different
# services available. A ZIP search ranks (1) listings that serve
# that ZIP (their own ZIP, or their published service-area ZIPs),
# (2) listings in the ZIP's county, (3) national listings. The
# county is resolved from the listings' own zip+county data; when
# no listing carries the ZIP, the fallback is the same first-3-
# digits ZIP area. A listing only ever claims a ZIP its own
# published source states — service_zips is never guessed.

STOPWORDS = {
    "for", "and", "the", "a", "an", "in", "near", "me", "help",
    "please", "with", "of", "to", "my", "i", "need", "needs",
    "looking", "find", "get", "some", "any", "or", "at", "on",
    "by", "from", "that", "this", "it", "its", "is", "are", "was",
    "be", "can", "could", "do", "does", "have", "has", "will",
    "would", "should", "about", "what", "where", "when", "who",
    "how", "all", "more", "most", "other", "than", "then", "so",
    "if", "but", "not", "no", "yes", "you", "your", "we", "they",
    "them", "their", "our", "us", "am", "were", "been", "into",
    "over", "under", "after", "before", "during", "through",
    "out", "up", "down", "off", "again", "once", "here", "there",
}


def query_tokens(q):
    """The meaningful words in a free-text search, in order."""
    tokens = []
    for word in re.findall(r"[a-z0-9]+", (q or "").lower()):
        if word in STOPWORDS:
            continue
        if len(word) < 2 and not word.isdigit():
            continue
        if word not in tokens:
            tokens.append(word)
    return tokens


def service_zips_list(resource):
    """The ZIP codes a listing's own source says it serves."""
    try:
        raw = resource["service_zips"] or ""
    except (IndexError, KeyError):
        raw = ""
    return [z for z in re.split(r"[\s,]+", str(raw).strip()) if z]


def text_score(resource, tokens, phrase, help_codes=()):
    """How well a listing matches the search words.

    Category match counts most (the word "food" should find food
    listings first), then the name, then description and place.
    An exact-phrase match gets a bonus, so a search that used to
    work as a phrase still lands on top.
    """
    name = (resource["name"] or "").lower()
    desc = (resource["description"] or "").lower()
    cat_code = (resource["category"] or "").lower()
    cat_name = CATEGORIES.get(resource["category"], "").lower()
    place = " ".join(p for p in (resource["city"], resource["county"],
                                 resource["state"]) if p).lower()
    score = 0
    for token in tokens:
        forms = {token}
        if token.endswith("s") and len(token) > 3:
            forms.add(token[:-1])
        if any(f == cat_code or f in cat_name for f in forms):
            score += 3
        if any(f in name for f in forms):
            score += 2
        if any(f in desc for f in forms):
            score += 1
        if any(f in place for f in forms):
            score += 1
    if phrase and len(phrase) > 3 and (phrase in name or phrase in desc):
        score += 5
    # Plain words for a type of help count most of all: "power
    # bill", "lights", "rent", or "veterans" should find every
    # listing tagged for that help, whatever words it uses.
    if help_codes:
        score += 6 * len(set(help_codes)
                         & set(htmod.help_type_list(resource)))
    return score


def resolve_zip_places(db, zip_code):
    """The (county, state) pairs that use a ZIP code, resolved
    from the listings' own zip + county data."""
    rows = db.execute(
        "SELECT DISTINCT county, state FROM resources"
        " WHERE zip = ? AND county IS NOT NULL AND county != ''",
        (zip_code,)).fetchall()
    return {(r["county"], r["state"]) for r in rows}


def zip_tier(resource, zip_code, places, nearby=()):
    """Rank a listing for a ZIP search: (tier, plain-words label),
    or None when the listing does not belong in this ZIP's results.

    Tier 0: the listing serves this ZIP (its own ZIP, or the ZIP
    is in its published service-area ZIPs — never guessed).
    Tier 1: the ZIP's own county — or, when the ZIP is not in the
    data at all, the same first-3-digits ZIP area. Tier 2: a
    nearby county linked in the directory's own data by shared
    ZIPs and service areas (see linked_counties), so an Eden
    search also surfaces Caswell help. Tier 3: nationwide. This
    is ZIP order, not a distance claim: the directory holds no
    coordinates.
    """
    zips = service_zips_list(resource)
    if (resource["zip"] or "") == zip_code or zip_code in zips:
        return (0, "Serves ZIP " + zip_code)
    if places and (resource["county"], resource["state"]) in places:
        county = resource["county"] or ""
        if resource["state"] == "VA" or county.endswith("County"):
            label = county
        else:
            label = county + " County"
        return (1, label)
    if (resource["county"], resource["state"]) in set(nearby):
        return (2, "Nearby — " + county_label(resource["county"],
                                              resource["state"]))
    if resource["is_national"]:
        return (3, "Nationwide")
    if not places:
        prefix = zip_code[:3]
        own = resource["zip"] or ""
        if own.startswith(prefix) or any(
                z.startswith(prefix) for z in zips):
            return (1, "Same ZIP area (" + prefix + "xx)")
    return None


def zip_sql(db, zip_code):
    """(SQL clause, params, places, nearby) narrowing a ZIP search
    in the database instead of reading every listing: the ZIP
    itself, its county, linked counties, and nationwide lines —
    or the same ZIP area when the ZIP is not in the data."""
    places = resolve_zip_places(db, zip_code)
    nearby = linked_counties(db, places) if places else []
    clauses = ["zip = ?", "service_zips LIKE ?", "is_national = 1"]
    params = [zip_code, "%" + zip_code + "%"]
    for group in (places, nearby):
        if group:
            sql, p = place_clause(group)
            clauses.append(sql)
            params += p
    if not places:
        clauses += ["zip LIKE ?", "service_zips LIKE ?"]
        params += [zip_code[:3] + "%", "%" + zip_code[:3] + "%"]
    return "(" + " OR ".join(clauses) + ")", params, places, nearby

# ---------------------------------------------------------------------------
# Professional accounts — the directory is for professionals only
# ---------------------------------------------------------------------------

def current_professional():
    """The logged-in professional row, or None.

    A row only counts when the owner has approved it. An
    unapproved account can log in to see its waiting status, but
    it can never see a resource.
    """
    pro_id = session.get("professional_id")
    if not pro_id:
        return None
    db = get_db()
    return db.execute(
        "SELECT * FROM professionals WHERE id = ?", (pro_id,)).fetchone()


def pro_is_paid(pro):
    """True when the owner has marked this account paid.

    Tolerates a row read before the paid column existed.
    """
    if pro is None:
        return False
    try:
        return bool(pro["paid"])
    except (IndexError, KeyError):
        return False


def pro_can_use_directory(pro):
    """The full access rule: logged in AND approved by Melanie
    AND marked paid. Anything less sees no resource, ever."""
    return pro is not None and bool(pro["approved"]) and pro_is_paid(pro)


def approved_professional_required(view):
    """Only a logged-in, owner-approved, paid professional may
    see resources. Everyone else is sent away: logged-out
    visitors to log in, unapproved accounts back to log in with a
    waiting note, and approved-but-unpaid accounts to the page
    that says their subscription is not active."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        pro = current_professional()
        if pro is None:
            flash("Please log in to use the directory.")
            return redirect(url_for("pro_login"))
        if not pro["approved"]:
            session.pop("professional_id", None)
            session.pop("professional_name", None)
            flash("Your request is still waiting for approval.")
            return redirect(url_for("pro_login"))
        if not pro_is_paid(pro):
            return redirect(url_for("subscription"))
        return view(*args, **kwargs)
    return wrapped


def subscription_context():
    """Current prices and checkout settings, read from config on
    every request so a newly pasted Stripe link needs no code
    change. Empty links stay empty: templates must not invent a
    checkout button or reuse an old QR code."""
    return {
        "individual_price_label": config.INDIVIDUAL_PRICE_LABEL,
        "organization_price_label": config.ORGANIZATION_PRICE_LABEL,
        "individual_stripe_link": config.STRIPE_INDIVIDUAL_PAYMENT_LINK,
        "organization_stripe_link":
            config.STRIPE_ORGANIZATION_PAYMENT_LINK,
        "individual_qr_image": config.STRIPE_INDIVIDUAL_QR_IMAGE,
        "organization_qr_image": config.STRIPE_ORGANIZATION_QR_IMAGE,
    }


# ---------------------------------------------------------------------------
# Request hardening
# ---------------------------------------------------------------------------

@app.before_request
def refuse_cross_site_posts():
    """Refuse a POST whose Origin is another site.

    Browsers always send Origin on a POST, so a forged form on
    another site is stopped even before the SameSite cookie rule.
    A request with no Origin at all (a local test, a script the
    owner runs) is not a browser forgery and is left alone.
    """
    if request.method == "POST":
        origin = request.headers.get("Origin", "")
        if origin and origin.rstrip("/") != request.host_url.rstrip("/"):
            return Response("Cross-site form refused.", status=403)


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; script-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data:; connect-src 'self'; "
        "frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
    if request.is_secure:
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000")
    return response


# Failed log-ins, per address + account, in memory. Ten failures
# in fifteen minutes pauses that account from that address. This
# slows guessing without ever locking the owner out for good.
_login_failures = {}


def login_paused(key):
    now = time.time()
    tries = [x for x in _login_failures.get(key, []) if now - x < 900]
    _login_failures[key] = tries
    return len(tries) >= 10


def note_login_failure(key):
    _login_failures.setdefault(key, []).append(time.time())


@app.route("/language/<code>")
def set_language(code):
    session["ui_language"] = "es" if code == "es" else "en"
    return redirect(safe_next(request.args.get("next"),
                              url_for("index")))


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    pro = current_professional()
    if pro_can_use_directory(pro):
        db = get_db()
        national = db.execute(
            "SELECT * FROM resources WHERE is_national = 1 AND "
            + public_where() + " ORDER BY name").fetchall()
        states_with = db.execute(
            "SELECT state, COUNT(*) AS n FROM resources"
            " WHERE is_national = 0 AND " + public_where()
            + " AND state != '' GROUP BY state ORDER BY state").fetchall()
        total = db.execute(
            "SELECT COUNT(*) FROM resources WHERE " + public_where()
            ).fetchone()[0]
        county_options = db.execute(
            "SELECT DISTINCT state, county FROM resources"
            " WHERE is_national = 0 AND county != '' AND "
            + public_where() + " ORDER BY state, county").fetchall()
        return render_template(
            "index.html", national=national, states_with=states_with,
            total=total, situations=sitmod.SITUATIONS,
            county_options=county_options)
    if pro is not None and pro["approved"]:
        # Approved, but not paid: the account sees the
        # subscription page, never a resource.
        return render_template(
            "subscription_inactive.html", pro=pro,
            **subscription_context())
    # Everyone else — including professionals still waiting for
    # approval — sees only the landing page. No resources, no
    # counts, no search results.
    waiting = pro is not None
    return render_template(
        "landing.html", waiting=waiting, **subscription_context())


@app.route("/subscribe")
def subscribe():
    """Public pricing page: what a subscription gets a
    professional or organization and how to start one. Prices
    come from config.py; major government agencies are
    custom-priced. A Stripe button appears only when that plan's
    real link has been set — until then the page honestly says
    online subscription setup is being updated and to contact
    Melanie. No price or checkout is ever invented."""
    return render_template("subscribe.html", **subscription_context())


# A fixed, hand-picked sample for the public preview page: one
# listing per kind of help, spread across the covered states,
# chosen for rich published intake details. Selection is by
# (name, county) so it stays deterministic as the seed grows —
# the same eight listings every time, never a search result.
PREVIEW_SAMPLE = [
    ("North Raleigh Ministries", "Wake"),
    ("New Directions of Horry County", "Horry"),
    ("Bethany House of Northern Virginia", "Alexandria"),
    ("REAL Crisis Intervention", "Pitt"),
    ("Tennessee REDLINE (Addiction Treatment Referral Line)", ""),
    ("Covenant HomeCare", "Knox"),
    ("Atlanta Legal Aid Society - Fulton (Downtown Headquarters)",
     "Fulton"),
    ("Randolph County Partnership for Children", "Randolph"),
]


@app.route("/preview")
def preview():
    """Public preview: what the directory is, in real numbers and
    a small fixed sample of real listings — without opening the
    directory itself. Coverage numbers are read from the database
    at request time, never hard-coded. There is deliberately no
    search, browse, or filtering here: query strings change
    nothing, and the full directory stays behind the paid gate.
    Sample listings go through can_show_address() like every
    other page, so a domestic violence sample never shows a
    street address."""
    db = get_db()
    total = db.execute(
        "SELECT COUNT(*) FROM resources WHERE " + public_where()
        ).fetchone()[0]
    state_rows = db.execute(
        "SELECT state, COUNT(*) AS n FROM resources"
        " WHERE is_national = 0 AND " + public_where()
        + " AND state != '' GROUP BY state ORDER BY state").fetchall()
    county_count = db.execute(
        "SELECT COUNT(DISTINCT state || '|' || county) FROM resources"
        " WHERE is_national = 0 AND " + public_where()
        + " AND county != ''").fetchone()[0]
    category_counts = {code: 0 for code in CATEGORIES}
    for row in db.execute(
            "SELECT category, COUNT(*) AS n FROM resources WHERE "
            + public_where() + " GROUP BY category").fetchall():
        if row["category"] in category_counts:
            category_counts[row["category"]] = row["n"]
    help_type_counts = {code: 0 for code in HELP_TYPES}
    # Count stored tags in the database instead of pulling every
    # listing's full text over the network on each preview visit.
    # That large Turso read could intermittently fail as the
    # directory grew. Only blank/invalid rows (normally none after
    # backfill) are fetched in full and derived here.
    needs_deriving = False
    for row in db.execute(
            "SELECT help_types, COUNT(*) AS n FROM resources WHERE "
            + public_where() + " GROUP BY help_types").fetchall():
        codes = htmod.valid_help_types(row["help_types"])
        if not codes:
            needs_deriving = True
            continue
        for code in codes:
            help_type_counts[code] += row["n"]
    if needs_deriving:
        for row in db.execute(
                "SELECT name, category, description, audience,"
                " eligibility, help_types FROM resources WHERE "
                + public_where()).fetchall():
            if htmod.valid_help_types(row["help_types"]):
                continue
            for code in htmod.help_type_list(row):
                if code in help_type_counts:
                    help_type_counts[code] += 1
    samples = []
    for name, county in PREVIEW_SAMPLE:
        row = db.execute(
            "SELECT * FROM resources WHERE name = ?"
            " AND COALESCE(county, '') = ? AND " + public_where(),
            (name, county)).fetchone()
        if row is not None:
            samples.append(row)
    return render_template(
        "preview.html", total=total, state_rows=state_rows,
        county_count=county_count, category_counts=category_counts,
        help_type_counts=help_type_counts,
        samples=samples, **subscription_context())


@app.route("/subscription")
def subscription():
    """Where an approved-but-unpaid professional lands: their
    account is approved, but their subscription is not active,
    so the directory stays closed to them."""
    pro = current_professional()
    if pro is None:
        return redirect(url_for("subscribe"))
    if pro_can_use_directory(pro):
        return redirect(url_for("index"))
    if not pro["approved"]:
        return redirect(url_for("index"))
    return render_template(
        "subscription_inactive.html", pro=pro,
        **subscription_context())


@app.route("/search")
@approved_professional_required
def search():
    db = get_db()
    q = (request.args.get("q") or "").strip()
    state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip()
    city = (request.args.get("city") or "").strip()
    zip_code = (request.args.get("zip") or "").strip()
    category = (request.args.get("category") or "").strip()
    audience = (request.args.get("audience") or "").strip()
    help_type = requested_help_type()
    where = [public_where()]
    params = []
    if state:
        # National lifelines work everywhere, so they stay in.
        where.append("(state = ? OR is_national = 1)")
        params.append(state)
    if county:
        where.append("(county LIKE ? OR is_national = 1)")
        params.append("%" + county + "%")
    if city:
        where.append("(city LIKE ? OR is_national = 1)")
        params.append("%" + city + "%")
    zip_is_place = len(zip_code) == 5 and zip_code.isdigit()
    zip_places, zip_nearby = set(), []
    if zip_is_place:
        clause, clause_params, zip_places, zip_nearby = zip_sql(
            db, zip_code)
        where.append(clause)
        params += clause_params
    if zip_code and not zip_is_place:
        # Not a full ZIP: keep the old exact-match behavior.
        where.append("(zip = ? OR is_national = 1)")
        params.append(zip_code)
    if category and category in CATEGORIES:
        where.append("category = ?")
        params.append(category)
    rows = db.execute(
        "SELECT * FROM resources WHERE " + " AND ".join(where)
        + " ORDER BY is_national DESC, state, county, city, name",
        params).fetchall()
    if audience and audience in AUDIENCES:
        # A resource matches when it is tagged for this group, or
        # when it serves everyone.
        rows = [r for r in rows
                if audience in audience_list(r)
                or "everyone" in audience_list(r)]
    else:
        audience = ""
    rows = filter_by_help_type(rows, help_type)
    filters = requested_indepth_filters()
    when = requested_time()
    rows, unknown_hours_excluded = apply_indepth_filters(
        rows, filters, when)
    # Natural-language words: match word by word, best first.
    tokens = query_tokens(q)
    help_codes = htmod.search_help_types(q)
    scores = {}
    if tokens or help_codes:
        phrase = " ".join(q.lower().split())
        kept = []
        for r in rows:
            s = text_score(r, tokens, phrase, help_codes)
            if s > 0:
                scores[r["id"]] = s
                kept.append(r)
        rows = kept
    # ZIP-first tiers: serves-this-ZIP, then the ZIP's county,
    # then national listings. Each card shows its tier in words.
    tier_labels = {}
    if zip_is_place:
        tiered = []
        for r in rows:
            tier = zip_tier(r, zip_code, zip_places, zip_nearby)
            if tier is not None:
                tier_labels[r["id"]] = tier[1]
                tiered.append((tier[0], r))
        tiered.sort(key=lambda item: (
            item[0], -scores.get(item[1]["id"], 0),
            (item[1]["name"] or "").lower()))
        rows = [r for _tier, r in tiered]
    elif tokens or help_codes:
        rows = sorted(rows, key=lambda r: (
            -scores.get(r["id"], 0), 0 if r["is_national"] else 1,
            r["state"] or "", r["county"] or "", r["city"] or "",
            (r["name"] or "").lower()))
    if filters["sort"] in ("open_now", "last_checked", "name"):
        rows = sort_listings(rows, filters["sort"], when)
    return render_template(
        "search.html", results=rows, q=q, state=state, county=county,
        city=city, zip_code=zip_code, category=category,
        audience=audience, help_type=help_type,
        tier_labels=tier_labels, filters=filters, when=when,
        unknown_hours_excluded=unknown_hours_excluded,
        nearby=zip_nearby)


@app.route("/zip")
@approved_professional_required
def browse_zip():
    """Entry point for the browse-by-ZIP form: /zip?zip=27262."""
    zip_code = (request.args.get("zip") or "").strip()
    if len(zip_code) == 5 and zip_code.isdigit():
        return redirect(url_for("browse_zip_code", zip_code=zip_code))
    return redirect(url_for("index"))


@app.route("/zip/<zip_code>")
@approved_professional_required
def browse_zip_code(zip_code):
    """Everything available for one ZIP code, in ranked tiers:
    listings that serve the ZIP, then the ZIP's county, then
    nearby counties linked by shared ZIPs and service areas, then
    nationwide listings. The database is narrowed by ZIP first,
    so this never reads the whole directory."""
    if not (len(zip_code) == 5 and zip_code.isdigit()):
        return render_template("404.html"), 404
    db = get_db()
    clause, params, places, nearby = zip_sql(db, zip_code)
    rows = db.execute(
        "SELECT * FROM resources WHERE " + public_where()
        + " AND " + clause
        + " ORDER BY state, county, city, name", params).fetchall()
    help_type = requested_help_type()
    rows = filter_by_help_type(rows, help_type)
    filters = requested_indepth_filters()
    when = requested_time()
    rows, unknown_hours_excluded = apply_indepth_filters(
        rows, filters, when)
    tier_labels = {}
    groups = {0: [], 1: [], 2: [], 3: []}
    for r in rows:
        tier = zip_tier(r, zip_code, places, nearby)
        if tier is not None:
            tier_labels[r["id"]] = tier[1]
            groups[tier[0]].append(r)
    if places:
        middle_label = ", ".join(sorted(
            {tier_labels[r["id"]] for r in groups[1]})) or "This county"
    else:
        middle_label = "Same ZIP area (" + zip_code[:3] + "xx)"
    return render_template(
        "zip.html", zip_code=zip_code, serves=groups[0],
        area=groups[1], nearby_rows=groups[2], national=groups[3],
        tier_labels=tier_labels, middle_label=middle_label,
        help_type=help_type, filters=filters, when=when,
        unknown_hours_excluded=unknown_hours_excluded,
        nearby=nearby,
        total=sum(len(v) for v in groups.values()))

@app.route("/browse")
@approved_professional_required
def browse():
    db = get_db()
    states_with = db.execute(
        "SELECT state, COUNT(*) AS n FROM resources"
        " WHERE is_national = 0 AND " + public_where()
        + " AND state != '' GROUP BY state ORDER BY state").fetchall()
    return render_template("browse.html", states_with=states_with)


@app.route("/browse/<state>")
@approved_professional_required
def browse_state(state):
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db()
    counties = db.execute(
        "SELECT county, COUNT(*) AS n FROM resources"
        " WHERE state = ? AND is_national = 0 AND " + public_where()
        + " AND county != '' GROUP BY county ORDER BY county",
        (state,)).fetchall()
    resources = db.execute(
        "SELECT * FROM resources WHERE (state = ? OR is_national = 1)"
        " AND " + public_where() + " ORDER BY is_national DESC, county,"
        " city, name", (state,)).fetchall()
    help_type = requested_help_type()
    resources = filter_by_help_type(resources, help_type)
    return render_template(
        "browse_state.html", state=state, counties=counties,
        resources=resources, help_type=help_type)


@app.route("/browse/<state>/<county>")
@approved_professional_required
def browse_county(state, county):
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db()
    cities = db.execute(
        "SELECT city, COUNT(*) AS n FROM resources"
        " WHERE state = ? AND county = ? AND is_national = 0 AND "
        + public_where()
        + " AND city != '' GROUP BY city ORDER BY city",
        (state, county)).fetchall()
    resources = db.execute(
        "SELECT * FROM resources"
        " WHERE ((state = ? AND county = ?) OR is_national = 1)"
        " AND " + public_where()
        + " ORDER BY is_national DESC, city, name",
        (state, county)).fetchall()
    help_type = requested_help_type()
    local = [r for r in resources if not r["is_national"]]
    gaps = county_gaps(db, state, county, local) if local else []
    resources = filter_by_help_type(resources, help_type)
    filters = requested_indepth_filters()
    when = requested_time()
    resources, unknown_hours_excluded = apply_indepth_filters(
        resources, filters, when)
    return render_template(
        "browse_county.html", state=state, county=county, cities=cities,
        resources=resources, help_type=help_type, gaps=gaps,
        filters=filters, when=when,
        unknown_hours_excluded=unknown_hours_excluded)


@app.route("/browse/<state>/<county>/<city>")
@approved_professional_required
def browse_city(state, county, city):
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db()
    resources = db.execute(
        "SELECT * FROM resources"
        " WHERE ((state = ? AND county = ? AND city = ?)"
        " OR is_national = 1) AND " + public_where()
        + " ORDER BY is_national DESC, name",
        (state, county, city)).fetchall()
    help_type = requested_help_type()
    resources = filter_by_help_type(resources, help_type)
    return render_template(
        "browse_city.html", state=state, county=county, city=city,
        resources=resources, help_type=help_type)


@app.route("/resource/<int:resource_id>")
@approved_professional_required
def resource_detail(resource_id):
    db = get_db()
    resource = db.execute(
        "SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if resource is None or resource["status"] not in ("verified", "flagged"):
        return render_template("404.html"), 404
    # Recently viewed lives in this browser session only — never
    # in the database, and it holds listing ids, not client data.
    recent = [i for i in session.get("recent", [])
              if i != resource_id]
    session["recent"] = ([resource_id] + recent)[:10]
    pro = current_professional()
    favorite = db.execute(
        "SELECT id FROM favorites WHERE professional_id = ?"
        " AND resource_id = ?", (pro["id"], resource_id)).fetchone()
    summary = referral_summary(resource)
    return render_template(
        "resource.html", resource=resource, place=place_label(resource),
        is_favorite=favorite is not None, summary=summary,
        summary_quoted=quote(summary), when=requested_time())


@app.route("/resource/<int:resource_id>/report", methods=["GET", "POST"])
@approved_professional_required
def report_resource(resource_id):
    db = get_db()
    resource = db.execute(
        "SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if resource is None:
        return render_template("404.html"), 404
    if request.method == "POST":
        reason = (request.form.get("reason") or "").strip()
        note = (request.form.get("note") or "").strip()
        if not reason:
            flash("Please pick what is wrong.")
            return render_template("report.html", resource=resource)
        pro = current_professional()
        db.execute(
            "INSERT INTO reports (resource_id, reason, note, created_at,"
            " professional_id) VALUES (?, ?, ?, datetime('now'), ?)",
            (resource_id, reason, note[:2000],
             pro["id"] if pro is not None else None))
        db.commit()
        return render_template("report_thanks.html", resource=resource)
    return render_template("report.html", resource=resource)



# ---------------------------------------------------------------------------
# Right Now — the centerpiece
# ---------------------------------------------------------------------------

def _location_args():
    return {
        "zip_code": (request.args.get("zip") or "").strip(),
        "state": (request.args.get("state") or "").strip().upper(),
        "county": (request.args.get("county") or "").strip(),
    }


def _county_options(db):
    return db.execute(
        "SELECT DISTINCT state, county FROM resources"
        " WHERE is_national = 0 AND county != '' AND "
        + public_where() + " ORDER BY state, county").fetchall()


@app.route("/right-now")
@approved_professional_required
def right_now():
    """Real help right now, for one ZIP or county.

    Groups, in the order a professional needs them: winter
    shelters and warming stations, open or answering 24/7, open
    now from published hours, hours not published or not readable
    (shown, never hidden — call), and closed now. Local listings
    rank before linked counties, then nationwide lines. A picked
    ?at= time plans ahead; all times are Eastern.
    """
    db = get_db()
    loc = _location_args()
    situation = (request.args.get("situation") or "").strip()
    if situation in sitmod.SITUATIONS:
        args = {k: v for k, v in (
            ("zip", loc["zip_code"]), ("state", loc["state"]),
            ("county", loc["county"])) if v}
        return redirect(url_for("situation_detail", slug=situation,
                                **args))
    places, label, problem = resolve_location(
        db, loc["zip_code"], loc["state"], loc["county"])
    when = requested_time()
    filters = requested_indepth_filters()
    help_type = requested_help_type()
    category = (request.args.get("category") or "").strip()
    groups = {"winter": [], "always": [], "open": [], "unknown": [],
              "closed": []}
    nearby, scope, gaps = [], {}, []
    unknown_hours_excluded = 0
    if places:
        rows, scope, nearby = listings_for_places(
            db, places,
            include_nearby=request.args.get("nearby") != "0")
        if category in CATEGORIES:
            rows = [r for r in rows if r["category"] == category]
        else:
            category = ""
        rows = filter_by_help_type(rows, help_type)
        # Right Now groups by status itself, so an open-now filter
        # is not applied on top of the groups.
        group_filters = dict(filters, open_now=False)
        rows, unknown_hours_excluded = apply_indepth_filters(
            rows, group_filters, when)
        rows.sort(key=lambda r: (scope.get(r["id"], 2),
                                 (r["name"] or "").lower()))
        for r in rows:
            if is_winter(r):
                groups["winter"].append(r)
            elif is_24_7(r):
                groups["always"].append(r)
            else:
                groups[idmod.resource_open_status(r, when)].append(r)
        if len(places) == 1 and not help_type and not category:
            (county, state), = places
            local = [r for r in listings_for_places(
                db, places, include_nearby=False,
                include_national=False)[0]]
            gaps = county_gaps(db, state, county, local)
    return render_template(
        "right_now.html", places=places, label=label, problem=problem,
        groups=groups, scope=scope, nearby=nearby, gaps=gaps,
        when=when, filters=filters, help_type=help_type,
        category=category, situations=sitmod.SITUATIONS,
        county_options=_county_options(db),
        unknown_hours_excluded=unknown_hours_excluded, **loc)


# ---------------------------------------------------------------------------
# Situation pages
# ---------------------------------------------------------------------------

def _situation_listings(db, situation, places, when):
    """First call, backups, and tomorrow — real listings only.

    Ranked local before linked before nationwide, then 24/7, open,
    unknown (call), closed, then the order of help types in the
    situation. A listing is never repeated across the three lists,
    and a kind with no verified listing stays honestly empty.
    """
    rows, scope, nearby = listings_for_places(db, places)
    used = set()

    def pick(codes, limit):
        candidates = []
        for r in rows:
            if r["id"] in used:
                continue
            code = type_matches(r, codes)
            if code is None or not has_intake_contact(r):
                continue
            candidates.append((scope.get(r["id"], 2),
                               status_rank(r, when),
                               codes.index(code),
                               (r["name"] or "").lower(), r))
        candidates.sort(key=lambda x: x[:4])
        chosen = [x[4] for x in candidates[:limit]]
        used.update(r["id"] for r in chosen)
        return chosen

    first = pick(situation["first_types"], 5)
    backups = pick(situation["backup_types"], 5)
    tomorrow = pick(situation["tomorrow_types"], 5)
    local_first = [r for r in first if scope.get(r["id"]) == 0]
    return {"first": first, "backups": backups, "tomorrow": tomorrow,
            "scope": scope, "nearby": nearby,
            "no_local_first": bool(first) and not local_first,
            "nothing": not first}


@app.route("/situations")
@approved_professional_required
def situations_index():
    return render_template(
        "situations.html", situations=sitmod.SITUATIONS,
        county_options=_county_options(get_db()),
        disclaimer=sitmod.DISCLAIMER, **_location_args())


@app.route("/situations/<slug>")
@approved_professional_required
def situation_detail(slug):
    situation = sitmod.SITUATIONS.get(slug)
    if situation is None:
        return render_template("404.html"), 404
    db = get_db()
    loc = _location_args()
    places, label, problem = resolve_location(
        db, loc["zip_code"], loc["state"], loc["county"])
    when = requested_time()
    found = (_situation_listings(db, situation, places, when)
             if places else None)
    return render_template(
        "situation.html", slug=slug, situation=situation,
        places=places, label=label, problem=problem, found=found,
        when=when, disclaimer=sitmod.DISCLAIMER,
        county_options=_county_options(db), **loc)


@app.route("/situations/<slug>/handout")
@approved_professional_required
def situation_handout(slug):
    situation = sitmod.SITUATIONS.get(slug)
    if situation is None:
        return render_template("404.html"), 404
    db = get_db()
    loc = _location_args()
    places, label, problem = resolve_location(
        db, loc["zip_code"], loc["state"], loc["county"])
    when = requested_time()
    found = (_situation_listings(db, situation, places, when)
             if places else None)
    return render_template(
        "handout_situation.html", slug=slug, situation=situation,
        label=label, problem=problem, found=found, when=when,
        disclaimer=sitmod.DISCLAIMER,
        printed=idmod.now_eastern(),
        large_print=request.args.get("large") == "1")


# ---------------------------------------------------------------------------
# Printable handouts and county cheat sheets
# ---------------------------------------------------------------------------

@app.route("/resource/<int:resource_id>/handout")
@approved_professional_required
def resource_handout(resource_id):
    db = get_db()
    resource = db.execute(
        "SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if resource is None or resource["status"] not in ("verified",
                                                       "flagged"):
        return render_template("404.html"), 404
    return render_template(
        "handout_resource.html", r=resource,
        printed=idmod.now_eastern(),
        large_print=request.args.get("large") == "1")


@app.route("/cheat-sheet/<state>/<county>")
@approved_professional_required
def county_cheat_sheet(state, county):
    """A printable county cheat sheet: the right-now numbers first,
    winter help, then every local listing by kind of help, with
    honest gaps. Date printed on it; domestic violence addresses
    never, exactly as on screen."""
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db()
    places, label, problem = resolve_location(db, "", state, county)
    if not places:
        return render_template("404.html"), 404
    (county, state), = places
    when = requested_time()
    rows, scope, nearby = listings_for_places(db, places)
    local = [r for r in rows if scope.get(r["id"]) == 0]
    help_type = requested_help_type()
    shown = filter_by_help_type(local, help_type)
    by_category = {}
    for r in shown:
        by_category.setdefault(r["category"], []).append(r)
    return render_template(
        "cheat_sheet.html", state=state, county=county, label=label,
        winter=[r for r in rows if is_winter(r)
                and scope.get(r["id"]) < 2],
        always=[r for r in rows if is_24_7(r)],
        by_category=by_category, scope=scope, nearby=nearby,
        gaps=county_gaps(db, state, county, local), when=when,
        help_type=help_type, printed=idmod.now_eastern(),
        disclaimer=sitmod.DISCLAIMER,
        large_print=request.args.get("large") == "1")


# ---------------------------------------------------------------------------
# Saved listings, saved searches, recently viewed
# ---------------------------------------------------------------------------
# Per professional account, listings and search filters only. No
# client name or client information is ever asked for or stored;
# the pages say so where a name is typed.

@app.route("/resource/<int:resource_id>/favorite", methods=["POST"])
@approved_professional_required
def toggle_favorite(resource_id):
    db = get_db()
    pro = current_professional()
    exists = db.execute(
        "SELECT id FROM favorites WHERE professional_id = ?"
        " AND resource_id = ?", (pro["id"], resource_id)).fetchone()
    if exists is not None:
        db.execute("DELETE FROM favorites WHERE id = ?", (exists["id"],))
    elif db.execute("SELECT id FROM resources WHERE id = ? AND "
                    + public_where(), (resource_id,)).fetchone():
        db.execute(
            "INSERT INTO favorites (professional_id, resource_id,"
            " created_at) VALUES (?, ?, datetime('now'))",
            (pro["id"], resource_id))
    db.commit()
    return redirect(safe_next(request.form.get("next"),
                              url_for("saved")))


_SAVED_SEARCH_KEYS = {
    "q", "state", "county", "city", "zip", "category", "audience",
    "help_type", "open_now", "answers_24_7", "same_day", "drop_off",
    "free", "barrier", "referral", "language", "sort", "at",
}


@app.route("/saved-searches", methods=["POST"])
@approved_professional_required
def save_search():
    db = get_db()
    pro = current_professional()
    name = (request.form.get("name") or "").strip()[:80]
    pairs = [(k, v) for k, v in
             parse_qsl(request.form.get("query_string") or "")
             if k in _SAVED_SEARCH_KEYS and v]
    if name and pairs:
        db.execute(
            "INSERT INTO saved_searches (professional_id, name,"
            " query_string, created_at)"
            " VALUES (?, ?, ?, datetime('now'))",
            (pro["id"], name, urlencode(pairs)))
        db.commit()
        flash("Search saved.")
    else:
        flash("Give the search a name first. Do not put a client's "
              "name or information in it.")
    return redirect(url_for("saved"))


@app.route("/saved-searches/<int:search_id>/delete", methods=["POST"])
@approved_professional_required
def delete_saved_search(search_id):
    db = get_db()
    pro = current_professional()
    db.execute(
        "DELETE FROM saved_searches WHERE id = ?"
        " AND professional_id = ?", (search_id, pro["id"]))
    db.commit()
    return redirect(url_for("saved"))


@app.route("/saved")
@approved_professional_required
def saved():
    db = get_db()
    pro = current_professional()
    favorites = db.execute(
        "SELECT r.* FROM favorites f JOIN resources r"
        " ON r.id = f.resource_id WHERE f.professional_id = ? AND r."
        + public_where() + " ORDER BY r.state, r.county, r.name",
        (pro["id"],)).fetchall()
    searches = db.execute(
        "SELECT * FROM saved_searches WHERE professional_id = ?"
        " ORDER BY created_at DESC", (pro["id"],)).fetchall()
    recent = []
    for resource_id in session.get("recent", []):
        row = db.execute(
            "SELECT * FROM resources WHERE id = ? AND " + public_where(),
            (resource_id,)).fetchone()
        if row is not None:
            recent.append(row)
    return render_template("saved.html", favorites=favorites,
                           searches=searches, recent=recent)


@app.route("/provider-correction", methods=["GET", "POST"])
def provider_correction():
    """An organization asks for a correction; the owner reviews it
    by hand. This is not a claimed listing: nothing changes on the
    site from this form, no directory data is shown here, and no
    account is created."""
    if request.method == "POST":
        if (request.form.get("website_hp") or "").strip():
            return render_template("correction_thanks.html")
        organization = (request.form.get("organization") or "").strip()
        correction = (request.form.get("correction") or "").strip()
        if not organization or not correction:
            flash("Please name the organization and what should change.")
            return render_template("correction.html")
        db = get_db()
        db.execute(
            "INSERT INTO correction_requests (organization, county,"
            " state, contact_email, correction, source_url, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, datetime('now'))",
            (organization[:200],
             (request.form.get("county") or "").strip()[:80],
             (request.form.get("state") or "").strip().upper()[:2],
             (request.form.get("contact_email") or "").strip()[:200],
             correction[:3000],
             (request.form.get("source_url") or "").strip()[:500]))
        db.commit()
        return render_template("correction_thanks.html")
    return render_template("correction.html")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how_it_works.html")


# ---------------------------------------------------------------------------
# Professional sign-up and log-in
# ---------------------------------------------------------------------------

@app.route("/signup", methods=["GET", "POST"])
def pro_signup():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        organization = (request.form.get("organization") or "").strip()
        work_email = (request.form.get("work_email") or "").strip().lower()
        role = (request.form.get("role") or "").strip()
        password = request.form.get("password") or ""
        if not name or not organization or not work_email or not role \
                or not password:
            flash("Please fill in every field.")
            return render_template("signup.html")
        if len(password) < 8:
            flash("Please choose a password of at least 8 characters.")
            return render_template("signup.html")
        if "@" not in work_email:
            flash("Please enter a real work email address.")
            return render_template("signup.html")
        db = get_db()
        existing = db.execute(
            "SELECT id FROM professionals WHERE work_email = ?",
            (work_email,)).fetchone()
        if existing is not None:
            flash("That email already has a request. Try logging in.")
            return render_template("signup.html")
        db.execute(
            "INSERT INTO professionals (name, organization, work_email,"
            " role, password_hash, approved, created_at)"
            " VALUES (?, ?, ?, ?, ?, 0, datetime('now'))",
            (name, organization, work_email, role,
             generate_password_hash(password)))
        db.commit()
        return render_template("signup_thanks.html", name=name)
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def pro_login():
    if request.method == "POST":
        work_email = (request.form.get("work_email") or "").strip().lower()
        password = request.form.get("password") or ""
        db = get_db()
        key = (request.remote_addr or "", work_email)
        if login_paused(key):
            flash("Too many failed log-ins. Please wait 15 minutes "
                  "and try again.")
            return render_template("login.html")
        pro = db.execute(
            "SELECT * FROM professionals WHERE work_email = ?",
            (work_email,)).fetchone()
        if pro is None or not check_password_hash(
                pro["password_hash"], password):
            note_login_failure(key)
            flash("Wrong email or password.")
            return render_template("login.html")
        if not pro["approved"]:
            flash("Your request is still waiting for approval. "
                  "The owner reviews every request by hand.")
            return render_template("login.html")
        session["professional_id"] = pro["id"]
        session["professional_name"] = pro["name"]
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/logout")
def pro_logout():
    session.clear()
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Admin — Melanie only
# ---------------------------------------------------------------------------

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password") or ""
        owner_password = os.environ.get("ADMIN_PASSWORD", "")
        ok = False
        if owner_password and hmac.compare_digest(password, owner_password):
            ok = True
        elif demo_logins_enabled() and password == DEMO_ADMIN_PASSWORD:
            ok = True
        key = (request.remote_addr or "", "admin")
        if login_paused(key):
            flash("Too many failed log-ins. Please wait 15 minutes.")
            return render_template("admin_login.html")
        if ok:
            session["is_admin"] = True
            return redirect(url_for("admin"))
        note_login_failure(key)
        flash("Wrong password.")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin():
    db = get_db()
    import check_resources
    check_state = check_resources.check_status(db=db)
    resources = db.execute(
        "SELECT * FROM resources ORDER BY state, county, city, name"
        ).fetchall()
    reports = db.execute(
        "SELECT r.*, res.name AS resource_name FROM reports r"
        " LEFT JOIN resources res ON res.id = r.resource_id"
        " ORDER BY r.handled, r.created_at DESC").fetchall()
    checks = db.execute(
        "SELECT * FROM resource_checks ORDER BY checked_at DESC LIMIT 20"
        ).fetchall()
    counts = db.execute(
        "SELECT status, COUNT(*) AS n FROM resources GROUP BY status"
        ).fetchall()
    pending = db.execute(
        "SELECT * FROM professionals WHERE approved = 0"
        " ORDER BY created_at").fetchall()
    approved_pros = db.execute(
        "SELECT * FROM professionals WHERE approved = 1"
        " ORDER BY name").fetchall()
    removed = db.execute(
        "SELECT * FROM resources WHERE status = 'removed'"
        " ORDER BY name").fetchall()
    removed_log = db.execute(
        "SELECT * FROM removed_log ORDER BY removed_at DESC LIMIT 50"
        ).fetchall()
    candidates = db.execute(
        "SELECT * FROM new_candidates ORDER BY reviewed, created_at DESC"
        ).fetchall()
    return render_template(
        "admin.html", resources=resources, reports=reports,
        checks=checks, counts={row["status"]: row["n"] for row in counts},
        pending=pending, approved_pros=approved_pros,
        removed=removed, removed_log=removed_log,
        candidates=candidates, check_state=check_state,
        using_turso=dbmod.using_turso())


@app.route("/admin/resource/<int:resource_id>/remove", methods=["POST"])
@admin_required
def admin_resource_remove(resource_id):
    """Owner removes a listing by hand — for example when a
    professional reports the phone disconnected or the place
    closed. The row stays, and the removal is logged so the
    listing can come back if the place reopens."""
    db = get_db()
    row = db.execute("SELECT * FROM resources WHERE id = ?",
                     (resource_id,)).fetchone()
    if row is None:
        return redirect(url_for("admin"))
    reason = (request.form.get("reason") or "").strip() \
        or "Removed by owner"
    db.execute("UPDATE resources SET status = 'removed',"
               " consecutive_failures = 0 WHERE id = ?", (resource_id,))
    existing = db.execute(
        "SELECT id FROM removed_log WHERE resource_id = ?"
        " AND restored_at IS NULL", (resource_id,)).fetchone()
    if existing is None:
        db.execute(
            "INSERT INTO removed_log (resource_id, name, reason,"
            " removed_at) VALUES (?, ?, ?, date('now'))",
            (resource_id, row["name"], reason))
    audit(db, "listing removed", resource_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/resource/<int:resource_id>/restore", methods=["POST"])
@admin_required
def admin_resource_restore(resource_id):
    """Owner puts a removed listing back on the public list."""
    db = get_db()
    db.execute("UPDATE resources SET status = 'verified',"
               " consecutive_failures = 0 WHERE id = ?",
               (resource_id,))
    db.execute(
        "UPDATE removed_log SET restored_at = date('now')"
        " WHERE resource_id = ? AND restored_at IS NULL",
        (resource_id,))
    audit(db, "listing restored", resource_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/candidate/add", methods=["POST"])
@admin_required
def admin_candidate_add():
    db = get_db()
    name = (request.form.get("name") or "").strip()
    if not name:
        return redirect(url_for("admin"))
    import check_resources
    check_resources.add_candidate(
        db,
        name=name,
        category=(request.form.get("category") or "other").strip(),
        city=(request.form.get("city") or "").strip(),
        county=(request.form.get("county") or "").strip(),
        state=(request.form.get("state") or "").strip().upper(),
        source_url=(request.form.get("source_url") or "").strip(),
        notes=(request.form.get("notes") or "").strip())
    return redirect(url_for("admin"))


@app.route("/admin/candidate/<int:candidate_id>/reviewed",
           methods=["POST"])
@admin_required
def admin_candidate_reviewed(candidate_id):
    db = get_db()
    db.execute("UPDATE new_candidates SET reviewed = 1 WHERE id = ?",
               (candidate_id,))
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/approve", methods=["POST"])
@admin_required
def admin_pro_approve(pro_id):
    db = get_db()
    db.execute("UPDATE professionals SET approved = 1 WHERE id = ?",
               (pro_id,))
    audit(db, "account approved", pro_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/reject", methods=["POST"])
@admin_required
def admin_pro_reject(pro_id):
    db = get_db()
    db.execute("DELETE FROM professionals WHERE id = ?", (pro_id,))
    audit(db, "account rejected", pro_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/paid", methods=["POST"])
@admin_required
def admin_pro_paid(pro_id):
    """Owner marks an approved account paid, so the account can
    use the directory. Payment alone never activates an account;
    Melanie does this by hand."""
    db = get_db()
    db.execute("UPDATE professionals SET paid = 1 WHERE id = ?",
               (pro_id,))
    audit(db, "account marked paid", pro_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/unpaid", methods=["POST"])
@admin_required
def admin_pro_unpaid(pro_id):
    """Owner marks an account unpaid — for example when an
    subscription lapses. The account keeps its
    approval but can no longer see any resource."""
    db = get_db()
    db.execute("UPDATE professionals SET paid = 0 WHERE id = ?",
               (pro_id,))
    audit(db, "account marked unpaid", pro_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/report/<int:report_id>/handled", methods=["POST"])
@admin_required
def admin_report_handled(report_id):
    db = get_db()
    db.execute("UPDATE reports SET handled = 1 WHERE id = ?",
               (report_id,))
    audit(db, "report handled", report_id)
    db.commit()
    return redirect(url_for("admin"))



@app.route("/admin/data-quality")
@admin_required
def admin_data_quality():
    """What is missing, county by county: hours, barriers, referral
    rules, winter season confirmation, trust method. Plus provider
    correction requests and the admin action log. Counts come from
    the listings themselves, so this is the data work list."""
    db = get_db()
    state = (request.args.get("state") or "").strip().upper()
    rows = db.execute(
        "SELECT * FROM resources WHERE is_national = 0 AND "
        + public_where()
        + (" AND state = ?" if state in STATES else "")
        + " ORDER BY state, county",
        (state,) if state in STATES else ()).fetchall()
    counties = {}
    for r in rows:
        c = counties.setdefault((r["state"], r["county"]), {
            "total": 0, "no_hours": 0, "unreadable_hours": 0,
            "no_barriers": 0, "no_referral": 0, "no_method": 0,
            "winter": 0, "winter_unconfirmed": 0, "no_phone": 0})
        c["total"] += 1
        if not (r["hours"] or "").strip():
            c["no_hours"] += 1
        elif idmod.parse_hours(r["hours"]) is None:
            c["unreadable_hours"] += 1
        if not idmod.barriers_of(r):
            c["no_barriers"] += 1
        if not idmod.referral_accepts_of(r):
            c["no_referral"] += 1
        if not (idmod.field(r, "check_method") or ""):
            c["no_method"] += 1
        if not (r["phone"] or "").strip():
            c["no_phone"] += 1
        if is_winter(r):
            c["winter"] += 1
            if not idmod.season_confirmed(r):
                c["winter_unconfirmed"] += 1
    corrections = db.execute(
        "SELECT * FROM correction_requests"
        " ORDER BY reviewed, created_at DESC LIMIT 100").fetchall()
    actions = db.execute(
        "SELECT * FROM admin_actions ORDER BY created_at DESC, id DESC"
        " LIMIT 100").fetchall()
    return render_template(
        "admin_quality.html", counties=sorted(counties.items()),
        state=state if state in STATES else "",
        corrections=corrections, actions=actions)


@app.route("/admin/correction/<int:correction_id>/reviewed",
           methods=["POST"])
@admin_required
def admin_correction_reviewed(correction_id):
    db = get_db()
    db.execute("UPDATE correction_requests SET reviewed = 1"
               " WHERE id = ?", (correction_id,))
    audit(db, "correction reviewed", correction_id)
    db.commit()
    return redirect(url_for("admin_data_quality"))


@app.route("/admin/export/<state>/<county>.csv")
@admin_required
def admin_export_county(state, county):
    """One county as CSV, owner only. A professional CSV would be
    a scraping door around the paid directory, so export stays
    with Melanie; professionals get printable cheat sheets.
    Domestic violence addresses are blank here too."""
    state = state.upper()
    db = get_db()
    rows = db.execute(
        "SELECT * FROM resources WHERE state = ? AND county = ?"
        " AND " + public_where() + " ORDER BY category, name",
        (state, county)).fetchall()
    fields = ["name", "category", "help_types", "phone", "website",
              "address", "city", "county", "state", "zip", "hours",
              "eligibility", "what_to_bring", "intake_how",
              "intake_hours", "cost", "languages", "accessibility",
              "last_checked", "source"] + idmod.INDEPTH_FIELDS
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    for r in rows:
        row = {f: (idmod.field(r, f) or "") for f in fields}
        row["help_types"] = ",".join(htmod.help_type_list(r))
        if not can_show_address(r):
            row["address"] = ""
        writer.writerow(row)
    audit(db, "county CSV export", "%s, %s" % (county, state))
    db.commit()
    return Response(
        out.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition":
                 "attachment; filename=verified-aid-%s-%s.csv"
                 % (state.lower(), re.sub(r"[^a-z0-9]+", "-",
                                          county.lower()))})


@app.route("/admin/run-check", methods=["POST"])
@admin_required
def admin_run_check():
    try:
        import check_resources
    except ImportError:
        flash("Checker not installed yet.")
        return redirect(url_for("admin"))
    try:
        result = check_resources.start_check()
    except Exception:
        # A checker problem must never take the admin page down.
        flash("The daily check could not start. Nothing was changed; "
              "please try again in a minute.")
        return redirect(url_for("admin"))
    if not result["started"]:
        flash("A daily check is already running: %(checked)d of "
              "%(total)d listings checked so far." % result)
    elif result["status"] == "failed":
        flash("The daily check could not start. The Admin page shows "
              "what happened.")
    else:
        flash("Daily check started in the background. You can keep "
              "using Verified Aid; refresh Admin to see the progress.")
    return redirect(url_for("admin"))


# ---------------------------------------------------------------------------
# Search engines: robots.txt and sitemap
# ---------------------------------------------------------------------------

def _site_url():
    return (request.url_root or "https://verified-aid.onrender.com"
            ).rstrip("/")


@app.route("/googled9f5c351498206b7.html")
def google_site_verification():
    # Google Search Console ownership file. Must stay in place.
    return Response(
        "google-site-verification: googled9f5c351498206b7.html",
        mimetype="text/html")


@app.route("/robots.txt")
def robots_txt():
    # Public pages only. The directory, situations, handouts,
    # saved lists, and admin are never for search engines.
    private = ("search", "browse", "zip", "resource", "right-now",
               "situations", "cheat-sheet", "saved", "saved-searches",
               "admin", "subscription")
    body = "User-agent: *\nAllow: /\n" + "".join(
        "Disallow: /%s\n" % p for p in private)
    return Response(body + "Sitemap: %s/sitemap.xml\n" % _site_url(),
                    mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    # Only public pages. Resource and browse pages are never
    # listed — the directory is for approved professionals only,
    # and search engines must not be able to reach a listing.
    urls = [
        url_for("index", _external=True),
        url_for("how_it_works", _external=True),
        url_for("preview", _external=True),
        url_for("subscribe", _external=True),
        url_for("pro_signup", _external=True),
        url_for("pro_login", _external=True),
        url_for("provider_correction", _external=True),
    ]
    today = datetime.date.today().isoformat()
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        body.append("<url><loc>%s</loc><lastmod>%s</lastmod></url>"
                    % (url, today))
    body.append("</urlset>")
    return Response("\n".join(body), mimetype="application/xml")


@app.errorhandler(404)
def page_not_found(_exc):
    return render_template("404.html"), 404


if __name__ == "__main__":
    # use_reloader=False: the auto-reloader restarts the server when a
    # file changes, which can kill a request mid-click (and doubles
    # the processes holding the SQLite file open). The debugger's
    # error pages still work without it.
    app.run(debug=True, use_reloader=False)
