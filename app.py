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
page. An account can also carry a paid-through date: past that
date the account turns off by itself, the same as unpaid, until
the owner sets a new date or clears it. No date means the
account stays on while it is marked paid. Melanie's prices and
the separate individual and organization Stripe payment links
live in config.py. A checkout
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
import json
import datetime
import hmac
import io
import os
import re
import threading
import time
from urllib.parse import parse_qsl, quote, urlencode, urlsplit
from functools import wraps

from flask import (
    Flask, flash, g, redirect, render_template, request,
    Response, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from markupsafe import Markup

import config
import db as dbmod
import help_types as htmod
import indepth as idmod
import seed as seedmod
import situations as sitmod
import geo
import onscene as osmod
import search_quality as sqmod
import smart_search as ssmod
import nationwide as nwmod
import safe_spaces as spmod
import claim_it as cimod
import funding_watch as fwmod
import deadlines as dlmod
import rides as ridesmod
import upgrades as upmod
import frontline as flmod
import mode_tools as mtmod
import official_forms as ofmod
import followup_email
import password_reset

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

# Demo logins, local testing only: ALLOW_DEMO_LOGINS=1 AND the
# local SQLite file. They can never exist against Turso (the live
# database), even if the flag were set on the host by mistake.
DEMO_ADMIN_PASSWORD = "admin123"

CATEGORIES = config.CATEGORIES
STATES = config.STATES
AUDIENCES = config.AUDIENCES
HELP_TYPES = config.HELP_TYPES


DEMO_CLIENT_EMAIL = "test@test.com"
DEMO_CLIENT_PASSWORD = "test123"


def demo_logins_enabled():
    """True only for local testing: the explicit flag is set and
    the app is on the local SQLite file, never Turso/live."""
    return (os.environ.get("ALLOW_DEMO_LOGINS") == "1"
            and not dbmod.using_turso())


def ensure_demo_client(db):
    """Seed Melanie's built-in local test client, idempotently.

    Fresh local zips build a fresh database, so her hand-made test
    account kept vanishing. With ALLOW_DEMO_LOGINS=1 (local SQLite
    only) this creates -- or repairs -- one approved + paid test
    professional so she can log in as a client right away. Without
    the flag, or on Turso, it does nothing at all. Returns True
    when the account is in place.
    """
    if not demo_logins_enabled():
        return False
    fields = ("Test Client", "Test", DEMO_CLIENT_EMAIL,
              "Social worker", generate_password_hash(
                  DEMO_CLIENT_PASSWORD))
    row = db.execute(
        "SELECT id FROM professionals WHERE work_email = ?",
        (DEMO_CLIENT_EMAIL,)).fetchone()
    if row is None:
        db.execute(
            "INSERT INTO professionals (name, organization,"
            " work_email, role, password_hash, approved, paid,"
            " created_at) VALUES (?, ?, ?, ?, ?, 1, 1,"
            " datetime('now'))", fields)
    else:
        db.execute(
            "UPDATE professionals SET name = ?, organization = ?,"
            " role = ?, password_hash = ?, approved = 1, paid = 1"
            " WHERE work_email = ?",
            (fields[0], fields[1], fields[3], fields[4],
             DEMO_CLIENT_EMAIL))
    db.commit()
    return True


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
            last_error TEXT,
            sweep_next_id INTEGER DEFAULT 0,
            sweep_from INTEGER DEFAULT 0,
            sweep_to INTEGER DEFAULT 0,
            new_from INTEGER DEFAULT 0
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
            paid_through TEXT,
            free_until TEXT,
            nonprofit_requested INTEGER DEFAULT 0,
            nonprofit_name TEXT,
            nonprofit_link TEXT,
            nonprofit_about TEXT,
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
        CREATE TABLE IF NOT EXISTS place_suggestions (
            id INTEGER PRIMARY KEY,
            place_name TEXT NOT NULL,
            city TEXT,
            county TEXT,
            state TEXT,
            help_kind TEXT NOT NULL,
            phone TEXT,
            website TEXT,
            notes TEXT,
            suggested_by_id INTEGER,
            suggested_by_name TEXT,
            suggested_by_email TEXT,
            created_at TEXT,
            handled INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS admin_actions (
            id INTEGER PRIMARY KEY,
            action TEXT NOT NULL,
            detail TEXT,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS listing_snapshots (
            listing_key TEXT PRIMARY KEY,
            data TEXT NOT NULL,
            updated_at TEXT
        );
        CREATE TABLE IF NOT EXISTS listing_changes (
            id INTEGER PRIMARY KEY,
            listing_key TEXT,
            resource_id INTEGER,
            kind TEXT,
            name TEXT,
            county TEXT,
            state TEXT,
            category TEXT,
            field TEXT,
            old_value TEXT,
            new_value TEXT,
            summary TEXT,
            detected_at TEXT
        );
        CREATE TABLE IF NOT EXISTS community_questions (
            id INTEGER PRIMARY KEY,
            question TEXT NOT NULL,
            answer TEXT,
            category TEXT,
            situation TEXT,
            county TEXT,
            state TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT,
            published_at TEXT
        );
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY,
            professional_id INTEGER,
            name TEXT NOT NULL,
            organization TEXT,
            role TEXT,
            rating INTEGER NOT NULL,
            review TEXT NOT NULL,
            created_at TEXT,
            approved INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS archived_members (
            id INTEGER PRIMARY KEY,
            original_id INTEGER,
            name TEXT NOT NULL,
            organization TEXT NOT NULL,
            work_email TEXT NOT NULL,
            role TEXT NOT NULL,
            approved INTEGER DEFAULT 0,
            paid INTEGER DEFAULT 0,
            paid_through TEXT,
            created_at TEXT,
            archived_at TEXT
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
    # The daily checker's sweep columns (Dec 24, 2026): where
    # the slice-a-day sweep left off, this run's slice, and the
    # id new listings start above. A state table made before
    # then gains them here; the checker adds them too, so the
    # admin page can read the state either way.
    check_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(resource_check_state)").fetchall()}
    for column in ("sweep_next_id", "sweep_from", "sweep_to",
                   "new_from"):
        if column not in check_columns:
            db.execute("ALTER TABLE resource_check_state ADD COLUMN"
                       " %s INTEGER DEFAULT 0" % column)
    db.commit()
    # Migration for databases created before paid access existed:
    # professional accounts gain a paid flag, defaulting to unpaid.
    pro_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(professionals)").fetchall()}
    if "paid" not in pro_columns:
        db.execute("ALTER TABLE professionals ADD COLUMN paid"
                   " INTEGER DEFAULT 0")
    # Migration for databases created before subscription end
    # dates existed: an account can carry the date it is paid
    # through. Empty means no end date — the account stays on
    # while it is marked paid, exactly like before.
    if "paid_through" not in pro_columns:
        db.execute("ALTER TABLE professionals ADD COLUMN"
                   " paid_through TEXT")
    # Migration for databases created before the free first days
    # existed (Dec 30, 2026): when an account is approved it gets
    # 7 free days, and this column holds the last free day. Empty
    # means the account never had free days — every account that
    # was already here stays exactly as it was, with no free days
    # added to it.
    if "free_until" not in pro_columns:
        db.execute("ALTER TABLE professionals ADD COLUMN"
                   " free_until TEXT")
    db.commit()
    # Migration for databases created before nonprofit free
    # membership requests existed (Jan 1, 2027): a sign up can
    # ask for a free membership as a nonprofit, and the request
    # rides on the account itself — the nonprofit's name, its
    # website or Facebook link, and their own words about what
    # they do — so Melanie reads it right on the account in
    # admin when she reviews the sign up. Asking changes
    # nothing by itself: the account is still approved by hand
    # and only gets in when she marks it paid, the same as
    # every other account. There is no separate way in.
    for column, ddl in (
            ("nonprofit_requested",
             " nonprofit_requested INTEGER DEFAULT 0"),
            ("nonprofit_name", " nonprofit_name TEXT"),
            ("nonprofit_link", " nonprofit_link TEXT"),
            ("nonprofit_about", " nonprofit_about TEXT")):
        if column not in pro_columns:
            db.execute("ALTER TABLE professionals ADD COLUMN"
                       + ddl)
    db.commit()
    # Once-only log-in email markers. Accounts that are already
    # approved are marked existing here and are never
    # backfilled; see followup_email.py.
    followup_email.ensure_schema_and_baseline(db)
    # Password reset links (Dec 22, 2026): one-time, one hour,
    # stored hashed. See password_reset.py.
    password_reset.ensure_schema(db)
    # Which professional reported a problem, when known, so the
    # owner can ask a follow-up. Never client information.
    report_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(reports)").fetchall()}
    if "professional_id" not in report_columns:
        db.execute("ALTER TABLE reports ADD COLUMN"
                   " professional_id INTEGER")
    # Indexes for the searches professionals actually run: ZIP,
    # county, category, and status first. Safe on SQLite and Turso.
    # The name index is for the preview page: its sample listings
    # are looked up by exact name, and without an index each of
    # those lookups walked the whole directory.
    for statement in (
            "CREATE INDEX IF NOT EXISTS idx_resources_status_zip"
            " ON resources (status, zip)",
            "CREATE INDEX IF NOT EXISTS idx_resources_place"
            " ON resources (status, state, county, city)",
            "CREATE INDEX IF NOT EXISTS idx_resources_category"
            " ON resources (status, category)",
            "CREATE INDEX IF NOT EXISTS idx_resources_name"
            " ON resources (name)",
            "CREATE INDEX IF NOT EXISTS idx_favorites_pro"
            " ON favorites (professional_id)",
            "CREATE INDEX IF NOT EXISTS idx_saved_searches_pro"
            " ON saved_searches (professional_id)",
            "CREATE INDEX IF NOT EXISTS idx_listing_changes_place"
            " ON listing_changes (state, county, detected_at)",
            "CREATE INDEX IF NOT EXISTS idx_community_questions_status"
            " ON community_questions (status, published_at)"):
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
    ensure_demo_client(db)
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
    es = es_active()
    return {
        "categories": (esmod.CATEGORIES_ES if es else CATEGORIES),
        "states": STATES,
        "can_show_address": can_show_address,
        "has_intake_contact": has_intake_contact,
        "audience_names": (_es_audience_names if es
                           else audience_names),
        "audiences": (esmod.AUDIENCES_ES if es else AUDIENCES),
        "help_types": es_help_types(),
        "help_type_names": (_es_help_type_names if es
                            else help_type_names),
        "tel_link": tel_link,
        "is_pro": pro is not None,
        "pro_can_use": pro_can_use_directory(pro),
        # The free-days note is only for accounts living on
        # their free days. A paid account never sees it, even
        # if some free days are still on its row.
        "pro_free_days_left": (pro_free_days_left(pro)
                               if pro is not None
                               and not pro_is_paid(pro) else 0),
        "pro_name": (pro["name"] if pro is not None
                     else session.get("professional_name") or ""),
        "category_name": lambda code: (
            esmod.CATEGORIES_ES if es else CATEGORIES).get(
                code, "Otra ayuda" if es else "Other help"),
        "state_name": lambda code: STATES.get(code, code),
        "using_turso": dbmod.using_turso(),
        "barrier_defs": _es_barrier_defs(),
        "referral_sources": (esmod.REFERRAL_SOURCES_ES if es
                             else idmod.REFERRAL_SOURCES),
        "barrier_rows": _es_barrier_rows,
        "barriers_of": idmod.barriers_of,
        "referral_accepts_of": idmod.referral_accepts_of,
        "open_label": _es_open_label,
        "open_status": idmod.resource_open_status,
        "is_24_7": is_24_7,
        "trust_label": _es_trust_label,
        "season_label": _es_season_label,
        "season_confirmed": idmod.season_confirmed,
        "is_winter": is_winter,
        "stale_days": idmod.stale_days,
        "county_label": _es_county_label,
        "directions_url": directions_url,
        "professions": (esmod.PROFESSIONS_ES if es else PROFESSIONS),
        "t": t,
        "ui_language": ui_language(),
        "eastern_now": idmod.now_eastern(),
        "rides": es_rides_module(),
        "safe_url": safe_url,
        "source_date_label": _es_source_date_label,
        "distance_text": _es_distance_text,
        "distance_note": (esmod.DISTANCE_NOTE_ES if es
                          else geo.DISTANCE_NOTE),
        "is_homeless_result": upmod.is_homeless_result,
        "routing_label": _es_routing_label,
        "no_paid_placement": localize(upmod.NO_PAID_PLACEMENT),
        "correction_sla": localize(upmod.CORRECTION_SLA),
        "contact_email": contact_email(),
        "call_script": _es_call_script,
        "place_options": place_options,
        "place_datalist_once": place_datalist_once,
    }


def public_where():
    """Only verified or flagged resources are shown to the public.

    A flagged listing stays visible — the daily check never
    takes a listing off the public list. Only the owner removes
    one, by hand, after re-checking it.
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
                                 "zip", "distance") else "",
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
    """Explicit sorts. Distance is handled by distance_sort_rows,
    which needs an origin ZIP and protects hidden listings."""
    if sort == "open_now":
        return sorted(rows, key=lambda r: (
            status_rank(r, when), (r["name"] or "").lower()))
    if sort == "last_checked":
        def checked(r):
            try:
                return datetime.date.fromisoformat(
                    str(r["last_checked"] or "")[:10]).toordinal()
            except ValueError:
                return 0
        return sorted(rows, key=lambda r: (
            -checked(r), (r["name"] or "").lower()))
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
                        include_national=True, origin_zip=""):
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
    if origin_zip and include_nearby:
        sql, p = radius_clause(origin_zip)
        if sql:
            clauses.append(sql); params += p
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


def _split_location(text, state=""):
    """('Eden', 'NC') from 'Eden, NC'; strips a trailing County."""
    text = (text or "").strip().strip(",")
    m = re.search(r"[, ]\s*([A-Za-z]{2})\.?$", text)
    if m and m.group(1).upper() in STATES and len(text) > 3:
        state = m.group(1).upper()
        text = text[:m.start()].strip().strip(",")
    if text.lower().endswith(" county"):
        text = text[:-7].strip()
    return text, (state or "").strip().upper()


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
    # One box: ZIP above, or a city name, or a county (Melanie
    # Dec 10, 2026). "Eden", "Eden, NC", "Rockingham",
    # "Rockingham County" all work; state narrows when given.
    if county:
        county, state = _split_location(county, state)
        where, params = "", []
        if state in STATES:
            where, params = " AND state = ?", [state]
        rows = db.execute(
            "SELECT DISTINCT county, state FROM resources"
            " WHERE lower(county) = lower(?) AND is_national = 0"
            + where + " AND " + public_where(),
            [county] + params).fetchall()
        if rows:
            places = {(r["county"], r["state"]) for r in rows}
            label = ", ".join(county_label(c, s)
                               for c, s in sorted(places))
            return places, label, ""
        rows = db.execute(
            "SELECT DISTINCT county, state, city FROM resources"
            " WHERE lower(city) = lower(?) AND is_national = 0"
            " AND county != ''" + where + " AND " + public_where(),
            [county] + params).fetchall()
        if rows:
            places = {(r["county"], r["state"]) for r in rows}
            return places, "%s (%s)" % (
                rows[0]["city"], ", ".join(
                    county_label(c, s) for c, s in sorted(places))), ""
        return set(), county, (
            "No verified listings found for %s yet. Check the "
            "spelling, try the county or ZIP, or call 211." % county)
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
        gaps.append({"code": code,
                     "label": (_ES_TEXT.get(label, label)
                               if es_active() else label),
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
    if es_active():
        return _referral_summary_es(resource)
    lines = [resource["name"],
             "%s — %s" % (CATEGORIES.get(resource["category"],
                                         "Other help"),
                          place_label(resource))]
    if resource["phone"]:
        lines.append("Phone: " + resource["phone"])
    after = idmod.field(resource, "after_hours_phone")
    if after:
        lines.append("After hours: " + after)
    if safe_url(resource["website"]):
        lines.append("Website: " + safe_url(resource["website"]))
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
    lines.append("Verified Aid: " + upmod.source_date_label(resource)
                 + " Call to confirm.")
    return "\n".join(lines)


def _referral_summary_es(resource):
    """The referral summary in Spanish: same published fields,
    same address rule, Spanish labels."""
    lines = [resource["name"],
             "%s — %s" % (esmod.CATEGORIES_ES.get(
                 resource["category"], "Otra ayuda"),
                 place_label(resource))]
    if resource["phone"]:
        lines.append("Teléfono: " + resource["phone"])
    after = idmod.field(resource, "after_hours_phone")
    if after:
        lines.append("Fuera de horario: " + after)
    if safe_url(resource["website"]):
        lines.append("Sitio web: " + safe_url(resource["website"]))
    if can_show_address(resource):
        lines.append("Dirección: %s, %s %s %s" % (
            resource["address"], resource["city"] or "",
            resource["state"] or "", resource["zip"] or ""))
    if resource["hours"]:
        lines.append("Horario: " + resource["hours"])
    if idmod.field(resource, "last_intake"):
        lines.append("Última admisión: "
                     + idmod.field(resource, "last_intake"))
    for label, name in (("Quién puede usarlo", "eligibility"),
                        ("Qué llevar", "what_to_bring"),
                        ("Cómo funciona la admisión", "intake_how")):
        if resource[name]:
            lines.append("%s: %s" % (label, resource[name]))
    for label, name in (("Temporada", "season_dates"),
                        ("Regla de temperatura", "temp_threshold"),
                        ("Registro", "check_in_time"),
                        ("Puntos de recogida / transporte",
                         "pickup_points")):
        if idmod.field(resource, name):
            lines.append("%s: %s" % (label,
                                     idmod.field(resource, name)))
    if idmod.season_label(resource):
        lines.append(_es_season_label(resource))
    lines.append("Verified Aid: " + _es_source_date_label(resource)
                 + " Llame para confirmar.")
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
# P0/P1 calm helpers: distance, routing, plain call words
# ---------------------------------------------------------------------------
# Melanie, Dec 10 2026: user friendly, as easy as possible, not a
# mess, not chaotic, but more info than any other site. So the
# surface stays small (Tonight / Search / Situations / More) and
# depth lives behind one tap or a details expander.

ZIP_RADIUS_MILES = 35
SEARCH_PAGE_SIZE = 25
PRINT_EXPIRY_DAYS = 30


def contact_email():
    """Only a real monitored address the owner configured."""
    value = (os.environ.get("VERIFIED_AID_CONTACT") or "").strip()
    return value if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value) else ""


def safe_url(url):
    """An http/https URL with a host, or "". Listing data must never
    become a javascript: or data: href."""
    value = str(url or "").strip()
    if not value or any(c.isspace() or ord(c) < 32 for c in value):
        return ""
    try:
        parts = urlsplit(value)
    except ValueError:
        return ""
    return value if parts.scheme in ("http", "https") and parts.netloc else ""


def distance_text(resource, origin_zip=""):
    if not origin_zip or resource is None:
        return ""
    try:
        if resource["is_national"]:
            return ""
    except (KeyError, IndexError, TypeError):
        pass
    if geo.is_distance_hidden(resource):
        return ""
    miles = geo.distance_miles(origin_zip, resource)
    if miles is None:
        return "Distance unknown — ZIP not in the Census data"
    return geo.format_miles(miles)


def distance_sort_rows(rows, origin_zip):
    """Hidden first in prior order, known nearest, unknown, national.

    Domestic-violence / hidden-address listings get no distance and
    are never buried at the bottom of a crisis list for lacking one.
    """
    rows = list(rows)
    if not origin_zip or geo.zip_centroid(origin_zip) is None:
        return rows
    hidden, known, unknown, national = [], [], [], []
    for i, r in enumerate(rows):
        if r["is_national"]:
            national.append(r)
        elif geo.is_distance_hidden(r):
            hidden.append(r)
        else:
            miles = geo.distance_miles(origin_zip, r)
            (known if miles is not None else unknown).append(
                (miles if miles is not None else 0, i, r))
    known.sort(key=lambda x: (x[0], x[1]))
    return hidden + [r for _, _, r in known] + [r for _, _, r in unknown] + national


def radius_clause(origin_zip, miles=ZIP_RADIUS_MILES):
    """SQL-narrowed Census radius. Hidden rows are excluded from the
    radius-only clause: inclusion itself would narrow a location."""
    zips = [z for z, _ in geo.zips_within(origin_zip, miles)]
    if not zips:
        return "", []
    return ("(zip IN (%s) AND category != 'domestic_violence'"
            " AND COALESCE(hide_address, 0) = 0 AND is_national = 0)"
            % ", ".join("?" * len(zips))), zips


def coordinated_entry_banners(db, rows, places):
    """One honest banner per known county, only on homeless results."""
    if not places or not any(upmod.is_homeless_result(r) for r in rows):
        return []
    banners = []
    for county, state in sorted(places):
        doors = upmod.coordinated_entry_for(rows, state, county)
        if not doors:
            county_rows = db.execute(
                "SELECT * FROM resources WHERE county = ? AND state = ?"
                " AND is_national = 0 AND " + public_where(),
                (county, state)).fetchall()
            doors = upmod.coordinated_entry_for(county_rows, state, county)
        if doors:
            missing_msg = ""
        elif es_active():
            missing_msg = (
                "Verified Aid aún no tiene un listado verificado de "
                "Entrada Coordinada para %s. Eso no significa que no "
                "exista un sistema. Llame al listado del refugio y "
                "pregunte quién controla la admisión allí, o llame "
                "al 211 para hablar con un especialista en "
                "referencias en vivo. No suponga que el número de un "
                "condado vecino cubre este condado."
                % _es_county_label(county, state))
        else:
            missing_msg = upmod.coordinated_entry_missing_message(
                state, county)
        banners.append({
            "county": county, "state": state, "doors": doors or [],
            "missing": missing_msg})
    return banners


def call_script(resource):
    """Plain words for the call. No client information is asked for,
    filled in, or stored; published facts stay published facts."""
    lines = ["Hello, I am calling from a helping agency about %s."
             % (resource["name"] or "this service"),
             "Is this the right number for intake today?"]
    if idmod.field(resource, "last_intake"):
        lines.append("Your listing says last intake %s. Is that right today?"
                     % idmod.field(resource, "last_intake"))
    else:
        lines.append("What time is last intake today?")
    if upmod.is_homeless_result(resource):
        lines.append("Do we start with Coordinated Entry, a referral, "
                     "or can the person walk in?")
        lines.append("Is there room tonight? I know the directory "
                     "cannot promise a bed.")
    unknown = [label for _k, label, value in idmod.barrier_rows(resource)
               if value == "Call to ask"]
    if unknown:
        lines.append("Please tell me the rules for: %s."
                     % ", ".join(x.lower() for x in unknown[:6]))
    if not (resource["what_to_bring"] or "").strip():
        lines.append("What should the person bring, and what if they "
                     "do not have it?")
    else:
        lines.append("Your listing says bring: %s. Is that still right?"
                     % resource["what_to_bring"])
    lines.append("What happens if the first plan does not work — "
                 "who should we call next?")
    lines.append("Thank you. I will not share client details beyond "
                 "what intake needs and policy allows.")
    return lines


def situation_call_script(situation, first=None):
    lines = ["Hello, I am calling for a person who needs help now.",
             "What is the safest first step, and what time is last intake?"]
    if first:
        lines.append("I found %s in Verified Aid. Is this the right "
                     "intake number?" % first["name"])
    lines += ["What rules could turn them away — ID, record, sobriety, "
              "couples, pets, wheelchair, children, or medical needs?",
              "What should they bring, and what if they have nothing?",
              "If you cannot help tonight, who should we call next?"]
    return lines


def print_expiry(printed):
    return printed + datetime.timedelta(days=PRINT_EXPIRY_DAYS)


def _pick_rows(rows, scope, codes, when, limit=3, used=None):
    used = used if used is not None else set()
    out = []
    for code in codes:
        cands = [r for r in rows if r["id"] not in used
                 and type_matches(r, [code]) and has_intake_contact(r)]
        cands.sort(key=lambda r: (scope.get(r["id"], 2),
                                  status_rank(r, when),
                                  (r["name"] or "").lower()))
        for r in cands:
            if len(out) >= limit:
                break
            out.append(r); used.add(r["id"])
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------------------
# Spanish site chrome (honest scope)
# ---------------------------------------------------------------------------
# The toggle translates the whole professional-facing site:
# navigation, every template string (spanish_ui.UI_ES), the
# step-by-step playbooks, the situations, the help types, and the
# curated pages (spanish_data).  All of it was translated by hand
# for the Dec 19, 2026 Spanish build -- no machine-translation
# service is used and nothing is sent anywhere.  Listing data
# (organization names, addresses, and what organizations publish)
# stays exactly as published, and the page says so.

SPANISH = {
    "Find Help": "Buscar ayuda",
    "Right Now": "Ahora mismo",
    "Situations": "Situaciones",
    "Browse by State": "Ver por estado",
    "Saved": "Guardado",
    "How Verification Works": "Cómo se verifica",
    "Sign Up": "Registrarse",
    "Log in": "Iniciar sesión",
    "Log out": "Cerrar sesión",
    "In danger right now? Call": "¿En peligro ahora? Llame al",
    "Feeling overwhelmed? Call or text":
        "¿Se siente abrumado? Llame o envíe un texto al",
    "Real help right now": "Ayuda real ahora mismo",
    "Find help near you": "Encuentre ayuda cerca de usted",
    "Search": "Buscar",
    "Skip to content": "Saltar al contenido",
    "Tonight": "Esta noche", "More": "Más", "Forms": "Formularios",
    "Tonight plan": "Plan para esta noche",
    "On scene": "En el lugar", "For your job": "Para su trabajo",
    "What changed": "Qué cambió", "Benefits": "Beneficios",
    "Season calendar": "Calendario de temporada",
    "County proof": "Prueba del condado",
    "Large print": "Letra grande", "Print": "Imprimir",
    "Call first": "Llame primero",
    "Crisis help": "Ayuda en crisis",
    "Warm place tonight": "Lugar cálido esta noche",
    "Crisis": "Crisis",
    "Domestic violence hotline": "Línea de violencia doméstica",
    "Hot meal": "Comida caliente",
    "Ride": "Transporte",
    "Start here today — your state": "Empiece aquí hoy — su estado",
    "Local support groups in Verified Aid":
        "Grupos de apoyo locales en Verified Aid",
    "Nearby counties": "Condados cercanos",
    "National official finders": "Buscadores oficiales nacionales",
    "Please pick what is wrong.": "Por favor elija qué está mal.",
    "Pick what is wrong before flagging.":
        "Elija qué está mal antes de marcar.",
    "Please write the question in a few plain words.":
        "Por favor escriba la pregunta en pocas palabras sencillas.",
    "Write the answer -- what to do -- before publishing.":
        "Escriba la respuesta — qué hacer — antes de publicar.",
    "County is just a general county name, like Rockingham.":
        "El condado es solo un nombre general de condado, como Rockingham.",
    "State is just two letters, like NC or VA.":
        "El estado son solo dos letras, como NC o VA.",
}


def ui_language():
    try:
        return "es" if session.get("ui_language") == "es" else "en"
    except RuntimeError:
        # Direct calls outside a request (tests, tools) are
        # English, as they always were before the toggle existed.
        return "en"


def t(text):
    # Markup: template text was never auto-escaped when it sat
    # raw in the template, and dictionary values carry the same
    # HTML entities the templates always used (&ldquo;, &#10003;).
    # Escaping them again would print the entity codes literally.
    # t() is only ever called with site-owned strings, never
    # with user or listing data.
    if ui_language() != "es":
        return Markup(text)
    return Markup(SPANISH.get(text) or _UI_ES.get(text, text))


# ---------------------------------------------------------------------------
# Spanish content layer (dedicated build, Dec 19, 2026)
# ---------------------------------------------------------------------------
# Every structure the English site hands to a template has a
# parallel Spanish structure in spanish_data / the *_es.json data
# files.  The helpers below swap display strings only -- codes,
# slugs, URLs, phone numbers, and listing data never change.  In
# English mode every helper returns its input untouched.

import spanish_data as esmod  # noqa: E402
import spanish_ui as suimod  # noqa: E402

_UI_ES = suimod.UI_ES
_ES_TEXT = esmod.ES_TEXT


def _load_es_json(name):
    try:
        with open(os.path.join(os.path.dirname(
                os.path.abspath(__file__)), "data", name),
                encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# Tonight-page typed words: append Spanish-word copies of the
# situation keyword rules (same needs, same order) and register
# their chips/titles for display translation.
for _rule in list(sitmod.KEYWORD_RULES):
    _es_rule = esmod.TONIGHT_RULES_ES.get(_rule["key"])
    if _es_rule:
        sitmod.KEYWORD_RULES.append(
            dict(_rule, words=list(_es_rule[0])))
        esmod.ES_TEXT[_rule["chip"]] = _es_rule[1]
        esmod.ES_TEXT[_rule["title"]] = _es_rule[2]

_PLAYBOOKS_ES = {p["group"]: p
                 for p in (_load_es_json("step_by_step_es.json")
                           or [])}
_SITUATIONS_ES = _load_es_json("situations_es.json") or {}
_SIT_BY_SLUG = _SITUATIONS_ES.get("situations", {})
_SIT_GROUPS = _SITUATIONS_ES.get("groups", {})


def es_active():
    return ui_language() == "es"


def localize(obj):
    """Recursively swap any string found in ES_TEXT (the mode,
    job-tool, on-scene, and benefits-door prose).  Unknown strings
    pass through unchanged; tests enumerate the source structures
    so an untranslated prose string fails the suite."""
    if not es_active():
        return obj
    if isinstance(obj, str):
        return _ES_TEXT.get(obj, obj)
    if isinstance(obj, dict):
        return {k: localize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [localize(v) for v in obj]
    return obj


def es_help_types():
    if not es_active():
        return HELP_TYPES
    return {code: esmod.HELP_TYPES_ES.get(code, name)
            for code, name in HELP_TYPES.items()}


def es_playbook(playbook):
    """One playbook dict with its Spanish title/steps swapped in,
    matched by group number.  Steps and items swap by position;
    the parallel file is asserted the same shape in tests."""
    if not es_active() or not playbook:
        return playbook
    es = _PLAYBOOKS_ES.get(playbook.get("group"))
    if not es:
        return playbook
    out = dict(playbook)
    out["title"] = es.get("title", out.get("title"))
    steps = []
    for i, step in enumerate(playbook.get("steps", [])):
        s = dict(step)
        if i < len(es.get("steps", [])):
            es_step = es["steps"][i]
            s["heading"] = es_step.get("heading", s.get("heading"))
            items = list(s.get("items", []))
            for j, item in enumerate(es_step.get("items", [])):
                if j < len(items):
                    items[j] = item
            s["items"] = items
        steps.append(s)
    out["steps"] = steps
    return out


def es_playbooks(playbooks):
    return [es_playbook(p) for p in playbooks]


_FORM_ES_BY_KEY = {}
for _i, _f in enumerate(ofmod.FORMS):
    _FORM_ES_BY_KEY[(_f.get("form_name"), _f.get("official_url"))] = \
        esmod.FORMS_ES[_i] if _i < len(esmod.FORMS_ES) else None


def es_form(form):
    if not es_active() or not form:
        return form
    pair = _FORM_ES_BY_KEY.get(
        (form.get("form_name"), form.get("official_url")))
    if not pair:
        return form
    out = dict(form)
    out["plain_purpose"], out["warning"] = pair
    out["how"] = esmod.HOW_LABELS_ES.get(
        form.get("online_or_paper"), out.get("how", ""))
    return out


def es_forms(forms):
    return [es_form(f) for f in forms]


def es_disclaimer():
    return esmod.FORMS_DISCLAIMER_ES if es_active() else ofmod.DISCLAIMER


def es_situation(slug, situation):
    """A situation dict with display fields in Spanish.  The
    help-type codes and slugs stay English -- they are data."""
    if not es_active() or not situation:
        return situation
    es = _SIT_BY_SLUG.get(slug)
    if not es:
        return situation
    out = dict(situation)
    for field in ("group", "title", "who", "summary", "notes"):
        if es.get(field):
            out[field] = es[field]
    for field in ("tonight", "tomorrow"):
        if es.get(field) and len(es[field]) == len(
                situation.get(field, [])):
            out[field] = list(es[field])
    return out


def es_situations():
    if not es_active():
        return sitmod.SITUATIONS
    return {slug: es_situation(slug, s)
            for slug, s in sitmod.SITUATIONS.items()}


def es_grouped_situations():
    if not es_active():
        return sitmod.grouped_situations()
    sits = es_situations()
    groups = []
    for group, members in sitmod.grouped_situations():
        groups.append((_SIT_GROUPS.get(group, group),
                       [(slug, sits[slug]) for slug, _s in members]))
    return groups


def es_situations_disclaimer():
    if not es_active():
        return sitmod.DISCLAIMER
    return _SITUATIONS_ES.get("disclaimer") or esmod.SITUATIONS_DISCLAIMER_ES


def _merged(base, es_fields):
    out = dict(base)
    for k, v in es_fields.items():
        if v not in (None, ""):
            out[k] = v
    return out


def es_nationwide_groups():
    groups = []
    for gid, title, blurb in nwmod.groups():
        entries = nwmod.entries_for(gid)
        if es_active():
            title, blurb = esmod.NW_GROUPS_ES.get(gid, (title, blurb))
            idx = [i for i, e in enumerate(nwmod.ENTRIES)
                   if e["group"] == gid]
            entries = [_merged(nwmod.ENTRIES[i],
                               esmod.NW_ENTRIES_ES[i])
                       if i < len(esmod.NW_ENTRIES_ES)
                       else nwmod.ENTRIES[i] for i in idx]
        groups.append({"id": gid, "title": title, "blurb": blurb,
                       "entries": entries})
    return groups


def es_state_routes():
    title, blurb = nwmod.STATE_ROUTES_HEADING
    entries = nwmod.state_routes()
    if es_active():
        title, blurb = esmod.NW_STATE_ROUTES_HEADING_ES
        entries = [_merged(e, esmod.NW_STATE_ROUTES_ES[i])
                   if i < len(esmod.NW_STATE_ROUTES_ES) else e
                   for i, e in enumerate(entries)]
    return {"title": title, "blurb": blurb, "entries": entries}


def es_safe_place():
    if not es_active():
        return spmod.SAFE_PLACE
    return _merged(spmod.SAFE_PLACE, esmod.SS_PLACE_ES)


def es_zones():
    if not es_active():
        return spmod.EXCHANGE_ZONES
    return [_merged(z, esmod.SS_ZONES_ES[i])
            if i < len(esmod.SS_ZONES_ES) else z
            for i, z in enumerate(spmod.EXCHANGE_ZONES)]


def es_claim_items():
    if not es_active():
        return cimod.ITEMS
    return [_merged(item, esmod.CI_ITEMS_ES.get(item["id"], {}))
            for item in cimod.ITEMS]


def es_funding():
    if not es_active():
        return fwmod.PROGRAMS, fwmod.POINTS, fwmod.DATE, fwmod.SOURCE
    return (esmod.FW_PROGRAMS_ES, esmod.FW_POINTS_ES,
            esmod.FW_DATE_ES, esmod.FW_SOURCE_ES)


def es_deadlines():
    if not es_active():
        return dlmod.DATED, dlmod.RHYTHMS
    dated = [_merged(d, esmod.DL_DATED_ES[i])
             if i < len(esmod.DL_DATED_ES) else d
             for i, d in enumerate(dlmod.DATED)]
    rhythms = [_merged(r, esmod.DL_RHYTHMS_ES[i])
               if i < len(esmod.DL_RHYTHMS_ES) else r
               for i, r in enumerate(dlmod.RHYTHMS)]
    return dated, rhythms


def es_rides_block(state):
    block = ridesmod.BLOCKS[state]
    if not es_active():
        return block
    es = esmod.RIDES_ES.get(state)
    if not es:
        return block
    out = dict(block)
    out["title"] = es["title"]
    out["lines"] = list(es["lines"])
    out["source"] = es["source"]
    return out


def es_rides_module():
    """A stand-in for the rides module with Spanish blocks, for
    templates that read rides.BLOCKS / rides.STATES directly."""
    if not es_active():
        return ridesmod
    import types as _types
    m = _types.SimpleNamespace()
    m.STATES = ridesmod.STATES
    m.CHECKED = ridesmod.CHECKED
    m.BLOCKS = {s: es_rides_block(s) for s in ridesmod.STATES}
    return m


# --- ES-aware template label helpers ---------------------------------------

def _es_open_label(resource, when=None):
    label = idmod.open_label(resource, when)
    if not es_active():
        return label
    return {"Open now (from listed hours, Eastern time)":
            "Abierto ahora (según el horario publicado, hora del Este)",
            "Closed now (from listed hours, Eastern time)":
            "Cerrado ahora (según el horario publicado, hora del Este)",
            "Open-now unknown — call to ask":
            "No se sabe si está abierto ahora — llame para preguntar",
            }.get(label, label)


def _es_trust_label(resource):
    label = idmod.trust_label(resource)
    if not es_active() or not label:
        return label
    for en, es in esmod.CHECK_METHODS_ES.items():
        label = label.replace(en, es)
    return label.replace("last checked ", "última verificación ")


def _es_season_label(resource):
    label = idmod.season_label(resource)
    if not es_active() or not label:
        return label
    m = re.match(r"This season confirmed \((.*)\) — still call to "
                 r"confirm tonight\.$", label)
    if m:
        return ("Esta temporada confirmada (%s) — aun así llame "
                "para confirmar esta noche." % m.group(1))
    m = re.match(r"Not confirmed for this season: (.*) — call to "
                 r"confirm before sending anyone\.$", label)
    if m:
        return ("No confirmado para esta temporada: %s — llame "
                "para confirmar antes de enviar a alguien."
                % m.group(1))
    if label.startswith("Season not confirmed on this listing"):
        return ("Temporada no confirmada en este listado — llame "
                "para confirmar antes de enviar a alguien.")
    return label


def _es_source_date_label(row, today=None):
    label = upmod.source_date_label(row, today)
    if not es_active():
        return label
    label = label.replace("Source: ", "Fuente: ")
    label = label.replace("Source not recorded",
                          "Fuente no registrada")
    for en, es in esmod.CHECK_METHODS_ES.items():
        label = label.replace(en, es)
    label = label.replace(", last checked ", ", última verificación ")
    label = label.replace("Last checked ", "Última verificación ")
    label = label.replace("(check method not recorded)",
                          "(método de verificación no registrado)")
    label = label.replace(", check date not recorded",
                          ", fecha de verificación no registrada")
    label = label.replace("Check date and method not recorded",
                          "Fecha y método de verificación no registrados")
    label = re.sub(r"older than (\d+) days — call first",
                   r"más de \1 días — llame primero", label)
    label = label.replace(
        "check date is in the future — verify this record",
        "la fecha de verificación está en el futuro — verifique este registro")
    return label


def _es_barrier_rows(resource):
    rows = idmod.barrier_rows(resource)
    if not es_active():
        return rows
    out = []
    for key, label, value in rows:
        es = esmod.BARRIERS_ES.get(key)
        out.append((key, es[0] if es else label,
                    esmod.BARRIER_VALUES_ES.get(value, value)))
    return out


def _es_barrier_defs():
    if not es_active():
        return idmod.BARRIERS
    return {k: (esmod.BARRIERS_ES.get(k, v)[0],
                esmod.BARRIERS_ES.get(k, v)[1], v[2])
            for k, v in idmod.BARRIERS.items()}


def _es_county_label(county, state):
    if not es_active():
        return county_label(county, state)
    if not county:
        return state or ""
    if county.endswith(" County"):
        return "Condado de %s, %s" % (county[:-7], state)
    if county.endswith(" City"):
        return "Ciudad de %s, %s" % (county[:-5], state)
    if state == "VA":
        return "%s, %s" % (county, state)
    return "Condado de %s, %s" % (county, state)


def _es_distance_text(resource, origin_zip=""):
    text = distance_text(resource, origin_zip)
    if not es_active() or not text:
        return text
    if text.startswith("Distance unknown"):
        return esmod.DISTANCE_UNKNOWN_ES
    m = re.match(r"about ([\d,]+) miles? \(straight line, ZIP center "
                 r"to ZIP center, approximate\)$", text)
    if m:
        return ("unas %s millas (línea recta, del centro de un ZIP "
                "al centro de otro, aproximado)" % m.group(1))
    return text


def _es_tier_label(label):
    if not es_active() or not label:
        return label
    if label == "Nationwide":
        return "En todo el país"
    m = re.match(r"Serves ZIP (\d+)$", label)
    if m:
        return "Atiende el ZIP %s" % m.group(1)
    m = re.match(r"Same ZIP area \((\d+)xx\)$", label)
    if m:
        return "Misma área de ZIP (%sxx)" % m.group(1)
    m = re.match(r"Nearby — (.*)$", label)
    if m:
        return "Cercano — %s" % m.group(1)
    m = re.match(r"Within about (\d+) miles — (.*)$", label)
    if m:
        return "A unas %s millas — %s" % (m.group(1), m.group(2))
    return label


def _es_routing_label(row):
    label = upmod.routing_label(row)
    if not es_active():
        return label
    return _ES_TEXT.get(label, label)


def _es_call_script(resource):
    if not es_active():
        return call_script(resource)
    name = resource["name"] or "este servicio"
    lines = ["Hola, llamo de una agencia de ayuda por %s." % name,
             "¿Es este el número correcto para admisión hoy?"]
    if idmod.field(resource, "last_intake"):
        lines.append("Su listado dice que la última admisión es %s. "
                     "¿Eso es correcto hoy?"
                     % idmod.field(resource, "last_intake"))
    else:
        lines.append("¿A qué hora es la última admisión hoy?")
    if upmod.is_homeless_result(resource):
        lines.append("¿Empezamos con la Entrada Coordinada, una "
                     "referencia, o la persona puede llegar directamente?")
        lines.append("¿Hay espacio esta noche? Sé que el directorio "
                     "no puede prometer una cama.")
    unknown = [label for _k, label, value in _es_barrier_rows(resource)
               if value == "Llame para preguntar"]
    if unknown:
        lines.append("Por favor dígame las reglas para: %s."
                     % ", ".join(x.lower() for x in unknown[:6]))
    if not (resource["what_to_bring"] or "").strip():
        lines.append("¿Qué debe llevar la persona, y qué pasa si no "
                     "lo tiene?")
    else:
        lines.append("Su listado dice que lleve: %s. ¿Eso sigue "
                     "siendo correcto?" % resource["what_to_bring"])
    lines.append("¿Qué pasa si el primer plan no funciona — a quién "
                 "debemos llamar después?")
    lines.append("Gracias. No compartiré datos del cliente más allá "
                 "de lo que la admisión necesita y la política permite.")
    return lines


def _es_help_type_names(resource):
    names = es_help_types()
    return [names[code] for code in htmod.help_type_list(resource)
            if code in names]


def _es_audience_names(resource):
    return [esmod.AUDIENCES_ES.get(code, code)
            for code in audience_list(resource)]


def _es_situation_call_script(situation, first=None):
    if not es_active():
        return situation_call_script(situation, first)
    lines = ["Hola, llamo por una persona que necesita ayuda ahora.",
             "¿Cuál es el primer paso más seguro, y a qué hora es la "
             "última admisión?"]
    if first:
        lines.append("Encontré %s en Verified Aid. ¿Es este el "
                     "número correcto de admisión?" % first["name"])
    lines += ["¿Qué reglas podrían rechazarlos — identificación, "
              "antecedentes, sobriedad, parejas, mascotas, silla de "
              "ruedas, niños o necesidades médicas?",
              "¿Qué deben llevar, y qué pasa si no tienen nada?",
              "Si no pueden ayudar esta noche, ¿a quién debemos "
              "llamar después?"]
    return lines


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


def _word_match(token, text):
    """Whole word (optional plural s), never a substring: rent is
    not current, car is not care, men is not women."""
    forms = {token}
    if token.endswith("s") and len(token) > 3:
        forms.add(token[:-1])
    return any(re.search(r"\b%s(?:s)?\b" % re.escape(f), text or "")
               for f in forms)


def _token_fields(resource):
    return {
        "name": (resource["name"] or "").lower(),
        "desc": (resource["description"] or "").lower(),
        "cat": ((resource["category"] or "") + " "
                + CATEGORIES.get(resource["category"], "")).lower(),
        "place": " ".join(x for x in (resource["city"], resource["county"],
                                      resource["state"]) if x).lower()}


def text_score(resource, tokens, phrase, help_codes=()):
    """Word-boundary ranking. Description may rank; admission is
    decided separately in search() under the audit rule."""
    f = _token_fields(resource)
    score = 0
    for token in tokens:
        if _word_match(token, f["cat"]): score += 3
        if _word_match(token, f["name"]): score += 2
        if _word_match(token, f["desc"]): score += 1
        if _word_match(token, f["place"]): score += 1
    if phrase and len(phrase) > 3 and (phrase in f["name"] or phrase in f["desc"]):
        score += 5
    if help_codes:
        offered = set(htmod.help_type_list(resource)); offered.add(resource["category"])
        score += 6 * len(set(help_codes) & offered)
    return score


def intent_boost(resource, intents, when):
    """Rank and offer, never hide. Unknown hours stay, labelled call."""
    boost = 0
    intents = set(intents or ())
    if intents & {"tonight", "open_now", "24_7"}:
        boost += {0: 4, 1: 3, 2: 1, 3: 0}[status_rank(resource, when)]
    if "winter" in intents and is_winter(resource): boost += 4
    if "same_day" in intents and idmod.clean_yes_no(
            idmod.field(resource, "same_day")) == "yes": boost += 3
    if "after_hours" in intents and (is_24_7(resource)
            or idmod.field(resource, "after_hours_phone")): boost += 3
    return boost


def resolve_zip_places(db, zip_code):
    """The (county, state) pairs that use a ZIP code, resolved
    from the listings' own zip + county data."""
    rows = db.execute(
        "SELECT DISTINCT county, state FROM resources"
        " WHERE zip = ? AND county IS NOT NULL AND county != ''",
        (zip_code,)).fetchall()
    return {(r["county"], r["state"]) for r in rows}


def zip_tier(resource, zip_code, places, nearby=()):
    """Serves ZIP, county, linked or Census-radius, nationwide.

    A hidden listing's own ZIP never earns the serves tier or radius
    inclusion; a published service-area ZIP may, because the
    organization itself publishes that area.
    """
    zips = service_zips_list(resource)
    hidden = geo.is_distance_hidden(resource)
    if zip_code in zips or (not hidden and (resource["zip"] or "") == zip_code):
        return (0, "Serves ZIP " + zip_code)
    if places and (resource["county"], resource["state"]) in places:
        county = resource["county"] or ""
        label = county if resource["state"] == "VA" or county.endswith("County") else county + " County"
        return (1, label)
    if (resource["county"], resource["state"]) in set(nearby):
        return (2, "Nearby — " + county_label(resource["county"], resource["state"]))
    if not hidden and not resource["is_national"]:
        miles = geo.distance_miles(zip_code, resource)
        if miles is not None and miles <= ZIP_RADIUS_MILES:
            return (2, "Within about %d miles — %s" % (
                ZIP_RADIUS_MILES, county_label(resource["county"], resource["state"])))
    if resource["is_national"]:
        return (3, "Nationwide")
    if not places:
        prefix = zip_code[:3]; own = resource["zip"] or ""
        if (not hidden and own.startswith(prefix)) or any(z.startswith(prefix) for z in zips):
            return (1, "Same ZIP area (" + prefix + "xx)")
    return None


def zip_sql(db, zip_code):
    """(SQL clause, params, places, nearby) narrowing a ZIP search
    in the database instead of reading every listing: the ZIP
    itself, its county, linked counties, a 35-mile Census ZIP radius (hidden rows excluded), and nationwide lines —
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
    sql, p = radius_clause(zip_code)
    if sql:
        clauses.append(sql); params += p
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
    cached = g.get("current_professional_cache")
    if cached is not None and cached[0] == pro_id:
        return cached[1]
    row = get_db().execute(
        "SELECT * FROM professionals WHERE id = ?", (pro_id,)).fetchone()
    g.current_professional_cache = (pro_id, row)
    return row


def pro_paid_through(pro):
    """The date this account is paid through, or None.

    None means no end date was set — the account stays on
    while it is marked paid, exactly like before end dates
    existed. Tolerates a row read before the column existed.
    """
    if pro is None:
        return None
    try:
        end = pro["paid_through"]
    except (IndexError, KeyError):
        return None
    return end or None


def pro_subscription_ended(pro):
    """True when this account has a paid-through date and that
    date has passed. The paid-through day itself still counts —
    the account turns off the day after it."""
    end = pro_paid_through(pro)
    if not end:
        return False
    return str(end) < datetime.date.today().isoformat()


def pro_is_paid(pro):
    """True when the owner has marked this account paid and its
    paid-through date, if it has one, has not passed. An account
    past its end date counts as not paid everywhere, so it turns
    off on time with nobody having to flip a switch.

    Tolerates a row read before the paid column existed.
    """
    if pro is None:
        return False
    try:
        if not pro["paid"]:
            return False
    except (IndexError, KeyError):
        return False
    return not pro_subscription_ended(pro)


def pro_free_until(pro):
    """The last free day this account has, or None.

    Since Dec 30, 2026, a new account gets 7 free days when
    Melanie approves it. The approval day counts as day one, so
    the last free day is 6 days after the approval day. None
    means the account never had free days — every account from
    before free days existed keeps None and stays exactly as
    it was. Tolerates a row read before the column existed.
    """
    if pro is None:
        return None
    try:
        end = pro["free_until"]
    except (IndexError, KeyError):
        return None
    return end or None


def pro_on_free_days(pro):
    """True while this account is inside its free days. The
    last free day itself still counts — the account locks the
    day after it, the same way a paid-through date works."""
    end = pro_free_until(pro)
    if not end:
        return False
    return str(end) >= datetime.date.today().isoformat()


def pro_free_days_left(pro):
    """How many free days this account has left, counting
    today. Zero when the account is not on free days."""
    if not pro_on_free_days(pro):
        return 0
    last = datetime.date.fromisoformat(str(pro_free_until(pro)))
    return (last - datetime.date.today()).days + 1


def pro_free_days_ended(pro):
    """True when this account had free days and they are over.
    The locked page uses this to tell the account plainly that
    its free days ended, instead of only the usual not-paid
    words."""
    return bool(pro_free_until(pro)) and not pro_on_free_days(pro)


def pro_has_access(pro):
    """True when payment is not what is stopping this account:
    it is marked paid (and not past its end date), or it is
    still inside its free days. Paid always wins — an account
    Melanie marks paid during its free days is just a paid
    account from then on."""
    return pro_is_paid(pro) or pro_on_free_days(pro)


def pro_can_use_directory(pro):
    """The full access rule: logged in AND approved by Melanie
    AND (marked paid OR still in its free days). Anything less
    sees no resource, ever."""
    return (pro is not None and bool(pro["approved"])
            and pro_has_access(pro))


def approved_professional_required(view):
    """Only a logged-in, owner-approved professional with
    access may see resources: marked paid, or still in its
    free days. Everyone else is sent away: logged-out
    visitors to log in, unapproved accounts back to log in with a
    waiting note, and approved accounts with no paid mark and no
    free days left to the page that says their subscription is
    not active."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        pro = current_professional()
        if pro is None:
            flash("Please log in to use the directory.")
            return redirect(url_for("pro_login"))
        if not pro["approved"]:
            session.pop("professional_id", None)
            session.pop("professional_name", None)
            flash("Your sign up is still waiting for approval.")
            return redirect(url_for("pro_login"))
        if not pro_has_access(pro):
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
        "package_price_label": config.PACKAGE_PRICE_LABEL,
        "package_price_lines": config.PACKAGE_PRICE_LINES,
        "package_tiers": [
            {"line": line, "link": link, "button": button}
            for line, link, button in zip(
                config.PACKAGE_PRICE_LINES,
                config.STRIPE_PACKAGE_PAYMENT_LINKS,
                config.PACKAGE_PAY_BUTTON_LABELS)],
        "individual_stripe_link": config.STRIPE_INDIVIDUAL_PAYMENT_LINK,
        "organization_stripe_link":
            config.STRIPE_ORGANIZATION_PAYMENT_LINK,
        "individual_qr_image": config.STRIPE_INDIVIDUAL_QR_IMAGE,
        "organization_qr_image": config.STRIPE_ORGANIZATION_QR_IMAGE,
    }


# ---------------------------------------------------------------------------
# The daily check starts itself
# ---------------------------------------------------------------------------

# The first request after a quiet spell asks check_resources to
# begin today's website check when none has run yet, so the
# directory is verified every day even if nobody presses the
# admin button. Only on the live database (Turso) - local and
# test databases are never auto-checked. The attempt is throttled
# to once in ten minutes per process and runs in a thread, so it
# never slows a page down; start_check claims the run atomically,
# so two workers can never start two runs.
_auto_check_lock = threading.Lock()
_auto_check_last_attempt = 0.0


def _auto_daily_check():
    try:
        import check_resources
        check_resources.ensure_daily_check()
    except Exception:
        pass


@app.before_request
def auto_daily_check():
    global _auto_check_last_attempt
    if not dbmod.using_turso():
        return
    now = time.time()
    if now - _auto_check_last_attempt < 600:
        return
    with _auto_check_lock:
        if now - _auto_check_last_attempt < 600:
            return
        _auto_check_last_attempt = now
    threading.Thread(target=_auto_daily_check, daemon=True).start()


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
    if session.get("professional_id") or session.get("is_admin"):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers.setdefault("Vary", "Cookie")
    response.headers.setdefault(
        "Permissions-Policy", "camera=(), microphone=(), geolocation=()")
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

@app.route("/healthz")
def healthz():
    """Liveness only; deliberately never touches the directory."""
    return Response("ok\n", mimetype="text/plain")


@app.route("/")
def index():
    pro = current_professional()
    if pro_can_use_directory(pro):
        db = get_db()
        national = db.execute(
            "SELECT * FROM resources WHERE is_national = 1 AND "
            + public_where() + " ORDER BY name").fetchall()
        def _home_numbers():
            return (
                db.execute(
                    "SELECT state, COUNT(*) AS n FROM resources"
                    " WHERE is_national = 0 AND " + public_where()
                    + " AND state != '' GROUP BY state"
                    " ORDER BY state").fetchall(),
                db.execute(
                    "SELECT COUNT(*) FROM resources WHERE "
                    + public_where()).fetchone()[0],
                db.execute(
                    "SELECT DISTINCT state, county FROM resources"
                    " WHERE is_national = 0 AND county != '' AND "
                    + public_where()
                    + " ORDER BY state, county").fetchall())

        states_with, total, county_options = _public_counts(
            "home", _home_numbers)
        return render_template(
            "index.html", national=national, states_with=states_with,
            total=total, situations=sitmod.SITUATIONS,
            county_options=county_options,
            frontline_modes=flmod.display_modes(spanish=es_active()))
    if pro is not None and pro["approved"]:
        # Approved, but not paid and out of free days: the
        # account sees the subscription page, never a resource.
        return render_template(
            "subscription_inactive.html", pro=pro,
            free_days_ended=pro_free_days_ended(pro),
            **subscription_context())
    # Everyone else — including professionals still waiting for
    # approval — sees only the landing page. No resources, no
    # counts, no search results. Approved reviews do show here:
    # they are words from professionals, not listings.
    waiting = pro is not None
    return render_template(
        "landing.html", waiting=waiting,
        reviews=_approved_reviews(get_db(), limit=6),
        **subscription_context())


@app.route("/subscribe")
def subscribe():
    """Public pricing page: what a subscription gets a
    professional or organization and how to start one. Prices
    come from config.py: $15.00/month for one person, or one
    flat package price a month for a whole company. Every
    Stripe button appears only when its real link has been
    set — until then the page honestly says online
    subscription setup is being updated and to contact
    Melanie. A whole company pays its tier right here with
    the package buttons; over 50 people Melanie prices the
    group herself, so there is no button for that tier.
    Paying never turns an account on by itself: each person
    still signs up, and Melanie approves every account by
    hand and marks the group paid. No price or checkout is
    ever invented."""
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


def _preview_numbers(db):
    """The preview page's coverage counts, worked out from the
    database. The route keeps the finished numbers for five
    minutes through _public_counts -- they are public totals,
    the same for every reader, and recounting them scans the
    whole directory on every visit."""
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
    return (total, state_rows, county_count, category_counts,
            help_type_counts)


@app.route("/preview")
def preview():
    """Public preview: what the directory is, in real numbers and
    a small fixed sample of real listings — without opening the
    directory itself. Coverage numbers are read from the database
    (kept five minutes at a time — see _public_counts), never
    hard-coded. There is deliberately no
    search, browse, or filtering here: query strings change
    nothing, and the full directory stays behind the paid gate.
    Sample listings go through can_show_address() like every
    other page, so a domestic violence sample never shows a
    street address."""
    db = get_db()
    (total, state_rows, county_count, category_counts,
     help_type_counts) = _public_counts(
        "preview", lambda: _preview_numbers(db))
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
        free_days_ended=pro_free_days_ended(pro),
        **subscription_context())


@app.route("/search")
@approved_professional_required
def search():
    db = get_db()
    q = (request.args.get("q") or "").strip()[:300]
    state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip()
    city = (request.args.get("city") or "").strip()
    zip_code = (request.args.get("zip") or "").strip()
    location = ((request.args.get("location_choice") or "").strip()
                or (request.args.get("location") or "").strip())
    if (request.args.get("location_choice") or "").strip():
        zip_code, county, city = "", "", ""
    loc_text = ""
    if location and not zip_code and not county and not city:
        if len(location) == 5 and location.isdigit():
            zip_code = location
        else:
            loc_text, state = _split_location(location, state)
    category = (request.args.get("category") or "").strip()
    audience = (request.args.get("audience") or "").strip()
    help_type = requested_help_type()
    expanded = sqmod.expand_query(q) if q else {
        "tokens": [], "codes": [], "intents": [], "suggestion": None,
        "corrections": {}, "phrases": [], "zip": "", "original": ""}
    if expanded["zip"] and not zip_code:
        zip_code = expanded["zip"]
    # Audit exact rule: precise codes, fallback only, NEVER union.
    help_codes = list(expanded["codes"]) or (
        list(htmod.search_help_types(q)) if q else [])
    tokens = list(expanded["tokens"])
    where = [public_where()]; params = []
    if state:
        where.append("(state = ? OR is_national = 1)"); params.append(state)
    for column, value in (("county", county), ("city", city)):
        if value:
            esc = value.replace(chr(92), chr(92)*2).replace("%", chr(92)+"%").replace("_", chr(92)+"_")
            where.append("(" + column + " LIKE ? ESCAPE '" + chr(92) + "' OR is_national = 1)")
            params.append("%" + esc + "%")
    if loc_text:
        # A city means its county's help (Eden's DV hotline is in
        # Reidsville), a county means the county.
        _places, _label, _prob = resolve_location(
            db, "", state, loc_text)
        if _places:
            _sql, _p = place_clause(_places)
            where.append("(" + _sql + " OR is_national = 1)")
            params += _p
        else:
            where.append("((lower(city) = lower(?) OR"
                         " lower(county) = lower(?))"
                         " OR is_national = 1)")
            params += [loc_text, loc_text]
    zip_is_place = len(zip_code) == 5 and zip_code.isdigit()
    zip_places, zip_nearby = set(), []
    if zip_is_place:
        clause, clause_params, zip_places, zip_nearby = zip_sql(db, zip_code)
        where.append(clause); params += clause_params
    elif zip_code:
        where.append("(zip = ? OR is_national = 1)"); params.append(zip_code)
    if category and category in CATEGORIES:
        where.append("category = ?"); params.append(category)
    rows = db.execute(
        "SELECT * FROM resources WHERE " + " AND ".join(where)
        + " ORDER BY is_national DESC, state, county, city, name",
        params).fetchall()
    if audience and audience in AUDIENCES:
        rows = [r for r in rows
                if audience in audience_list(r) or "everyone" in audience_list(r)]
    else:
        audience = ""
    rows = filter_by_help_type(rows, help_type)
    filters = requested_indepth_filters(); when = requested_time()
    rows, unknown_hours_excluded = apply_indepth_filters(rows, filters, when)
    scores = {}
    if tokens or help_codes:
        phrase = " ".join(q.lower().split()); kept = []
        for r in rows:
            offered = set(htmod.help_type_list(r)); offered.add(r["category"])
            f = _token_fields(r)
            name_place = any(_word_match(t, f["name"]) or _word_match(t, f["place"])
                             or _word_match(t, f["cat"]) for t in tokens)
            if help_codes:
                # Description substring/words may rank, not admit.
                admit = bool(set(help_codes) & offered) or name_place
            else:
                admit = name_place or any(_word_match(t, f["desc"]) for t in tokens)
            if admit:
                scores[r["id"]] = (text_score(r, tokens, phrase, help_codes)
                                   + intent_boost(r, expanded["intents"], when))
                kept.append(r)
        rows = kept
    elif expanded["intents"]:
        scores = {r["id"]: intent_boost(r, expanded["intents"], when) for r in rows}
        rows = sorted(rows, key=lambda r: -scores[r["id"]])
    tier_labels = {}
    if zip_is_place:
        tiered = []
        for r in rows:
            tier = zip_tier(r, zip_code, zip_places, zip_nearby)
            if tier is not None:
                tier_labels[r["id"]] = tier[1]; tiered.append((tier[0], r))
        tiered.sort(key=lambda item: (item[0], -scores.get(item[1]["id"], 0),
                                      (item[1]["name"] or "").lower()))
        rows = [r for _t, r in tiered]
    elif tokens or help_codes:
        # Local before national on a tie (audit fix).
        rows = sorted(rows, key=lambda r: (
            -scores.get(r["id"], 0), 1 if r["is_national"] else 0,
            r["state"] or "", r["county"] or "", r["city"] or "",
            (r["name"] or "").lower()))
    if filters["sort"] == "distance" and zip_is_place:
        rows = distance_sort_rows(rows, zip_code)
    elif filters["sort"] in ("open_now", "last_checked", "name"):
        rows = sort_listings(rows, filters["sort"], when)
    places = set(zip_places)
    if not places and county:
        places = {(r["county"], r["state"]) for r in rows
                  if not r["is_national"] and r["county"]
                  and (not state or r["state"] == state)
                  and county.lower() in r["county"].lower()}
        if len(places) > 3: places = set()
    ce_banners = coordinated_entry_banners(db, rows, places)
    ce_generic = bool(not ce_banners and any(upmod.is_homeless_result(r) for r in rows))
    total = len(rows)
    try: page = max(1, int(request.args.get("page") or 1))
    except ValueError: page = 1
    pages = max(1, (total + SEARCH_PAGE_SIZE - 1) // SEARCH_PAGE_SIZE)
    page = min(page, pages)
    page_rows = rows[(page-1)*SEARCH_PAGE_SIZE:page*SEARCH_PAGE_SIZE]
    def page_url(n):
        args = [(k, v) for k, vals in request.args.lists() if k != "page" for v in vals]
        return url_for("search") + "?" + urlencode(args + [("page", n)])
    suggestion_url = ""
    if expanded["suggestion"]:
        args = [(k, v) for k, vals in request.args.lists()
                if k not in ("page", "q") for v in vals]
        suggestion_url = url_for("search") + "?" + urlencode(
            [("q", expanded["suggestion"])] + args)
    return render_template(
        "search.html", results=page_rows, total=total, page=page, pages=pages,
        prev_url=page_url(page-1) if page > 1 else "",
        next_url=page_url(page+1) if page < pages else "",
        q=q, state=state, county=county, city=city, zip_code=zip_code,
        origin_zip=zip_code if zip_is_place else "", category=category,
        audience=audience, help_type=help_type, tier_labels=tier_labels,
        filters=filters, when=when, expanded=expanded, help_codes=help_codes,
        suggestion_url=suggestion_url, ce_banners=ce_banners,
        ce_generic=ce_generic,
        unknown_hours_excluded=unknown_hours_excluded, nearby=zip_nearby)


SMART_GROUP_SIZE = 8

# Big place pages (Melanie, Jan 1, 2027): a place with more
# listings than this still shows its lead groups and its
# open-now help right away, but the kind-by-kind groups wait
# behind a Show tap, so the first download stays small on a
# weak phone signal. Nothing is dropped -- the tap fetches
# the very same cards from /smart/group-cards, and ?full=1
# (or no JavaScript) shows the whole page at once.
PLACE_DEFER_OVER = 400


def _smart_place_vocab(db):
    """The directory's own places, for sentence parsing: every
    city and county that really has listings.  Built from the
    listings themselves, never guessed; cached per request."""
    cache = g.get("smart_place_vocab_cache")
    if cache is not None:
        return cache
    rows = db.execute(
        "SELECT DISTINCT city, county, state FROM resources"
        " WHERE is_national = 0 AND " + public_where()).fetchall()
    vocab, seen = [], set()
    for r in rows:
        for kind, name in (("county", r["county"]),
                           ("city", r["city"])):
            if not name:
                continue
            key = (name.lower(), kind, r["state"])
            if key in seen:
                continue
            seen.add(key)
            entry = {"name": name, "kind": kind, "state": r["state"]}
            if kind == "city":
                entry["county"] = r["county"]
            vocab.append(entry)
    vocab.sort(key=lambda p: -len(p["name"]))
    g.smart_place_vocab_cache = vocab
    return vocab


@app.route("/smart")
@approved_professional_required
def smart_search():
    """'Tell us what you need': one whole sentence in, grouped
    verified listings out.

    The sentence is parsed by smart_search.py (place, kinds of
    help, urgency) and each kind of help is then answered by the
    directory's own verified tags, grouped need by need, urgent
    needs first.  Nothing is invented: a group with no verified
    listing says so plainly and widens to the state before giving
    up, and a sentence we cannot pick a need out of falls back
    to the normal keyword search.  The sentence itself is a
    search query only -- it is never stored.
    """
    db = get_db()
    need = (request.args.get("need") or "").strip()[:300]
    location = ((request.args.get("location_choice") or "").strip()
                or (request.args.get("location") or "").strip())
    # One search box on the home page now (Melanie, Dec 31, 2026):
    # the sentence box and the narrow-it-down picks ride in the
    # same form. The picks are the plain search page's job, so when
    # somebody made any, hand the whole search -- words, place and
    # picks -- over to it, just like they had typed them there.
    narrow_keys = ("state", "category", "help_type", "audience",
                   "open_now", "answers_24_7", "same_day", "drop_off",
                   "free", "at", "referral", "language", "sort")
    picked = {k: request.args.get(k) for k in narrow_keys
              if (request.args.get(k) or "").strip()}
    barriers = [b for b in request.args.getlist("barrier")
                if (b or "").strip()]
    if picked or barriers:
        args = {}
        if need:
            args["q"] = need
        if location:
            args["location"] = location
        args.update(picked)
        if barriers:
            args["barrier"] = barriers
        return redirect(url_for("search", **args))
    if not need and not location:
        return redirect(url_for("index") + "#smart")
    parsed = ssmod.parse_need(need, _smart_place_vocab(db)) if need else {
        "original": "", "needs": [], "zip": "", "state": "",
        "location": None, "intents": [], "urgent": False,
        "tokens": [], "suggestion": None, "corrections": {},
        "place_correction": None, "phrases": [], "understood": False}
    # An explicit place box wins over a place in the sentence.
    zip_code, state = "", parsed["state"]
    loc_text = ""
    if location:
        if len(location) == 5 and location.isdigit():
            zip_code = location
        else:
            loc_text, state = _split_location(location, state)
    elif parsed["zip"]:
        zip_code = parsed["zip"]
    elif parsed["location"]:
        loc_text = parsed["location"]["name"]
    # One search, one page (Melanie, Dec 31, 2026): when the
    # search names a real place -- a ZIP, or a city/county the
    # directory knows -- the answer is the place page further
    # down: everything for that place on one page, instead of
    # hopping between Tonight, Right Now and separate searches.
    # A place counts as real when there is a ZIP, or when the
    # words resolve to a county that really has listings.
    place_ok = bool(zip_code)
    if not place_ok and loc_text:
        _places_try, _label_try, _prob_try = resolve_location(
            db, "", state, loc_text)
        place_ok = bool(_places_try)
    words_note = ""
    if not parsed["needs"]:
        if not place_ok:
            # Nothing we can group and no place to show: hand
            # the words to the normal keyword search, exactly as
            # if they had typed them there.
            args = {}
            if need:
                args["q"] = need
            fb_loc = location or zip_code or loc_text
            if fb_loc:
                args["location"] = fb_loc
            if state and fb_loc and not fb_loc.isdigit():
                args["state"] = state
            return redirect(url_for("search", **args))
        # Words we could not pick a need out of, but a real
        # place: fall through to the place page, which shows
        # all the place's help and says plainly the words did
        # not point at one kind of help.
        words_note = need
    when = requested_time()
    places, scope, nearby = set(), {}, []
    origin_zip, place_label, problem = "", "", ""
    order = " ORDER BY is_national DESC, state, county, city, name"
    if zip_code:
        clause, clause_params, zip_places, zip_nearby = zip_sql(
            db, zip_code)
        rows = db.execute(
            "SELECT * FROM resources WHERE " + public_where()
            + " AND " + clause + order, clause_params).fetchall()
        origin_zip, place_label = zip_code, "ZIP " + zip_code
        places, nearby = set(zip_places), zip_nearby
        for r in rows:
            tier = zip_tier(r, zip_code, zip_places, zip_nearby)
            scope[r["id"]] = tier[0] if tier else 3
    elif loc_text:
        places, place_label, problem = resolve_location(
            db, "", state, loc_text)
        if places:
            rows, scope, nearby = listings_for_places(
                db, places, include_nearby=True,
                include_national=True)
        else:
            rows = db.execute(
                "SELECT * FROM resources WHERE " + public_where()
                + order).fetchall()
    elif state:
        rows = db.execute(
            "SELECT * FROM resources WHERE " + public_where()
            + " AND (state = ? OR is_national = 1)" + order,
            [state]).fetchall()
        place_label = STATES.get(state, state)
    else:
        rows = db.execute(
            "SELECT * FROM resources WHERE " + public_where()
            + order).fetchall()
    phrase = " ".join(need.lower().split())
    groups = []
    for code in parsed["needs"]:
        matches = [r for r in rows if type_matches(r, [code])]

        def rank(r, code=code):
            return (scope.get(r["id"], 0),
                    -(text_score(r, parsed["tokens"], phrase, [code])
                      + intent_boost(r, parsed["intents"], when)),
                    (r["name"] or "").lower())
        matches.sort(key=rank)
        note = ""
        if not matches and state:
            wider = db.execute(
                "SELECT * FROM resources WHERE " + public_where()
                + " AND (state = ? OR is_national = 1)" + order,
                [state]).fetchall()
            matches = [r for r in wider if type_matches(r, [code])]
            matches.sort(key=rank)
            if matches:
                if es_active():
                    note = ("Todavía no hay %s verificado en %s — se "
                            "muestran listados de %s." % (
                                esmod.HELP_TYPES_ES.get(
                                    code, HELP_TYPES.get(code, code)),
                                place_label or "ese lugar",
                                STATES.get(state, state)))
                else:
                    note = ("No verified %s in %s yet — showing %s "
                            "listings." % (
                                HELP_TYPES.get(code, code),
                                place_label or "that place",
                                STATES.get(state, state)))
        more_args = {"help_type": code}
        loc_for_url = zip_code or loc_text
        if loc_for_url:
            more_args["location"] = loc_for_url
        if state and loc_text:
            more_args["state"] = state
        groups.append({
            "code": code,
            "label": (esmod.HELP_TYPES_ES.get(code, HELP_TYPES.get(code, code))
                      if es_active() else HELP_TYPES.get(code, code)),
            "rows": matches[:SMART_GROUP_SIZE],
            "total": len(matches), "note": note,
            "more_url": url_for("search", **more_args)})
    shown = [r for grp in groups for r in grp["rows"]]
    ce_banners = coordinated_entry_banners(db, shown, places)
    ce_generic = bool(not ce_banners and any(
        upmod.is_homeless_result(r) for r in shown))
    suggestion_url = ""
    if parsed["suggestion"]:
        sargs = {"need": parsed["suggestion"]}
        if location:
            sargs["location"] = location
        suggestion_url = url_for("smart_search", **sargs)
    # The whole page at once: the same search with full=1.
    # The Show taps on a big place page point here when
    # JavaScript is off, so nobody is ever locked out of a
    # group.
    full_args = {k: v for k, v in request.args.items()
                 if k != "full"}
    full_args["full"] = "1"
    full_url = url_for("smart_search", **full_args)
    defer_groups = (len(rows) > PLACE_DEFER_OVER
                    and not request.args.get("full"))

    def mark_deferred(group_list):
        """Hold a kind-by-kind group's cards behind its Show
        tap: keep the group's listing ids, in the group's own
        order, and send no cards down with the page itself."""
        for grp in group_list:
            if grp["rows"]:
                grp["ids"] = ",".join(
                    str(r["id"]) for r in grp["rows"])
                grp["deferred"] = True
                grp["rows"] = []
    if place_ok:
        # Whose page is this? (Melanie, Jan 1, 2027 -- she
        # searched ZIP 27105, Winston-Salem, and the page led
        # with Alamance County.) The page belongs to the
        # searched place itself. For a ZIP that is the county
        # most of the ZIP's own listings carry: a ZIP can hold
        # listings tagged with the counties they serve, and
        # those counties are nearby help, not the place. For a
        # city/county search it is the county that was searched.
        own_places = set()
        if zip_code:
            zip_counties = {}
            for r in rows:
                if (r["zip"] or "") == zip_code and r["county"] \
                        and not r["is_national"]:
                    key = (r["county"], r["state"])
                    zip_counties[key] = zip_counties.get(key, 0) + 1
            if zip_counties:
                own_places = {sorted(
                    zip_counties,
                    key=lambda p: (-zip_counties[p], p))[0]}
        elif places:
            own_places = set(places)
        if own_places:
            # Two parts (Melanie, Jan 1, 2027): the searched
            # place itself first -- its own ZIP's listings,
            # then the rest of its county, then nationwide --
            # and the nearby help together at the very bottom
            # of the page, under its own heading. Nothing is
            # dropped and nothing shows twice; the nearby
            # listings just wait their turn.
            if zip_code:
                own_county, own_state = sorted(own_places)[0]
                own_name = county_label(own_county, own_state)
                own_name_es = _es_county_label(own_county,
                                               own_state)
            else:
                own_name = place_label
                own_name_es = place_label

            def place_rank(r):
                """0 the ZIP itself, 1 the rest of the own
                county, 2 nationwide, 3 nearby."""
                if r["is_national"]:
                    return 2
                if zip_code:
                    if (r["county"], r["state"]) in own_places:
                        return 0 if scope.get(r["id"], 3) == 0 else 1
                    if (r["zip"] or "") == zip_code:
                        return 0
                    return 3
                return 1 if scope.get(r["id"], 1) == 0 else 3

            own_rows = [r for r in rows if place_rank(r) < 3]
            nearby_rows = [r for r in rows if place_rank(r) == 3]
            # The lead groups answer from the place itself
            # only, ZIP first. When a kind of help is only
            # nearby, the group says so and points down the
            # page instead of leading with another county.
            groups = []
            for code in parsed["needs"]:
                matches = [r for r in own_rows
                           if type_matches(r, [code])]

                def rank(r, code=code):
                    return (place_rank(r),
                            -(text_score(r, parsed["tokens"],
                                         phrase, [code])
                              + intent_boost(r, parsed["intents"],
                                             when)),
                            (r["name"] or "").lower())
                matches.sort(key=rank)
                note = ""
                if not matches and any(
                        type_matches(r, [code])
                        for r in nearby_rows):
                    if es_active():
                        note = ("Todavía no hay %s verificado en "
                                "%s — los cercanos están en la "
                                "sección Cercanos, al final de "
                                "esta página." % (
                                    esmod.HELP_TYPES_ES.get(
                                        code, HELP_TYPES.get(
                                            code, code)),
                                    own_name_es))
                    else:
                        note = ("No verified %s in %s yet — the "
                                "nearby ones are in the Nearby "
                                "section at the bottom of this "
                                "page." % (
                                    HELP_TYPES.get(code, code),
                                    own_name))
                elif not matches and state:
                    # The group's old last resort, unchanged:
                    # widen to the whole state before giving up,
                    # and say so plainly in the note.
                    wider = db.execute(
                        "SELECT * FROM resources WHERE "
                        + public_where()
                        + " AND (state = ? OR is_national = 1)"
                        + order, [state]).fetchall()
                    matches = [r for r in wider
                               if type_matches(r, [code])]
                    matches.sort(key=lambda r: (
                        -(text_score(r, parsed["tokens"], phrase,
                                     [code])
                          + intent_boost(r, parsed["intents"],
                                         when)),
                        (r["name"] or "").lower()))
                    if matches:
                        if es_active():
                            note = ("Todavía no hay %s verificado "
                                    "en %s — se muestran listados "
                                    "de %s." % (
                                        esmod.HELP_TYPES_ES.get(
                                            code, HELP_TYPES.get(
                                                code, code)),
                                        place_label or "ese lugar",
                                        STATES.get(state, state)))
                        else:
                            note = ("No verified %s in %s yet — "
                                    "showing %s listings." % (
                                        HELP_TYPES.get(code, code),
                                        place_label or "that place",
                                        STATES.get(state, state)))
                more_args = {"help_type": code}
                loc_for_url = zip_code or loc_text
                if loc_for_url:
                    more_args["location"] = loc_for_url
                if state and loc_text:
                    more_args["state"] = state
                groups.append({
                    "code": code,
                    "label": (esmod.HELP_TYPES_ES.get(
                        code, HELP_TYPES.get(code, code))
                        if es_active() else
                        HELP_TYPES.get(code, code)),
                    "rows": matches[:SMART_GROUP_SIZE],
                    "total": len(matches), "note": note,
                    "more_url": url_for("search", **more_args)})
            shown_ids = {r["id"] for grp in groups
                         for r in grp["rows"]}
            tonight_rows = []
            for r in own_rows:
                if r["id"] in shown_ids:
                    continue
                if is_winter(r) or is_24_7(r) or \
                        idmod.resource_open_status(r, when) == "open":
                    tonight_rows.append(r)
            tonight_rows.sort(key=lambda r: (
                place_rank(r), 0 if is_winter(r) else 1,
                (r["name"] or "").lower()))
            shown_ids |= {r["id"] for r in tonight_rows}
            # Same hurry-first order as the home page buttons.
            cat_order = ["shelter", "food", "domestic_violence",
                         "utility_help", "medical", "mental_health",
                         "addiction", "financial_help", "clothing",
                         "childcare", "transport", "jobs",
                         "home_health", "legal_aid", "education",
                         "other"]

            def cat_sections(pool, sort_key):
                by_cat = {}
                for r in pool:
                    if r["id"] not in shown_ids:
                        by_cat.setdefault(
                            r["category"], []).append(r)
                out = []
                for code in cat_order:
                    if code not in by_cat:
                        continue
                    lst = sorted(by_cat[code], key=sort_key)
                    shown_ids.update(r["id"] for r in lst)
                    out.append({
                        "code": code,
                        "label": (esmod.CATEGORIES_ES.get(
                            code, code) if es_active() else
                            CATEGORIES.get(code, code)),
                        "rows": lst, "total": len(lst)})
                return out

            cat_groups = cat_sections(own_rows, lambda r: (
                place_rank(r), (r["name"] or "").lower()))
            nearby_groups = cat_sections(nearby_rows, lambda r: (
                (r["state"] or ""), (r["county"] or "").lower(),
                (r["name"] or "").lower()))
            if defer_groups:
                mark_deferred(cat_groups)
                mark_deferred(nearby_groups)
            # The headline count is the place's own. Nearby
            # help gets its own number, named as nearby.
            own_total = sum(1 for r in own_rows
                            if not r["is_national"])
            nearby_total = len(nearby_rows)
            zip_count = sum(1 for r in own_rows if zip_code
                            and (r["zip"] or "") == zip_code)
            if es_active():
                count_line = "%d %s en %s" % (
                    own_total,
                    "listado" if own_total == 1 else "listados",
                    own_name_es)
                if nearby_total:
                    count_line += " — más %d cercanos" % (
                        nearby_total)
                zip_line = (
                    "%d de ellos están justo en el ZIP %s."
                    % (zip_count, zip_code)
                    if zip_code and 0 < zip_count < own_total
                    else "")
                nearby_heading = "Cercanos — fuera de %s" % (
                    own_name_es)
            else:
                count_line = "%d %s in %s" % (
                    own_total,
                    "listing" if own_total == 1 else "listings",
                    own_name)
                if nearby_total:
                    count_line += " — plus %d nearby" % (
                        nearby_total)
                zip_line = (
                    "%d of them are right in ZIP %s itself."
                    % (zip_count, zip_code)
                    if zip_code and 0 < zip_count < own_total
                    else "")
                nearby_heading = "Nearby — outside %s" % own_name
            # Header facts, from the data only: the city the
            # ZIP's own listings carry (when they agree on one)
            # and the ZIP's own county. Nothing is guessed, and
            # the widened counties are never the identity.
            place_head = place_label
            place_detail = ""
            if zip_code:
                place_head = "ZIP " + zip_code
                cities = sorted({r["city"] for r in rows
                                 if r["zip"] == zip_code
                                 and r["city"]
                                 and not r["is_national"]})
                if len(cities) == 1:
                    place_detail = "%s — %s" % (cities[0],
                                                own_name)
                else:
                    place_detail = own_name
            tier_labels = {}
            if zip_code:
                for r in rows:
                    tier = zip_tier(r, zip_code, places, nearby)
                    if tier:
                        tier_labels[r["id"]] = tier[1]
            ce_banners = coordinated_entry_banners(
                db, own_rows, own_places)
            ce_generic = bool(not ce_banners and any(
                upmod.is_homeless_result(r) for r in own_rows))
            return render_template(
                "place_results.html", parsed=parsed, groups=groups,
                need=need, words_note=words_note,
                place_head=place_head, place_detail=place_detail,
                problem=problem, origin_zip=origin_zip, when=when,
                tonight_rows=tonight_rows, cat_groups=cat_groups,
                nearby_groups=nearby_groups,
                nearby_heading=nearby_heading,
                count_line=count_line, zip_line=zip_line,
                tier_labels=tier_labels, nearby=nearby,
                total=own_total, ce_banners=ce_banners,
                ce_generic=ce_generic, full_url=full_url,
                suggestion_url=suggestion_url)
        # No own county could be read from the data (a ZIP the
        # directory does not carry yet): keep the page as it
        # was, with its honest problem note.
        # The one page for a place (Melanie, Dec 31, 2026):
        # what the words matched leads (the groups above), then
        # open-now and tonight help, then every other listing
        # for the place grouped by its plain kind of help. A
        # listing shows once -- the sections below only carry
        # what is not already shown above them.
        shown_ids = {r["id"] for grp in groups for r in grp["rows"]}
        tonight_rows = []
        for r in rows:
            if r["id"] in shown_ids:
                continue
            if is_winter(r) or is_24_7(r) or \
                    idmod.resource_open_status(r, when) == "open":
                tonight_rows.append(r)
        tonight_rows.sort(key=lambda r: (
            scope.get(r["id"], 0), 0 if is_winter(r) else 1,
            (r["name"] or "").lower()))
        shown_ids |= {r["id"] for r in tonight_rows}
        by_cat = {}
        for r in rows:
            if r["id"] in shown_ids:
                continue
            by_cat.setdefault(r["category"], []).append(r)
        cat_groups = []
        # Same hurry-first order as the home page buttons.
        cat_order = ["shelter", "food", "domestic_violence",
                     "utility_help", "medical", "mental_health",
                     "addiction", "financial_help", "clothing",
                     "childcare", "transport", "jobs", "home_health",
                     "legal_aid", "education", "other"]
        for code in cat_order:
            if code not in by_cat:
                continue
            lst = sorted(by_cat[code], key=lambda r: (
                scope.get(r["id"], 0), (r["name"] or "").lower()))
            cat_groups.append({
                "code": code,
                "label": (esmod.CATEGORIES_ES.get(code, code)
                          if es_active() else
                          CATEGORIES.get(code, code)),
                "rows": lst, "total": len(lst)})
        if defer_groups:
            mark_deferred(cat_groups)
        tier_labels = {}
        if zip_code:
            for r in rows:
                tier = zip_tier(r, zip_code, places, nearby)
                if tier:
                    tier_labels[r["id"]] = tier[1]
        # Header facts, from the data only: for a ZIP, the city
        # its own listings carry (when they agree on one) and
        # the county the ZIP reads as. Nothing is guessed.
        place_head = place_label
        place_detail = ""
        if zip_code:
            place_head = "ZIP " + zip_code
            cities = sorted({r["city"] for r in rows
                             if r["zip"] == zip_code and r["city"]
                             and not r["is_national"]})
            county_bits = ", ".join(
                county_label(c, s) for c, s in sorted(places))
            if len(cities) == 1 and county_bits:
                place_detail = "%s — %s" % (cities[0], county_bits)
            elif county_bits:
                place_detail = county_bits
            if not places and not problem:
                # The ZIP itself is not in the data; say so the
                # same honest way the county route does.
                problem = resolve_location(db, zip_code)[2]
        ce_banners = coordinated_entry_banners(db, rows, places)
        ce_generic = bool(not ce_banners and any(
            upmod.is_homeless_result(r) for r in rows))
        return render_template(
            "place_results.html", parsed=parsed, groups=groups,
            need=need, words_note=words_note,
            place_head=place_head, place_detail=place_detail,
            problem=problem, origin_zip=origin_zip, when=when,
            tonight_rows=tonight_rows, cat_groups=cat_groups,
            nearby_groups=[], nearby_heading="",
            count_line="", zip_line="",
            tier_labels=tier_labels, nearby=nearby,
            total=len(rows), ce_banners=ce_banners,
            ce_generic=ce_generic, full_url=full_url,
            suggestion_url=suggestion_url)
    return render_template(
        "smart_results.html", parsed=parsed, groups=groups,
        need=need, place_label=place_label, problem=problem,
        origin_zip=origin_zip, when=when, ce_banners=ce_banners,
        ce_generic=ce_generic, suggestion_url=suggestion_url,
        total_shown=len(shown))


@app.route("/smart/group-cards", methods=["POST"])
@approved_professional_required
def smart_group_cards():
    """One kind-by-kind group of a big place page, fetched
    when its Show tap is tapped (Melanie, Jan 1, 2027).

    The page itself sends the group's listing ids, in the
    group's own order -- the order the place page worked out,
    ZIP first -- and gets back the very same cards the full
    page would have printed, packet buttons and all. Only
    listings the public can see are ever sent, and the ids
    are read as plain numbers, nothing else.
    """
    db = get_db()
    raw = (request.form.get("ids") or "")[:30000]
    ids, seen = [], set()
    for piece in raw.split(","):
        piece = piece.strip()
        if piece.isdigit():
            row_id = int(piece)
            if row_id not in seen:
                seen.add(row_id)
                ids.append(row_id)
        if len(ids) >= 3000:
            break
    if not ids:
        return ("", 204)
    marks = ",".join("?" * len(ids))
    found = db.execute(
        "SELECT * FROM resources WHERE " + public_where()
        + " AND id IN (" + marks + ")", ids).fetchall()
    by_id = {r["id"]: r for r in found}
    rows = [by_id[row_id] for row_id in ids if row_id in by_id]
    zip_code = (request.form.get("zip") or "").strip()
    tier_labels = {}
    origin_zip = ""
    if len(zip_code) == 5 and zip_code.isdigit():
        origin_zip = zip_code
        _clause, _params, zip_places, zip_nearby = zip_sql(
            db, zip_code)
        for r in rows:
            tier = zip_tier(r, zip_code, zip_places, zip_nearby)
            if tier:
                tier_labels[r["id"]] = tier[1]
    # Open-now is judged at the same moment the page itself
    # used: now, or the time the professional picked on it.
    when = requested_time()
    at_raw = (request.form.get("at") or "").strip()
    if at_raw:
        try:
            picked = datetime.datetime.fromisoformat(at_raw)
        except ValueError:
            picked = None
        if picked is not None:
            when = (picked.replace(tzinfo=idmod.EASTERN)
                    if picked.tzinfo is None
                    else picked.astimezone(idmod.EASTERN))
    return render_template(
        "_place_group_cards.html", rows=rows, packet_mode=True,
        tier_labels=tier_labels, origin_zip=origin_zip,
        when=when)


# Situation slug -> nationwide group anchor, for the "works in
# any state" strip on situation pages.
SITUATION_NATIONWIDE = {
    "no-insurance": "health", "no-medicine": "health",
    "dental-pain": "health", "pregnant-no-care": "health",
    "cancer-no-insurance": "health",
    "mental-health-crisis": "mental", "suicidal-teen": "mental",
    "suicidal-adult": "mental", "detox-wanted-now": "mental",
    "detox-no-bed-tonight": "mental", "overdose-survivor": "mental",
    "psychosis-family": "mental", "suicide-loss": "mental",
    "dv-fleeing-tonight": "safety", "dv-wont-go-to-shelter": "safety",
    "sexual-assault": "safety", "human-trafficking": "safety",
    "elder-abuse-neglect": "safety",
    "no-food-today": "food", "senior-alone": "food",
    "homeless-at-2am": "housing", "living-in-car": "housing",
    "family-with-kids": "housing", "pregnant-nowhere": "housing",
    "evicted-today": "housing", "house-fire": "housing",
    "flood-storm-disaster": "housing", "stranded-traveler": "housing",
    "lost-job-no-money": "money", "benefits-cut-no-income": "money",
    "stranded-no-phone-id": "money", "no-phone": "money",
    "veteran-crisis": "veterans", "veteran-homeless": "veterans",
    "teen-runaway": "kids", "lgbtq-youth": "kids",
    "school-kid-homeless": "kids", "baby-supplies": "kids",
    "child-left-at-scene": "kids", "child-removed-cps": "kids",
    "older-person-no-heat": "seniors", "dementia-wandering": "seniors",
    # Dec 19, 2026 job-categories audit additions.
    "medical-respite": "health", "glasses-and-vision": "health",
    "naloxone-and-supplies": "mental",
    "supervised-visitation": "safety",
    "deposit-and-fees": "housing", "behind-on-rent": "housing",
    "benefits-denied-appeal": "money", "starting-a-job": "money",
    "veteran-benefits": "veterans",
    "kinship-caregiver": "kids", "aging-out-foster-care": "kids",
    "child-with-disability": "kids",
    "caregiver-breaking-point": "seniors",
    "guardianship-and-decisions": "seniors",
}


@app.route("/nationwide")
@approved_professional_required
def nationwide():
    """Nationwide help: national hotlines, programs, and
    finders that serve people in any state, grouped by
    situation.  A curated resource page (nationwide.py), not
    directory listings -- it changes no listing counts."""
    return render_template("nationwide.html",
                           groups=es_nationwide_groups(),
                           state_routes=es_state_routes(),
                           checked=nwmod.CHECKED)


# Situation slugs where Treatment Atlas is the honest next
# step: the person is looking for addiction treatment, and
# Atlas (run by Shatterproof, not Verified Aid) compares the
# licensed programs in Virginia, North Carolina, Pennsylvania,
# and West Virginia in a way this directory does not.
SITUATION_ATLAS = {
    "detox-wanted-now", "detox-no-bed-tonight",
    "overdose-survivor",
}

# Situation slugs where North Carolina's benefits screener is
# the honest next step: the person's money ran out, and
# MyFriendBen-NC (run by Code the Dream with NC 211, not
# Verified Aid) screens for benefits this directory does not
# screen for.
SITUATION_MYFRIENDBEN = {
    "lost-job-no-money", "benefits-cut-no-income",
}


# Situation slugs where a published safe place matters most.
SITUATION_SAFE_SPACES = {
    "teen-runaway", "dv-fleeing-tonight",
    "dv-wont-go-to-shelter", "child-left-at-scene",
    "lgbtq-youth", "sexual-assault", "human-trafficking",
    "supervised-visitation",
}


@app.route("/safe-spaces")
@approved_professional_required
def safe_spaces():
    """Safe spaces: National Safe Place for youth and the
    police / sheriff safe exchange zones agencies publish
    themselves (safe_spaces.py).  A curated resource page --
    it changes no listing counts."""
    return render_template("safe_spaces.html", sp=es_safe_place(),
                           zones=es_zones(),
                           checked=spmod.CHECKED)


def _packet_gap_line(db, code, zip_code):
    """One honest gap line for the tonight packet, recomputed
    from the live directory: no verified <need> near the ZIP,
    and the nearest verified one anywhere, named.  Nothing is
    taken on trust from the page that asked for the gap."""
    label = HELP_TYPES.get(code, code)
    rows = db.execute(
        "SELECT * FROM resources WHERE " + public_where()
    ).fetchall()
    matches = [r for r in rows if type_matches(r, [code])]
    if not matches:
        if es_active():
            es_label = esmod.HELP_TYPES_ES.get(code, label)
            return ("Todavía no hay %s verificado en el directorio. "
                    "Llame al 211 para ayuda local con %s."
                    % (es_label, es_label.lower()))
        return ("No verified %s in the directory yet. Call 211 "
                "for local help with %s."
                % (label, label.lower()))
    if zip_code:
        clause, params, places, nearby = zip_sql(db, zip_code)
        local_ids = {r["id"] for r in db.execute(
            "SELECT * FROM resources WHERE " + public_where()
            + " AND " + clause, params).fetchall()}
        local = [r for r in matches if r["id"] in local_ids]
        if local:
            return ""  # help exists near the ZIP after all
        def tier_key(r):
            tier = zip_tier(r, zip_code, places, nearby)
            return (tier[0] if tier else 3,
                    (r["name"] or "").lower())
        matches.sort(key=tier_key)
    else:
        matches.sort(key=lambda r: (r["name"] or "").lower())
    near = matches[0]
    where = ", ".join(p for p in (near["city"], near["state"])
                      if p)
    if es_active():
        es_label = esmod.HELP_TYPES_ES.get(code, label)
        phone = (" — llame al %s" % near["phone"]) if near["phone"] else ""
        return ("No hay %s verificado cerca del ZIP %s en el "
                "directorio. El %s verificado más cercano: %s (%s)%s."
                % (es_label, zip_code, es_label.lower(), near["name"],
                   where, phone))
    phone = (" — call %s" % near["phone"]) if near["phone"] else ""
    return ("No verified %s near ZIP %s in the directory. "
            "Nearest verified %s: %s (%s)%s."
            % (label, zip_code, label.lower(), near["name"],
               where, phone))


@app.route("/packet")
@approved_professional_required
def tonight_packet():
    """Tonight packet: one clean printable page built from the
    listings a professional picked on a results page.

    The picks travel in the URL as listing ids only -- no
    client information is in the link, and nothing is stored.
    A notes box on the page lives in the browser only.  DV
    street addresses never print (can_show_address, the same
    rule as every other page)."""
    db = get_db()
    ids, seen = [], set()
    for part in (request.args.get("ids") or "").split(","):
        part = part.strip()
        if part.isdigit() and int(part) not in seen:
            seen.add(int(part))
            ids.append(int(part))
    ids = ids[:12]
    rows = []
    for rid in ids:
        r = db.execute(
            "SELECT * FROM resources WHERE id = ? AND "
            + public_where(), (rid,)).fetchone()
        if r is not None:
            rows.append(r)
    gaps = []
    for part in (request.args.get("gaps") or "").split(","):
        code, _, zc = part.strip().partition(":")
        if code in HELP_TYPES and len(zc) == 5 and zc.isdigit():
            line = _packet_gap_line(db, code, zc)
            if line:
                gaps.append(line)
    gaps = gaps[:6]
    if not rows and not gaps:
        return redirect(url_for("index") + "#smart")
    # Getting there: the verified Medicaid ride-booking
    # blocks for the states the picked listings are in.
    nemt = [es_rides_block(s) for s in ridesmod.STATES
            if any((r["state"] or "") == s for r in rows)]
    return render_template(
        "packet.html", rows=rows, gaps=gaps, nemt=nemt,
        printed_on=idmod.now_eastern().strftime("%A, %B %d, %Y"),
        when=requested_time())


@app.route("/claim-it")
@approved_professional_required
def claim_it():
    """Claim-it money: verified, easily-missed money --
    claimable deposits, matches, credits, and state savings
    (claim_it.py), each with who should check it and the
    exact steps.  A curated resource page -- it changes no
    listing counts."""
    return render_template("claim_it.html", items=es_claim_items(),
                           checked=cimod.CHECKED)


@app.route("/funding-watch")
@approved_professional_required
def funding_watch():
    """Funding watch: the March 19, 2027 federal funding
    date under H.R.1520 (funding_watch.py) -- a dated
    heads-up, clearly not a closure notice.  A curated
    resource page -- it changes no listing counts."""
    _programs, _points, _date, _source = es_funding()
    return render_template(
        "funding_watch.html", programs=_programs,
        points=_points, date=_date,
        checked=fwmod.CHECKED, source=_source,
        url=fwmod.URL)


@app.route("/deadlines")
@approved_professional_required
def deadlines():
    """What's due: the deadline calendar (deadlines.py) --
    verified calendar dates, with per-person rhythms kept
    honestly separate from universal dates.  A curated
    resource page -- it changes no listing counts."""
    _dated, _rhythms = es_deadlines()
    return render_template(
        "deadlines.html",
        dated=sorted(_dated, key=lambda d: d["sort"]),
        rhythms=_rhythms, checked=dlmod.CHECKED)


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
    if es_active():
        tier_labels = {k: _es_tier_label(v)
                       for k, v in tier_labels.items()}
    if places:
        middle_label = ", ".join(sorted(
            {tier_labels[r["id"]] for r in groups[1]})) or (
                "Este condado" if es_active() else "This county")
    else:
        middle_label = (("Misma área de ZIP (" + zip_code[:3] + "xx)")
                        if es_active() else
                        "Same ZIP area (" + zip_code[:3] + "xx)")
    all_rows = groups[0] + groups[1] + groups[2] + groups[3]
    distance_rows = (distance_sort_rows(all_rows, zip_code)
                     if filters["sort"] == "distance" else None)
    return render_template(
        "zip.html", zip_code=zip_code, origin_zip=zip_code,
        distance_rows=distance_rows,
        ce_banners=coordinated_entry_banners(db, all_rows, places),
        serves=groups[0],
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
            flash(t("Please pick what is wrong."))
            return render_template("report.html", resource=resource)
        pro = current_professional()
        db.execute(
            "INSERT INTO reports (resource_id, reason, note, created_at,"
            " professional_id) VALUES (?, ?, ?, datetime('now'), ?)",
            (resource_id, reason, note[:2000],
             pro["id"] if pro is not None else None))
        _flag_for_recheck(db, resource_id)
        db.commit()
        return render_template("report_thanks.html", resource=resource)
    return render_template("report.html", resource=resource)


# The one-tap flag on every listing card: the four things a
# professional can say in one tap, mapped to the report
# reasons the full report form already uses.
FLAG_REASONS = ("wrong_phone", "wrong_hours", "closed", "other")


def _flag_for_recheck(db, resource_id):
    """Mark a listing 'flagged' -- the site's existing
    re-check state.  A flagged listing STAYS public with a
    'Re-check pending -- call first' badge; it is never
    hidden by a flag.  (Dec 13, 2026 lesson: a flagged state
    must not silently hide good listings.)  Only Melanie
    removes a listing, by hand, in admin."""
    db.execute(
        "UPDATE resources SET status = 'flagged'"
        " WHERE id = ? AND status = 'verified'", (resource_id,))


@app.route("/resource/<int:resource_id>/flag", methods=["POST"])
@approved_professional_required
def flag_resource(resource_id):
    """One-tap 'Flag a problem' from any listing card:
    stores a report for Melanie's admin review and marks
    the listing as being re-checked (still visible)."""
    db = get_db()
    resource = db.execute(
        "SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if resource is None or resource["status"] not in ("verified", "flagged"):
        return render_template("404.html"), 404
    reason = (request.form.get("reason") or "").strip()
    if reason not in FLAG_REASONS:
        flash(t("Pick what is wrong before flagging."))
        return redirect(request.referrer
                        or url_for("resource_detail",
                                   resource_id=resource_id))
    pro = current_professional()
    db.execute(
        "INSERT INTO reports (resource_id, reason, note, created_at,"
        " professional_id) VALUES (?, ?, ?, datetime('now'), ?)",
        (resource_id, reason, "",
         pro["id"] if pro is not None else None))
    _flag_for_recheck(db, resource_id)
    db.commit()
    if es_active():
        flash("Gracias — %s quedó marcado para una nueva "
              "verificación. Sigue en el directorio con una nota de "
              "'llame primero' mientras lo revisamos."
              % resource["name"])
    else:
        flash("Thanks — %s is flagged for a re-check. It stays listed "
              "with a 'call first' note while we check it."
              % resource["name"])
    return redirect(request.referrer
                    or url_for("resource_detail",
                               resource_id=resource_id))



# ---------------------------------------------------------------------------
# Right Now — the centerpiece
# ---------------------------------------------------------------------------

def _location_args():
    # Tonight's describe form posts (typed words never belong in a
    # web address); every other page still reads its query string.
    def _get(name):
        return (request.form.get(name) if request.method == "POST"
                else request.args.get(name)) or request.args.get(name) or ""
    zip_code, county = _get("zip").strip(), _get("county").strip()
    # The visible place dropdown: a picked place wins over the
    # typing box, so nobody has to clear one to use the other.
    location = _get("location_choice").strip() or _get("location").strip()
    if _get("location_choice").strip():
        zip_code, county = "", ""
    if location and not zip_code and not county:
        if len(location) == 5 and location.isdigit():
            zip_code = location
        else:
            county = location
    return {
        "zip_code": zip_code,
        "state": _get("state").strip().upper(),
        "county": county,
        "location": location or zip_code or county,
    }


def _county_options(db):
    return db.execute(
        "SELECT DISTINCT state, county FROM resources"
        " WHERE is_national = 0 AND county != '' AND "
        + public_where() + " ORDER BY state, county").fetchall()

_place_cache = {"at": 0, "data": None}


def place_options():
    """Every county and city really covered, for visible dropdowns.

    Melanie, Dec 10, 2026: some people will not know to click
    inside a box to get the full list of places, so every place
    box gets an obvious dropdown with a down arrow, and typing
    still works. Counties are coverage, the same thing the public
    county-proof page asks about; the city list is for approved
    professionals and the owner only. Domestic-violence and
    hidden-address listings never add a city. Cached ten minutes
    so a page never re-reads the whole directory for a picker.
    """
    now = time.time()
    if _place_cache["data"] is None or now - _place_cache["at"] > 600:
        db = get_db()
        counties = {}
        for r in _county_options(db):
            if r["state"] in STATES:
                counties.setdefault(r["state"], []).append(r["county"])
        cities = {}
        for r in db.execute(
                "SELECT DISTINCT state, city FROM resources"
                " WHERE is_national = 0 AND city != ''"
                " AND category != 'domestic_violence'"
                " AND COALESCE(hide_address, 0) = 0 AND "
                + public_where() + " ORDER BY state, city").fetchall():
            if r["state"] in STATES:
                cities.setdefault(r["state"], []).append(r["city"])
        order = [c for c in ("NC", "VA", "SC", "TN", "GA", "WV")
                 if c in counties] + sorted(
                     c for c in counties
                     if c not in ("NC", "VA", "SC", "TN", "GA", "WV"))
        _place_cache.update(at=now, data={
            "counties": [(c, counties[c]) for c in order],
            "cities": [(c, cities.get(c, [])) for c in order
                       if cities.get(c)]})
    data = _place_cache["data"]
    if pro_can_use_directory(current_professional()) or session.get("is_admin"):
        return data
    return {"counties": [], "cities": []}


# The site's own public coverage numbers -- how many listings,
# in which states and counties, of which kinds -- change only
# when a listing is added, edited, or taken down, and counting
# them means scanning the whole directory. The preview page and
# the signed-in home page were re-counting on every single
# visit, and on the hosted database every count is a trip over
# the network. So the finished counts are kept for five
# minutes and shared by everyone: they are public numbers,
# the same for every reader, never anything about a user or
# their account. A listing change can take up to five minutes
# to show in these totals -- the listings themselves, and
# everything a search returns, are always read fresh.
_counts_cache = {}
_COUNTS_TTL_SECONDS = 300


def _public_counts(key, build):
    """Run build() at most once per TTL for a counts key."""
    now = time.time()
    hit = _counts_cache.get(key)
    if hit is not None and now - hit[0] < _COUNTS_TTL_SECONDS:
        return hit[1]
    value = build()
    _counts_cache[key] = (now, value)
    return value


def place_datalist_once():
    """True the first time a page asks, so the shared place list
    is printed once however many place boxes the page has."""
    if g.get("place_datalist_done"):
        return False
    g.place_datalist_done = True
    return True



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
    ce_banners = []
    if places:
        rows, scope, nearby = listings_for_places(
            db, places,
            include_nearby=request.args.get("nearby") != "0",
            origin_zip=loc["zip_code"])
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
        if filters["sort"] == "distance" and loc["zip_code"]:
            # Within each status group; hidden first, never buried.
            groups = {k: distance_sort_rows(v, loc["zip_code"])
                      for k, v in groups.items()}
        ce_banners = coordinated_entry_banners(db, rows, places)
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
        unknown_hours_excluded=unknown_hours_excluded,
        origin_zip=loc["zip_code"], ce_banners=ce_banners, **loc)


# ---------------------------------------------------------------------------
# Situation pages
# ---------------------------------------------------------------------------

def _situation_listings(db, situation, places, when, origin_zip=""):
    """First call, backups, and tomorrow — real listings only.

    Ranked local before linked before nationwide, then 24/7, open,
    unknown (call), closed, then the order of help types in the
    situation. A listing is never repeated across the three lists,
    and a kind with no verified listing stays honestly empty.
    """
    rows, scope, nearby = listings_for_places(db, places, origin_zip=origin_zip)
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


# ---------------------------------------------------------------------------
# Questions others asked (Melanie, Dec 10, 2026)
#
# A professional whose question is not already answered -- "can
# they bring their pet to the shelter?" -- can send it in, so the
# cleaned-up question and what to do can help the next person.
# Safety, by design:
# - Approved + paid professionals only, same gate as the directory.
# - The record holds NO asker identity at all: no name, no email,
#   no account id. There is no column to put one in.
# - Nothing is auto-published. A question sits pending until
#   Melanie rewrites it in her own words and writes the answer in
#   Admin, or deletes it. Tonight's typed describe box is still
#   never stored; only this explicit Send button stores anything.
# - Before sending, the asker sees similar published answers and
#   the matching situation plans and searches, so they get help
#   right now instead of only a queue.
# ---------------------------------------------------------------------------

QUESTION_MAX = 500
QUESTION_ANSWER_MAX = 2000


def _question_fields(form, require_answer=False):
    """Clean, bounded question fields, or (None, plain problem)."""
    question = " ".join((form.get("question") or "").split())
    answer = (form.get("answer") or "").strip()
    county = " ".join((form.get("county") or "").split())
    state = (form.get("state") or "").strip().upper()
    category = (form.get("category") or "").strip()
    situation = (form.get("situation") or "").strip()
    if len(question) < 5:
        return None, t("Please write the question in a few plain words.")
    if len(question) > QUESTION_MAX:
        return None, (("Por favor mantenga la pregunta en menos de "
                       "%d caracteres, sin datos del cliente."
                       % QUESTION_MAX) if es_active() else
                      ("Please keep the question under %d characters, "
                       "with no client details." % QUESTION_MAX))
    if require_answer and not answer:
        return None, t("Write the answer -- what to do -- before publishing.")
    if len(answer) > QUESTION_ANSWER_MAX:
        return None, (("Por favor mantenga la respuesta en menos de "
                       "%d caracteres." % QUESTION_ANSWER_MAX)
                      if es_active() else
                      ("Please keep the answer under %d characters."
                       % QUESTION_ANSWER_MAX))
    if len(county) > 60 or not re.fullmatch(r"[A-Za-z .'-]*", county):
        return None, t("County is just a general county name, like Rockingham.")
    if state and state not in STATES:
        return None, t("State is just two letters, like NC or VA.")
    return {"question": question, "answer": answer, "county": county,
            "state": state,
            "category": category if category in CATEGORIES else "",
            "situation": situation if situation in sitmod.SITUATIONS else ""}, ""


def _published_questions(db):
    return db.execute(
        "SELECT * FROM community_questions WHERE status = 'published'"
        " ORDER BY published_at DESC, id DESC").fetchall()


def _questions_by_situation(db):
    """Published answers grouped under their situation, so they
    live inside the Situations section where people look. The
    empty key holds answers that fit no one situation."""
    grouped = {}
    for row in _published_questions(db):
        slug = row["situation"] if row["situation"] in sitmod.SITUATIONS else ""
        grouped.setdefault(slug, []).append(row)
    return grouped


def _question_matches(rows, text, limit=None):
    """Published answers sharing real words with the text, best
    first. The same plain token rules as directory search; a hit
    in the question itself counts double."""
    tokens = set(query_tokens(text))
    if not tokens:
        return []
    scored = []
    for row in rows:
        in_question = tokens & set(query_tokens(row["question"]))
        in_rest = tokens & set(query_tokens(
            "%s %s" % (row["answer"] or "",
                       CATEGORIES.get(row["category"], ""))))
        score = 2 * len(in_question) + len(in_rest - in_question)
        if score:
            scored.append((score, row))
    scored.sort(key=lambda x: -x[0])
    rows_out = [row for _score, row in scored]
    return rows_out[:limit] if limit else rows_out


def _question_help_now(db, fields):
    """What already exists for these words: similar published
    answers, situation plans, and directory searches, through the
    existing fixed keyword rules -- not AI, nothing invented."""
    matched = sitmod.match_situation_text(fields["question"])
    searches, seen = [], set()
    for need in matched["needs"]:
        for code in need["types"]:
            if code in HELP_TYPES and code not in seen:
                seen.add(code)
                searches.append((code, HELP_TYPES[code]))
    return {"similar": _question_matches(
                _published_questions(db), fields["question"], limit=5),
            "situations": [(slug, sitmod.SITUATIONS[slug]["title"])
                           for slug in matched["slugs"]],
            "searches": searches[:6], "chips": matched["chips"]}


@app.route("/questions")
@approved_professional_required
def questions_index():
    db = get_db()
    q = (request.args.get("q") or "").strip()[:100]
    category = (request.args.get("category") or "").strip()
    category = category if category in CATEGORIES else ""
    rows = _published_questions(db)
    if category:
        rows = [r for r in rows if r["category"] == category]
    if q:
        rows = _question_matches(rows, q)
    state = (request.args.get("state") or "").strip().upper()
    return render_template(
        "questions.html", rows=rows, q=q, category=category,
        prefill_county=(request.args.get("county") or "").strip()[:60],
        prefill_state=state if state in STATES else "")


@app.route("/questions/ask", methods=["POST"])
@approved_professional_required
def questions_ask():
    """Check what already answers it first; store only on the
    explicit second Send, and store no identity with it."""
    db = get_db()
    fields, problem = _question_fields(request.form)
    if problem:
        flash(problem)
        return redirect(url_for("questions_index"))
    help_now = _question_help_now(db, fields)
    if not fields["situation"] and help_now["situations"]:
        # A starting guess from the fixed word rules only; the
        # asker can change it below and Melanie has the final say.
        fields["situation"] = help_now["situations"][0][0]
    sent = request.form.get("step") == "send"
    if sent:
        db.execute(
            "INSERT INTO community_questions"
            " (question, answer, category, situation, county, state,"
            "  status, created_at, published_at)"
            " VALUES (?, '', ?, ?, ?, ?, 'pending', datetime('now'), NULL)",
            (fields["question"], fields["category"], fields["situation"],
             fields["county"], fields["state"]))
        db.commit()
    return render_template("question_check.html", fields=fields,
                           sent=sent, help_now=help_now,
                           situation_options=sitmod.SITUATIONS)


# ---------------------------------------------------------------------------
# Reviews — professionals say how Verified Aid works for them
# ---------------------------------------------------------------------------
# A professional with full access can leave a review. It never
# shows on its own: Melanie reads every one in Admin and
# approves it by hand, like sign ups. Approved reviews show on
# the landing page, where people who have not signed up yet can
# read them, and on the Reviews tab for professionals. Nothing
# here is ever made up — with no approved reviews, no section
# shows at all.

REVIEW_MAX = 1000


def _approved_reviews(db, limit=None):
    """Approved reviews only, newest first. A review that is
    still waiting — or was never approved — is on no page."""
    sql = ("SELECT * FROM reviews WHERE approved = 1"
           " ORDER BY created_at DESC, id DESC")
    if limit:
        sql += " LIMIT %d" % int(limit)
    return db.execute(sql).fetchall()


def _review_fields(form, pro):
    """Clean up a review someone sent. The name, organization,
    and role come prefilled from their account; they can fix
    them before sending. Returns (fields, problem)."""
    name = (form.get("name") or "").strip()[:80] \
        or (pro["name"] or "").strip()[:80]
    organization = (form.get("organization") or "").strip()[:120] \
        or (pro["organization"] or "").strip()[:120]
    role = (form.get("role") or "").strip()[:80] \
        or (pro["role"] or "").strip()[:80]
    review = (form.get("review") or "").strip()
    try:
        rating = int(form.get("rating") or "")
    except (TypeError, ValueError):
        rating = 0
    if not name:
        return None, t("Please put your name with your review.")
    if rating < 1 or rating > 5:
        return None, t("Pick how many stars — 1 to 5.")
    if not review:
        return None, t("Please write your review first.")
    if len(review) > REVIEW_MAX:
        return None, t("Please keep your review under 1,000"
                       " characters.")
    return {"name": name, "organization": organization,
            "role": role, "rating": rating,
            "review": review}, ""


@app.route("/reviews")
@approved_professional_required
def reviews_index():
    pro = current_professional()
    return render_template(
        "reviews.html", rows=_approved_reviews(get_db()), pro=pro)


@app.route("/reviews/leave", methods=["POST"])
@approved_professional_required
def reviews_leave():
    """Save a review as waiting. It shows nowhere until Melanie
    approves it in Admin — the same rule as a new sign up."""
    pro = current_professional()
    fields, problem = _review_fields(request.form, pro)
    if problem:
        flash(problem)
        return redirect(url_for("reviews_index"))
    db = get_db()
    db.execute(
        "INSERT INTO reviews"
        " (professional_id, name, organization, role, rating,"
        "  review, created_at, approved)"
        " VALUES (?, ?, ?, ?, ?, ?, datetime('now'), 0)",
        (pro["id"], fields["name"], fields["organization"],
         fields["role"], fields["rating"], fields["review"]))
    db.commit()
    flash(t("Thank you. Your review is saved — it shows on the"
            " site after Melanie reads it and approves it"
            " by hand."))
    return redirect(url_for("reviews_index"))


@app.route("/situations")
@approved_professional_required
def situations_index():
    # The visible situation dropdown: picking one opens it, with
    # the place already chosen carried along.
    go = (request.args.get("go") or "").strip()
    if go in sitmod.SITUATIONS:
        loc = _location_args()
        return redirect(url_for("situation_detail", slug=go,
                                zip=loc["zip_code"], county=loc["county"],
                                state=loc["state"]))
    return render_template(
        "situations.html", situations=es_situations(),
        groups=es_grouped_situations(),
        county_options=_county_options(get_db()),
        questions_by_situation=_questions_by_situation(get_db()),
        disclaimer=es_situations_disclaimer(), **_location_args())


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
    found = (_situation_listings(db, situation, places, when, loc["zip_code"])
             if places else None)
    return render_template(
        "situation.html", slug=slug,
        situation=es_situation(slug, situation),
        places=places, label=label, problem=problem, found=found,
        when=when, disclaimer=es_situations_disclaimer(),
        origin_zip=loc["zip_code"],
        ce_banners=(coordinated_entry_banners(
            db, found["first"] + found["backups"], places) if found else []),
        script=_es_situation_call_script(
            situation, found["first"][0] if found and found["first"] else None),
        situation_questions=_questions_by_situation(db).get(slug, []),
        form_playbooks=es_playbooks(ofmod.playbooks_for_situation(slug)),
        official_forms=es_forms(ofmod.forms_for_situation(slug)),
        nationwide_group=SITUATION_NATIONWIDE.get(slug, ""),
        show_safe_spaces=slug in SITUATION_SAFE_SPACES,
        show_atlas=slug in SITUATION_ATLAS,
        show_myfriendben=slug in SITUATION_MYFRIENDBEN,
        show_claim_it=slug in ("lost-job-no-money",
                                "benefits-cut-no-income"),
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
    found = (_situation_listings(db, situation, places, when, loc["zip_code"])
             if places else None)
    return render_template(
        "handout_situation.html", slug=slug,
        situation=es_situation(slug, situation),
        label=label, problem=problem, found=found, when=when,
        disclaimer=es_situations_disclaimer(),
        printed=idmod.now_eastern(),
        expires=print_expiry(idmod.now_eastern()),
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
        expires=print_expiry(idmod.now_eastern()),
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
        ce_banners=coordinated_entry_banners(db, rows, places),
        help_type=help_type, printed=idmod.now_eastern(), expires=print_expiry(idmod.now_eastern()),
        disclaimer=sitmod.DISCLAIMER,
        large_print=request.args.get("large") == "1")


def _statewide_rows(db, states):
    """Blank-county statewide rows listings_for_places() misses."""
    states = sorted(states)
    if not states:
        return []
    return db.execute(
        "SELECT * FROM resources WHERE " + public_where()
        + " AND is_national = 0 AND COALESCE(county,'') = ''"
        + " AND state IN (%s) ORDER BY state, name"
        % ",".join("?" * len(states)), states).fetchall()


@app.route("/meetings/handout")
@approved_professional_required
def meetings_handout():
    """Printable official meeting finders for one county/ZIP.
    Finders only -- no copied schedule, no open-now claim, no DV
    listing or address ever, dated with a 30-day expiry."""
    db = get_db()
    loc = _location_args()
    places, label, problem = resolve_location(
        db, loc["zip_code"], loc["state"], loc["county"])
    if places:
        rows, scope, _nearby = listings_for_places(
            db, places, origin_zip=loc["zip_code"])
        statewide = _statewide_rows(db, {s for _c, s in places})
    else:  # honest problem + national finders still help
        rows = db.execute("SELECT * FROM resources WHERE "
            + public_where() + " AND is_national = 1").fetchall()
        scope, statewide = {r["id"]: 2 for r in rows}, []
    seen, sections = set(), []

    def take(candidates):
        out = []
        for r in filter_by_help_type(candidates, "support_groups"):
            if r["id"] in seen or r["category"] == "domestic_violence":
                continue
            seen.add(r["id"])
            out.append(r)
        return sorted(out, key=lambda r: r["name"].lower())

    for title, cand in (
        ("Start here today — your state", statewide),
        ("Local support groups in Verified Aid",
         [r for r in rows if scope.get(r["id"]) == 0]),
        ("Nearby counties", [r for r in rows if scope.get(r["id"]) == 1]),
        ("National official finders",
         [r for r in rows if scope.get(r["id"]) == 2])):
        sections.append((t(title), take(cand)))
    printed = idmod.now_eastern()
    return render_template(
        "handout_meetings.html", label=label, problem=problem,
        sections=sections, disclaimer=es_situations_disclaimer(),
        printed=printed, expires=print_expiry(printed),
        large_print=request.args.get("large") == "1", **loc)



# ---------------------------------------------------------------------------
# Calm P0/P1: Tonight first, everything else one tap behind More
# ---------------------------------------------------------------------------

_onscene_client = None


def get_onscene_client():
    global _onscene_client
    if _onscene_client is None:
        _onscene_client = osmod.OnSceneClient(timeout=4)
    return _onscene_client


def _weather(loc, places):
    """Official NWS only for NC/VA, only when a place is known.
    Four-second client timeouts and module caching keep a feed
    outage from hanging the page; feed-down dicts render as such."""
    states = sorted({st for _c, st in places if st in osmod.STATES})
    if not states:
        return {"alerts": [], "forecast": None, "states": []}
    client = get_onscene_client()
    alerts = []
    for st in states:
        try:
            alerts.append(client.nws_alerts(st))
        except Exception:  # noqa: BLE001 - page must still help
            alerts.append({"status": "unavailable", "area": st, "alerts": [],
                           "message": ("El servicio del National Weather Service no está disponible. Use el enlace oficial."
                                       if es_active() else
                                       "National Weather Service feed unavailable. Use the official link."),
                           "official_url": "https://api.weather.gov/alerts/active?area=" + st})
    point = geo.zip_centroid(loc["zip_code"]) if loc["zip_code"] else None
    if point is None and places:
        county, state = sorted(places)[0]
        point = geo.county_centroid(state, county)
    forecast = None
    if point:
        try:
            forecast = client.nws_tonight_low(point[0], point[1])
        except Exception:  # noqa: BLE001
            forecast = {"status": "unavailable", "tonight": None,
                        "message": ("El pronóstico del National Weather Service no está disponible. Llame para confirmar."
                                    if es_active() else
                                    "National Weather Service forecast unavailable. Call to confirm.")}
    return {"alerts": alerts, "forecast": forecast, "states": states}


def _low_f(weather):
    f = (weather or {}).get("forecast") or {}
    return (f.get("tonight") or {}).get("low_f") if f.get("status") == "ok" else None


@app.route("/more")
@approved_professional_required
def more():
    return render_template("more.html", modes=localize(upmod.MODES))


@app.route("/invite")
@approved_professional_required
def invite_coworker():
    """The invite page: a ready-made note a professional can
    copy and send to a coworker with their own email or text.
    The site sends nothing and keeps no list of who was
    invited. Melanie still approves every account by hand —
    the invite only shows a coworker where the door is."""
    return render_template(
        "invite.html",
        signup_url=url_for("pro_signup", _external=True))


@app.route("/suggest", methods=["GET", "POST"])
@approved_professional_required
def suggest_a_place():
    """Tell us what we missed: a professional names a place
    the directory does not have yet. The suggestion lands in
    Melanie's admin queue and nowhere else — it is not a
    listing, nothing shows in the directory from this form,
    and Melanie checks every suggestion by hand before a
    place is added, the same as always."""
    if request.method == "POST":
        place_name = (request.form.get("place_name") or "").strip()
        help_kind = (request.form.get("help_kind") or "").strip()
        if not place_name or not help_kind:
            flash("Please name the place and the kind of help it offers.")
            return render_template("suggest.html")
        pro = current_professional()
        db = get_db()
        db.execute(
            "INSERT INTO place_suggestions (place_name, city,"
            " county, state, help_kind, phone, website, notes,"
            " suggested_by_id, suggested_by_name,"
            " suggested_by_email, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,"
            " datetime('now'))",
            (place_name[:200],
             (request.form.get("city") or "").strip()[:80],
             (request.form.get("county") or "").strip()[:80],
             (request.form.get("state") or "").strip().upper()[:2],
             help_kind[:200],
             (request.form.get("phone") or "").strip()[:60],
             (request.form.get("website") or "").strip()[:500],
             (request.form.get("notes") or "").strip()[:3000],
             pro["id"] if pro else None,
             pro["name"] if pro else "",
             pro["work_email"] if pro else ""))
        db.commit()
        return render_template("suggest_thanks.html")
    return render_template("suggest.html")


def _described_sections(rows, scope, when, needs):
    """Tonight sections for typed words: danger first, then a
    shelter and a meal of their own, then each other matched need,
    then crisis. Real listings only, through _pick_rows; a listing
    is never repeated, a help type is never tried twice (so a gap
    is never faked by a listing already shown above), and a need
    with nothing verified stays on the page saying so."""
    used, attempted, sections = set(), set(), []

    def add(title, codes, shelter=False):
        title = localize(title)
        codes = [c for c in codes if c not in attempted]
        if not codes:
            return
        attempted.update(codes)
        picked = []
        for code in codes:
            if len(picked) >= 5:
                break
            picked += _pick_rows(rows, scope, [code], when,
                                 min(2, 5 - len(picked)), used)
        sections.append({"title": title, "rows": picked,
                         "shelter": shelter})

    for need in needs:
        if need["urgent"]:
            add(need["title"], need["types"])
    add("Warm place / shelter tonight",
        ["winter_shelter", "warming_station", "emergency_shelter"],
        shelter=True)
    add("Hot meal or food", ["hot_meals", "food_pantry_groceries"])
    for need in needs:
        if not need["urgent"]:
            add(need["title"], need["types"])
    add("Crisis help", ["crisis_suicide_help", "domestic_violence"])
    return sections


@app.route("/tonight", methods=["GET", "POST"])
@approved_professional_required
def tonight():
    """One tap: warm place, hot meal, crisis, Coordinated Entry,
    weather, what to bring, print. Short lists; depth is linked,
    not dumped."""
    db = get_db(); loc = _location_args(); when = requested_time()
    places, label, problem = resolve_location(db, loc["zip_code"], loc["state"], loc["county"])
    # Typed words arrive by POST only, are keyword-matched in
    # memory for this one page, and are never stored or logged.
    situation_text = ((request.form.get("situation_text") or "")[:500].strip()
                      if request.method == "POST" else "")
    described = (sitmod.match_situation_text(situation_text)
                 if situation_text else None)
    plan = None
    if places:
        rows, scope, nearby = listings_for_places(db, places, origin_zip=loc["zip_code"])
        sections = (_described_sections(rows, scope, when, described["needs"])
                    if described and described["needs"] else [])
        used = set()
        warm = ([r for x in sections if x["shelter"] for r in x["rows"]]
                if sections else
                _pick_rows(rows, scope, ["winter_shelter", "warming_station", "emergency_shelter"], when, 3, used))
        meal = ([] if sections else
                _pick_rows(rows, scope, ["hot_meals", "food_pantry_groceries"], when, 2, used))
        crisis = ([] if sections else
                  _pick_rows(rows, scope, ["crisis_suicide_help"], when, 2, used)
                  + _pick_rows(rows, scope, ["domestic_violence"], when, 1, used))
        weather = _weather(loc, places)
        low = _low_f(weather)
        bring, seen = [], set()
        for r in ([r for x in sections for r in x["rows"]]
                  if sections else warm + meal + crisis):
            text = (r["what_to_bring"] or "").strip()
            if text and text.lower() not in seen:
                seen.add(text.lower()); bring.append((r["name"], text))
        states = sorted({st for _c, st in places if st in osmod.STATES})
        docs = [c for st in states for c in osmod.guide_cards(st)
                if c["slug"].endswith("-documents")]
        plan = {"warm": warm, "meal": meal, "crisis": crisis,
                "sections": sections, "scope": scope,
                "nearby": nearby, "weather": weather,
                "thresholds": {r["id"]: osmod.threshold_comparison(low, r) for r in warm},
                "bring": bring, "docs": docs,
                "ce_banners": coordinated_entry_banners(db, rows, places)}
    printed = idmod.now_eastern()
    return render_template("tonight.html", places=places, label=label,
                           problem=problem, plan=plan, when=when,
                           origin_zip=loc["zip_code"], printed=printed,
                           expires=print_expiry(printed),
                           large_print=(request.args.get("large") == "1"
                                        or request.form.get("large") == "1"),
                           described=localize(described),
                           situation_text=situation_text,
                           situations=es_situations(),
                           disclaimer=es_situations_disclaimer(),
                           county_options=_county_options(db), **loc)


@app.route("/border")
@approved_professional_required
def border():
    """NC/VA border mode: the state line is not a filter."""
    db = get_db(); zip_code = (request.args.get("zip") or "").strip()
    # One typed place box (Dec 19, 2026 dedupe): "location" carries
    # a ZIP or a place name; zip and location_choice from older
    # links keep working.
    location = ((request.args.get("location") or "").strip()
                or (request.args.get("location_choice") or "").strip())
    if len(location) == 5 and location.isdigit():
        zip_code = location
    help_type = requested_help_type(); when = requested_time(); rows = []; places = set()
    if len(zip_code) == 5 and zip_code.isdigit():
        clause, params, places, nearby = zip_sql(db, zip_code)
        found = db.execute("SELECT * FROM resources WHERE " + public_where()
                           + " AND " + clause, params).fetchall()
        found = [r for r in found if zip_tier(r, zip_code, places, nearby) is not None]
        rows = distance_sort_rows(filter_by_help_type(found, help_type), zip_code)[:50]
    elif location:
        # A typed county or city: that place and the places linked
        # to it, across the state line, no distance claimed without
        # a ZIP.
        places, _label, _problem = resolve_location(
            db, "", "", location)
        if places:
            found, scope, _nearby = listings_for_places(db, places)
            rows = sorted(filter_by_help_type(found, help_type),
                          key=lambda r: (scope.get(r["id"], 2),
                                         (r["name"] or "").lower()))[:50]
    return render_template("border.html", zip_code=zip_code, origin_zip=zip_code,
                           location=location,
                           rows=rows, help_type=help_type, when=when, places=places)


@app.route("/forms")
@approved_professional_required
def forms_index():
    return render_template("forms.html",
                           playbooks=es_playbooks(ofmod.playbooks()),
                           counts=ofmod.counts(),
                           disclaimer=es_disclaimer())


@app.route("/forms/<slug>")
@approved_professional_required
def form_playbook(slug):
    p = ofmod.playbook_by_slug(slug)
    if p is None:
        return render_template("404.html"), 404
    return render_template("form_playbook.html", p=es_playbook(p),
                           forms=es_forms(ofmod.forms_for_playbook(slug)),
                           situations=es_situations(),
                           disclaimer=es_disclaimer())


@app.route("/forms/<slug>/worksheet")
@approved_professional_required
def form_worksheet(slug):
    """One blank printable sheet. Paper only: GET only, nothing
    submitted or stored."""
    p = ofmod.playbook_by_slug(slug)
    if p is None:
        return render_template("404.html"), 404
    return render_template("form_worksheet.html", p=es_playbook(p),
                           disclaimer=es_disclaimer(),
                           large_print=request.args.get("large") == "1")


@app.route("/modes")
@approved_professional_required
def modes_index():
    return render_template("modes.html", modes=localize(upmod.MODES))


@app.route("/modes/<slug>")
@approved_professional_required
def mode_detail(slug):
    mode = upmod.mode_by_slug(slug)
    if mode is None:
        return render_template("404.html"), 404
    db = get_db(); loc = _location_args(); when = requested_time()
    places, label, problem = resolve_location(db, loc["zip_code"], loc["state"], loc["county"])
    rows, scope = [], {}
    if places:
        all_rows, scope, _n = listings_for_places(db, places, origin_zip=loc["zip_code"])
        used = set()
        for code in mode["help_types"]:
            rows += _pick_rows(all_rows, scope, [code], when, 2, used)
        rows = rows[:12]
    return render_template("mode.html", mode=localize(mode), places=places, label=label,
                           problem=problem, rows=rows, scope=scope, when=when,
                           origin_zip=loc["zip_code"], situations=es_situations(),
                           job_forms=localize(mtmod.forms_for(mode["slug"])),
                           official_links=localize(mtmod.official_links_for(mode["slug"])),
                           form_playbooks=es_playbooks(ofmod.playbooks_for_job(mode["slug"])),
                           county_options=_county_options(db), **loc)


@app.route("/modes/<slug>/forms/<form_slug>")
@approved_professional_required
def mode_form(slug, form_slug):
    """One blank printable sheet. Paper only: nothing is submitted
    or stored, so this route only ever answers a GET."""
    mode = upmod.mode_by_slug(slug)
    form = mtmod.form_by_slug(slug, form_slug) if mode else None
    if form is None:
        return render_template("404.html"), 404
    return render_template("mode_form.html", mode=localize(mode),
                           form=localize(form),
                           disclaimer=localize(mtmod.DISCLAIMER),
                           large_print=request.args.get("large") == "1")


@app.route("/frontline")
@approved_professional_required
def frontline_home():
    """No job picked: go back to the last one this session
    picked, or to the full list of jobs."""
    slug = session.get("frontline_mode") or ""
    if flmod.mode_by_slug(slug):
        return redirect(url_for("frontline_mode", slug=slug))
    return redirect(url_for("modes_index"))


@app.route("/frontline/<slug>")
@approved_professional_required
def frontline_mode(slug):
    """Tonight-first help for one job (Melanie, Dec 25, 2026).

    The same listings as everywhere else, cut down to the kinds
    of help this job needs most and grouped the way the
    Right Now page groups them: winter and warming first, then
    open or answering 24/7, then open now from published hours,
    then hours not published (shown, never hidden -- call), then
    closed.  Local before nearby before nationwide, and inside
    a group, open and answering before unknown before closed.
    Nothing new is listed and nothing is guessed; this is only
    a faster way into the directory a professional already has.
    """
    mode = flmod.mode_by_slug(slug)
    if mode is None:
        return render_template("404.html"), 404
    session["frontline_mode"] = mode["slug"]
    db = get_db()
    loc = _location_args()
    when = requested_time()
    places, label, problem = resolve_location(
        db, loc["zip_code"], loc["state"], loc["county"])
    groups = {"winter": [], "always": [], "open": [],
              "unknown": [], "closed": []}
    scope, nearby, total = {}, [], 0
    if places:
        rows, scope, nearby = listings_for_places(
            db, places, origin_zip=loc["zip_code"])
        matched = [r for r in rows
                   if type_matches(r, mode["help_types"]) is not None]
        matched.sort(key=lambda r: (
            scope.get(r["id"], 2), status_rank(r, when),
            (r["name"] or "").lower()))
        total = len(matched)
        for r in matched:
            if is_winter(r):
                groups["winter"].append(r)
            elif is_24_7(r):
                groups["always"].append(r)
            else:
                groups[idmod.resource_open_status(r, when)].append(r)
    spanish = es_active()
    return render_template(
        "frontline.html", mode=flmod.display_mode(mode, spanish=spanish),
        modes=flmod.display_modes(spanish=spanish),
        situations=es_situations(),
        places=places, label=label, problem=problem, groups=groups,
        scope=scope, nearby=nearby, total=total, when=when,
        county_options=_county_options(db), **loc)


@app.route("/patrol-sheet/<state>/<county>")
@approved_professional_required
def patrol_sheet(state, county):
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db(); places, label, problem = resolve_location(db, "", state, county)
    if not places:
        return render_template("404.html"), 404
    (county, state), = places; when = requested_time()
    rows, scope, nearby = listings_for_places(db, places); used = set()
    sections = []
    for title, codes, limit in (
            ("Warm place tonight", ["winter_shelter", "warming_station", "emergency_shelter"], 4),
            ("Crisis", ["crisis_suicide_help"], 3),
            ("Domestic violence hotline", ["domestic_violence"], 2),
            ("Hot meal", ["hot_meals"], 3),
            ("Ride", ["transportation"], 2)):
        sections.append((t(title), _pick_rows(rows, scope, codes, when, limit, used)))
    printed = idmod.now_eastern()
    return render_template("patrol_sheet.html", state=state, county=county, label=label,
                           sections=sections, scope=scope, when=when,
                           ce_banners=coordinated_entry_banners(db, rows, places),
                           printed=printed, expires=print_expiry(printed),
                           large_print=request.args.get("large") == "1",
                           disclaimer=es_situations_disclaimer())


@app.route("/season-calendar")
@approved_professional_required
def season_calendar():
    db = get_db(); state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip(); calendar = None
    if state in STATES:
        where = [public_where(), "state = ?", "is_national = 0"]; params = [state]
        if county:
            where.append("lower(county) = lower(?)"); params.append(county)
        else:
            where.append("(COALESCE(season_status,'') != '' OR COALESCE(season_dates,'') != ''"
                         " OR help_types LIKE '%winter_shelter%' OR help_types LIKE '%warming_station%'"
                         " OR lower(COALESCE(name,'') || ' ' || COALESCE(description,'')) LIKE '%cooling%'"
                         " OR lower(COALESCE(name,'') || ' ' || COALESCE(description,'')) LIKE '%summer meal%')")
        rows = db.execute("SELECT * FROM resources WHERE " + " AND ".join(where)
                          + " ORDER BY county, name", params).fetchall()
        calendar = upmod.calendar_entries(rows)
    return render_template("season_calendar.html", state=state, county=county,
                           calendar=calendar, county_options=_county_options(db))


@app.route("/benefits")
@approved_professional_required
def benefits():
    db = get_db(); state = (request.args.get("state") or "NC").strip().upper()
    if state not in ("NC", "VA"): state = "NC"
    topic = (request.args.get("topic") or "").strip()
    county = (request.args.get("county") or "").strip(); local = []
    if county:
        rows = db.execute("SELECT * FROM resources WHERE state = ? AND lower(county) = lower(?)"
                          " AND is_national = 0 AND " + public_where() + " ORDER BY name",
                          (state, county)).fetchall()
        local = filter_by_help_type(rows, "public_benefits")[:10]
    return render_template("benefits.html", state=state, topic=topic, county=county,
                           doors=localize(upmod.doors_for(state, topic or None)), local=local,
                           when=requested_time(), county_options=_county_options(db))


@app.route("/changes")
@approved_professional_required
def changes():
    """What changed this week by default. Listing facts only."""
    db = get_db(); state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip()
    try: days = min(365, max(1, int(request.args.get("days") or 7)))
    except ValueError: days = 7
    where, params = [], []
    if request.args.get("all") != "1":
        where.append("detected_at >= ?")
        params.append((idmod.now_eastern().date() - datetime.timedelta(days=days)).isoformat())
    if state: where.append("state = ?"); params.append(state)
    if county: where.append("lower(county) = lower(?)"); params.append(county)
    sql = "SELECT * FROM listing_changes"
    if where: sql += " WHERE " + " AND ".join(where)
    rows = db.execute(sql + " ORDER BY detected_at DESC, id DESC LIMIT 200", params).fetchall()
    return render_template("changes.html", rows=rows, state=state, county=county,
                           days=days, show_all=request.args.get("all") == "1")


@app.route("/on-scene")
@approved_professional_required
def on_scene():
    db = get_db(); loc = _location_args(); when = requested_time()
    places, label, problem = resolve_location(db, loc["zip_code"], loc["state"], loc["county"])
    disaster = request.args.get("disaster") == "1" or os.environ.get("VERIFIED_AID_DISASTER_MODE") == "1"
    weather = {"alerts": [], "forecast": None, "states": []}
    winter, thresholds, cards, scope, fema = [], {}, [], {}, None
    states = sorted({st for _c, st in places if st in osmod.STATES})
    if places:
        rows, scope, _n = listings_for_places(db, places, origin_zip=loc["zip_code"])
        weather = _weather(loc, places); low = _low_f(weather)
        winter = [r for r in rows if is_winter(r) and scope.get(r["id"], 2) < 2][:12]
        thresholds = {r["id"]: osmod.threshold_comparison(low, r) for r in winter}
        cards = osmod.onscene_listings(rows)
        if disaster and states:
            try:
                fema = get_onscene_client().fema_disaster_shelters(
                    states[0] if len(states) == 1 else None, disaster_mode=True)
            except Exception:  # noqa: BLE001
                fema = {"status": "unavailable", "shelters": [],
                        "message": "FEMA feed unavailable. Call local emergency management or 211."}
    guides = [c for st in (states or ["NC", "VA"]) for c in osmod.guide_cards(st)
              if not c["slug"].endswith("-responder-wellness")]
    links = []
    for st in (states or [None]):
        for link in osmod.link_outs(st):
            if link["slug"] not in {x["slug"] for x in links}: links.append(link)
    return render_template("on_scene.html", places=places, label=label, problem=problem,
                           weather=weather, winter=winter, thresholds=thresholds,
                           cards=localize(cards), scope=scope, fema=fema, disaster=disaster,
                           guides=localize(guides), links=localize(links), when=when,
                           origin_zip=loc["zip_code"], disclaimer=localize(osmod.DISCLAIMER),
                           live_meaning=localize(osmod.LIVE_MEANING),
                           county_options=_county_options(db), **loc)


@app.route("/wellness")
@approved_professional_required
def wellness():
    state = (request.args.get("state") or "").strip().upper()
    states = [state] if state in osmod.STATES else ["NC", "VA"]
    cards = [c for st in states for c in osmod.guide_cards(st)
             if c["slug"].endswith("-responder-wellness")]
    return render_template("wellness.html", cards=localize(cards), state=state)


@app.route("/proof")
def proof_index():
    state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip()
    if state in STATES and county:
        return redirect(url_for("county_proof_page", state=state, county=county))
    return render_template("proof_index.html")


@app.route("/proof/<state>/<county>")
def county_proof_page(state, county):
    """Public sales proof: counts only. No names, phones, addresses,
    listing details, competitor claims, or live availability."""
    state = state.upper()
    if state not in STATES:
        return render_template("404.html"), 404
    db = get_db()
    rows = db.execute("SELECT * FROM resources WHERE state = ? AND lower(county) = lower(?)"
                      " AND is_national = 0", (state, county)).fetchall()
    if not rows:
        return render_template("404.html"), 404
    county = rows[0]["county"]
    public = [r for r in rows if r["status"] in ("verified", "flagged")]
    missing = [(_ES_TEXT.get(label, label) if es_active() else label)
               for code, label in GAP_CHECKS
               if not any(_gap_matches(r, code) for r in public)]
    return render_template("proof.html", state=state, county=county,
                           proof=localize(upmod.county_proof(rows)),
                           missing=missing)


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
        role = ((request.form.get("role") or "").strip()
                or (request.form.get("role_choice") or "").strip())
        password = request.form.get("password") or ""
        # A nonprofit can ask for a free membership right on
        # this form — Melanie's give-back to communities. The
        # ask rides on the sign up: their name, a link to their
        # site or Facebook page, and their own words about
        # what they do, which she reads in admin next to the
        # account. The words are the part she screens on, so
        # they cannot be empty when the box is checked. Asking
        # never turns anything on — the account still waits
        # for her hand approval and her paid mark, like every
        # account. If she grants it, she just marks the
        # account paid, the same as a reviewer.
        nonprofit = bool(request.form.get("nonprofit_request"))
        nonprofit_name = (request.form.get("nonprofit_name")
                          or "").strip()
        nonprofit_link = (request.form.get("nonprofit_link")
                          or "").strip()
        nonprofit_about = (request.form.get("nonprofit_about")
                           or "").strip()
        if nonprofit and not nonprofit_about:
            flash("Please tell us about your nonprofit and what "
                  "you do — that box can't be empty when you ask "
                  "for a free membership.")
            return render_template("signup.html")
        if nonprofit and not nonprofit_name:
            nonprofit_name = organization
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
            flash("That email already has an account. Try logging in.")
            return render_template("signup.html")
        db.execute(
            "INSERT INTO professionals (name, organization, work_email,"
            " role, password_hash, approved, created_at,"
            " nonprofit_requested, nonprofit_name, nonprofit_link,"
            " nonprofit_about)"
            " VALUES (?, ?, ?, ?, ?, 0, datetime('now'), ?, ?, ?, ?)",
            (name, organization, work_email, role,
             generate_password_hash(password),
             1 if nonprofit else 0,
             nonprofit_name[:200] if nonprofit else None,
             nonprofit_link[:500] if nonprofit else None,
             nonprofit_about[:3000] if nonprofit else None))
        db.commit()
        return render_template("signup_thanks.html", name=name,
                               nonprofit=nonprofit)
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
            flash("Your sign up is still waiting for approval. "
                  "The owner reviews every sign up by hand.")
            return render_template("login.html")
        session["professional_id"] = pro["id"]
        session["professional_name"] = pro["name"]
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/logout")
def pro_logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/forgot-password", methods=["GET", "POST"])
def pro_forgot_password():
    if request.method == "POST":
        work_email = (request.form.get("work_email") or "").strip().lower()
        # The answer page is the same whether or not that email
        # has an account, so this page never tells anyone which
        # emails are signed up. Only a real account gets an email.
        password_reset.request_reset(get_db(), work_email)
        return render_template("forgot_password_sent.html")
    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def pro_reset_password(token):
    db = get_db()
    if password_reset.find_valid_reset(db, token) is None:
        return render_template("reset_password_bad.html")
    if request.method == "POST":
        password = request.form.get("password") or ""
        if len(password) < 8:
            flash("Please choose a password of at least 8 characters.")
            return render_template("reset_password.html")
        if password_reset.complete_reset(
                db, token, generate_password_hash(password)):
            flash("Your password is changed. "
                  "Log in with your new password.")
            return redirect(url_for("pro_login"))
        return render_template("reset_password_bad.html")
    return render_template("reset_password.html")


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
        "SELECT r.*, res.name AS resource_name,"
        " res.status AS resource_status FROM reports r"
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
    questions_waiting = db.execute(
        "SELECT COUNT(*) FROM community_questions"
        " WHERE status = 'pending'").fetchone()[0]
    reviews_waiting = db.execute(
        "SELECT COUNT(*) FROM reviews WHERE approved = 0"
        ).fetchone()[0]
    suggestions_waiting = db.execute(
        "SELECT COUNT(*) FROM place_suggestions WHERE handled = 0"
        ).fetchone()[0]
    archived_count = db.execute(
        "SELECT COUNT(*) FROM archived_members").fetchone()[0]
    return render_template(
        "admin.html", resources=resources, reports=reports,
        checks=checks, counts={row["status"]: row["n"] for row in counts},
        pending=pending, approved_pros=approved_pros,
        removed=removed, removed_log=removed_log,
        candidates=candidates, check_state=check_state,
        questions_waiting=questions_waiting,
        reviews_waiting=reviews_waiting,
        suggestions_waiting=suggestions_waiting,
        archived_count=archived_count,
        pro_on_free_days=pro_on_free_days,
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


def _archive_professional(db, row):
    """Copy a professional account into the members archive.

    Every removal of an account goes through here first, in the
    same commit as the delete, so the member record is never
    lost: who they were, when they signed up, whether they were
    approved and paid, and the date they were paid through. The
    password hash is NOT copied — the account is gone, so the
    hash is worth nothing, and records never hold passwords."""
    db.execute(
        "INSERT INTO archived_members (original_id, name,"
        " organization, work_email, role, approved, paid,"
        " paid_through, created_at, archived_at) VALUES"
        " (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))",
        (row["id"], row["name"], row["organization"],
         row["work_email"], row["role"], row["approved"],
         row["paid"], row["paid_through"], row["created_at"]))


def _grant_professional_access(pro_id, column, action):
    """Set approved or paid, and claim the log-in email on a
    first approval.

    The once-only email marker is claimed in the same commit as
    the Admin change, before any network call. Approval is the
    action that claims it: a new approval starts the account's
    7 free days, so the email goes out then, paid or not.
    Marking paid claims nothing — one account, one email.
    Sending stays disabled unless the deployment settings in
    EMAIL_SETUP.md are complete.
    """
    if column not in ("approved", "paid"):
        raise ValueError("access column must be approved or paid")
    db = get_db()
    before = db.execute("SELECT * FROM professionals WHERE id = ?",
                        (pro_id,)).fetchone()
    if before is None:
        return redirect(url_for("admin"))
    db.execute("UPDATE professionals SET %s = 1 WHERE id = ?" % column,
               (pro_id,))
    audit(db, action, pro_id)
    if column == "approved" and not before["approved"] \
            and not pro_free_until(before):
        # A brand-new approval starts the account's 7 free days
        # (Dec 30, 2026): today is day one, so the last free day
        # is 6 days from today. An account that already had free
        # days never gets a second round — approving again later
        # does not restart them. Marking paid is untouched: it
        # works exactly as before, free days or not.
        last_free_day = (datetime.date.today()
                         + datetime.timedelta(days=6)).isoformat()
        db.execute("UPDATE professionals SET free_until = ?"
                   " WHERE id = ?", (last_free_day, pro_id))
    after = db.execute("SELECT * FROM professionals WHERE id = ?",
                       (pro_id,)).fetchone()
    claim = followup_email.claim_transition(db, before, after)
    db.commit()
    if claim and claim.get("status") == "sending":
        claim = followup_email.deliver_claim(db, claim)
    status = claim.get("status") if claim else None
    if status == "sent":
        flash("Account active. The one-time log-in email was sent.")
    elif status == "not_sent_disabled":
        flash("Account active. No log-in email was sent because email "
              "sending is not set up yet — please let them know by hand.")
    elif status == "failed":
        flash("Account active, but the email provider refused the "
              "log-in email. It will not retry by itself — please let "
              "them know by hand.")
    elif status == "uncertain":
        flash("Account active. The email result is uncertain, so the "
              "site will not send a duplicate — check before emailing "
              "them by hand.")
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/approve", methods=["POST"])
@admin_required
def admin_pro_approve(pro_id):
    return _grant_professional_access(
        pro_id, "approved", "account approved")


@app.route("/admin/professional/<int:pro_id>/reject", methods=["POST"])
@admin_required
def admin_pro_reject(pro_id):
    """Owner turns down a request that is still waiting. The
    account goes, but the record of it is archived first, the
    same as any other removal — no account is ever deleted
    without its record landing in the archive."""
    db = get_db()
    row = db.execute("SELECT * FROM professionals WHERE id = ?",
                     (pro_id,)).fetchone()
    if row is None:
        return redirect(url_for("admin"))
    _archive_professional(db, row)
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
    return _grant_professional_access(
        pro_id, "paid", "account marked paid")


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


@app.route("/admin/professional/<int:pro_id>/paid-through",
           methods=["POST"])
@admin_required
def admin_pro_paid_through(pro_id):
    """Owner sets, changes, or clears the date an account is
    paid through — for example the end of a package deal's paid
    month. Past that date the account turns off by itself, the
    same as unpaid, until the owner sets a new date or clears
    it. An empty date clears it, so the account has no end
    date again. The account itself is never deleted."""
    db = get_db()
    raw = (request.form.get("paid_through") or "").strip()
    if raw:
        try:
            value = datetime.date.fromisoformat(raw).isoformat()
        except ValueError:
            flash("That date did not read right, so the end date "
                  "was not changed.")
            return redirect(url_for("admin"))
    else:
        value = None
    db.execute(
        "UPDATE professionals SET paid_through = ? WHERE id = ?",
        (value, pro_id))
    audit(db, "paid-through date set to %s" % value if value
          else "paid-through date cleared", pro_id)
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/delete")
@admin_required
def admin_pro_delete_confirm(pro_id):
    """Ask once before an account is deleted. This page names
    the account and says plainly what happens: the account
    goes and the log-in stops working, but the member record
    is kept in the archive and the members spreadsheet."""
    db = get_db()
    row = db.execute("SELECT * FROM professionals WHERE id = ?",
                     (pro_id,)).fetchone()
    if row is None:
        return redirect(url_for("admin"))
    return render_template("admin_delete_account.html", pro=row)


@app.route("/admin/professional/<int:pro_id>/delete", methods=["POST"])
@admin_required
def admin_pro_delete(pro_id):
    """Owner deletes an account that is no longer needed. The
    full member record is copied into the archive in the same
    step, then the account is removed — there is no way to
    delete an account without archiving it first."""
    db = get_db()
    row = db.execute("SELECT * FROM professionals WHERE id = ?",
                     (pro_id,)).fetchone()
    if row is None:
        return redirect(url_for("admin"))
    _archive_professional(db, row)
    db.execute("DELETE FROM professionals WHERE id = ?", (pro_id,))
    audit(db, "account deleted and archived", pro_id)
    db.commit()
    flash("Account deleted. The member record is kept in the "
          "archive and in the members spreadsheet.")
    return redirect(url_for("admin"))


@app.route("/admin/archived-members")
@admin_required
def admin_archived_members():
    """The members whose accounts were removed, kept for good:
    who they were, when they signed up, and when the account
    was removed."""
    db = get_db()
    archived = db.execute(
        "SELECT * FROM archived_members"
        " ORDER BY archived_at DESC, id DESC").fetchall()
    return render_template("archived_members.html", archived=archived)


@app.route("/admin/members.csv")
@admin_required
def admin_members_csv():
    """The members spreadsheet: every member there has ever
    been — accounts still here and accounts that were removed
    — with their dates of service. Melanie asked for this to
    always be kept, for later use."""
    db = get_db()
    current = db.execute("SELECT * FROM professionals").fetchall()
    archived = db.execute("SELECT * FROM archived_members").fetchall()
    members = []
    for row in current:
        members.append((row["created_at"] or "", row["name"] or "",
                        [row["name"], row["organization"],
                         row["work_email"], row["role"],
                         (row["created_at"] or "")[:10],
                         "Yes" if row["approved"] else "No",
                         "Yes" if row["paid"] else "No",
                         row["paid_through"] or "", "Current", ""]))
    for row in archived:
        members.append((row["created_at"] or "", row["name"] or "",
                        [row["name"], row["organization"],
                         row["work_email"], row["role"],
                         (row["created_at"] or "")[:10],
                         "Yes" if row["approved"] else "No",
                         "Yes" if row["paid"] else "No",
                         row["paid_through"] or "", "Removed",
                         (row["archived_at"] or "")[:10]]))
    members.sort()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Name", "Organization", "Work email", "Role",
                     "Signed up", "Approved", "Paid", "Paid through",
                     "Status", "Removed on"])
    for _signed_up, _name, line in members:
        writer.writerow(line)
    return Response(
        out.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition":
                 "attachment; filename=verified-aid-members.csv"})


@app.route("/admin/resource/<int:resource_id>/unflag", methods=["POST"])
@admin_required
def admin_resource_unflag(resource_id):
    """Owner clears a listing's re-check flag after checking
    it — the other half of the flag loop.  A report being
    marked handled does NOT clear the flag by itself; this
    button does, once the listing has actually been checked."""
    db = get_db()
    db.execute("UPDATE resources SET status = 'verified'"
               " WHERE id = ? AND status = 'flagged'",
               (resource_id,))
    audit(db, "listing re-check flag cleared", resource_id)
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



@app.route("/admin/questions")
@admin_required
def admin_questions():
    """Melanie's question queue: clean each one up in her own
    words, write what to do, then publish -- or delete it."""
    db = get_db()
    pending = db.execute(
        "SELECT * FROM community_questions WHERE status = 'pending'"
        " ORDER BY created_at, id").fetchall()
    return render_template("questions_admin.html", pending=pending,
                           published=_published_questions(db),
                           situation_options=sitmod.SITUATIONS)


@app.route("/admin/questions/add", methods=["POST"])
@admin_required
def admin_question_add():
    """A question and answer Melanie adds herself, published."""
    fields, problem = _question_fields(request.form, require_answer=True)
    if problem:
        flash(problem)
        return redirect(url_for("admin_questions"))
    db = get_db()
    cur = db.execute(
        "INSERT INTO community_questions"
        " (question, answer, category, situation, county, state,"
        "  status, created_at, published_at) VALUES (?, ?, ?, ?, ?, ?,"
        "  'published', datetime('now'), datetime('now'))",
        (fields["question"], fields["answer"], fields["category"],
         fields["situation"], fields["county"], fields["state"]))
    audit(db, "question_added", cur.lastrowid)
    db.commit()
    flash("Question and answer published.")
    return redirect(url_for("admin_questions"))


@app.route("/admin/questions/<int:question_id>/publish", methods=["POST"])
@admin_required
def admin_question_publish(question_id):
    """Publish the cleaned-up question with Melanie's answer.
    The edited words replace what was sent in, so client details
    someone typed by mistake do not stay in the record."""
    fields, problem = _question_fields(request.form, require_answer=True)
    if problem:
        flash(problem)
        return redirect(url_for("admin_questions"))
    db = get_db()
    row = db.execute("SELECT * FROM community_questions WHERE id = ?",
                     (question_id,)).fetchone()
    if row is None:
        flash("That question is no longer there.")
        return redirect(url_for("admin_questions"))
    db.execute(
        "UPDATE community_questions SET question = ?, answer = ?,"
        " category = ?, situation = ?, county = ?, state = ?,"
        " status = 'published',"
        " published_at = COALESCE(published_at, datetime('now'))"
        " WHERE id = ?",
        (fields["question"], fields["answer"], fields["category"],
         fields["situation"], fields["county"], fields["state"],
         question_id))
    audit(db, "question_published", question_id)
    db.commit()
    flash("Published. Professionals can see it now.")
    return redirect(url_for("admin_questions"))


@app.route("/admin/questions/<int:question_id>/reject", methods=["POST"])
@admin_required
def admin_question_reject(question_id):
    """Reject means delete: the words do not stay in the database."""
    db = get_db()
    db.execute("DELETE FROM community_questions WHERE id = ?",
               (question_id,))
    audit(db, "question_deleted", question_id)
    db.commit()
    flash("Question deleted.")
    return redirect(url_for("admin_questions"))


@app.route("/admin/reviews")
@admin_required
def admin_reviews():
    """Melanie's review queue: read each review a professional
    sent, approve it so it shows on the landing page and the
    Reviews tab, or delete it. Nothing shows before she does."""
    db = get_db()
    waiting = db.execute(
        "SELECT * FROM reviews WHERE approved = 0"
        " ORDER BY created_at, id").fetchall()
    approved = db.execute(
        "SELECT * FROM reviews WHERE approved = 1"
        " ORDER BY created_at DESC, id DESC").fetchall()
    return render_template("reviews_admin.html", waiting=waiting,
                           approved=approved)


@app.route("/admin/reviews/<int:review_id>/approve", methods=["POST"])
@admin_required
def admin_review_approve(review_id):
    """Approve a review: it shows on the site from now on."""
    db = get_db()
    db.execute("UPDATE reviews SET approved = 1 WHERE id = ?",
               (review_id,))
    audit(db, "review approved", review_id)
    db.commit()
    flash("Review approved. It shows on the site now.")
    return redirect(url_for("admin_reviews"))


@app.route("/admin/reviews/<int:review_id>/delete", methods=["POST"])
@admin_required
def admin_review_delete(review_id):
    """Delete a review, waiting or showing: the words do not
    stay in the database."""
    db = get_db()
    db.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
    audit(db, "review deleted", review_id)
    db.commit()
    flash("Review deleted.")
    return redirect(url_for("admin_reviews"))


@app.route("/admin/suggestions")
@admin_required
def admin_suggestions():
    """Melanie's suggestion queue: places professionals told
    us we missed, newest first. A suggestion is not a listing
    — she checks each one by hand and adds the place herself
    if it checks out, then marks it handled here so the list
    stays clean."""
    db = get_db()
    waiting = db.execute(
        "SELECT * FROM place_suggestions WHERE handled = 0"
        " ORDER BY created_at DESC, id DESC").fetchall()
    handled = db.execute(
        "SELECT * FROM place_suggestions WHERE handled = 1"
        " ORDER BY created_at DESC, id DESC").fetchall()
    return render_template("suggestions_admin.html",
                           waiting=waiting, handled=handled)


@app.route("/admin/suggestions/<int:suggestion_id>/handled",
           methods=["POST"])
@admin_required
def admin_suggestion_handled(suggestion_id):
    """Mark a suggestion handled: she checked it (and added
    the place by hand, if it belonged). It moves to the
    handled list below, out of the way."""
    db = get_db()
    db.execute("UPDATE place_suggestions SET handled = 1"
               " WHERE id = ?", (suggestion_id,))
    audit(db, "suggestion handled", suggestion_id)
    db.commit()
    flash("Suggestion marked handled.")
    return redirect(url_for("admin_suggestions"))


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
            row["zip"] = ""  # a hidden ZIP is a location claim too
        row = {k: ("'" + str(v) if str(v).lstrip()[:1] in ("=", "+", "-", "@", "\t", "\r") else v)
               for k, v in row.items()}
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



@app.route("/admin/phone-checks")
@admin_required
def admin_phone_checks():
    """Tonight layer first. This page makes no calls; Melanie calls,
    then records the real date."""
    db = get_db(); state = (request.args.get("state") or "NC").strip().upper()
    if state not in STATES: state = "NC"
    county = (request.args.get("county") or "").strip()
    where = [public_where(), "state = ?"]; params = [state]
    if county:
        where.append("lower(county) = lower(?)"); params.append(county)
    rows = db.execute("SELECT * FROM resources WHERE " + " AND ".join(where), params).fetchall()
    queue = upmod.phone_check_queue(rows, limit=100)
    return render_template("admin_phone_checks.html", queue=queue, state=state,
                           county=county, today=idmod.now_eastern().date().isoformat())


@app.route("/admin/resource/<int:resource_id>/phone-checked", methods=["POST"])
@admin_required
def admin_phone_checked(resource_id):
    db = get_db()
    raw = (request.form.get("checked_on") or "").strip()
    try:
        day = datetime.date.fromisoformat(raw) if raw else idmod.now_eastern().date()
    except ValueError:
        flash("That date was not readable. Nothing changed."); return redirect(url_for("admin_phone_checks"))
    if day > idmod.now_eastern().date():
        flash("A phone check cannot be in the future. Nothing changed.")
        return redirect(url_for("admin_phone_checks"))
    if db.execute("SELECT id FROM resources WHERE id = ?", (resource_id,)).fetchone() is None:
        return render_template("404.html"), 404
    db.execute("UPDATE resources SET check_method = 'phone', last_checked = ? WHERE id = ?",
               (day.isoformat(), resource_id))
    audit(db, "listing phone-checked", "%s on %s" % (resource_id, day.isoformat()))
    db.commit(); flash("Phone check recorded.")
    return redirect(safe_next(request.form.get("next"), url_for("admin_phone_checks")))


@app.route("/admin/changes/refresh", methods=["POST"])
@admin_required
def admin_changes_refresh():
    """Baseline first, then address-free diffs. No email, no client
    information, no last_checked spam."""
    db = get_db()
    old = {r["listing_key"]: json.loads(r["data"]) for r in db.execute(
        "SELECT listing_key, data FROM listing_snapshots").fetchall()}
    rows = db.execute("SELECT * FROM resources").fetchall()
    new = upmod.snapshot_listings(rows)
    entries = upmod.diff_snapshots(old, new) if old else []
    now = idmod.now_eastern().isoformat(timespec="seconds")
    for e in entries:
        db.execute(
            "INSERT INTO listing_changes (listing_key, resource_id, kind, name,"
            " county, state, category, field, old_value, new_value, summary, detected_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (e.get("key"), e.get("id"), e.get("kind"), e.get("name"), e.get("county"),
             e.get("state"), e.get("category"), e.get("field"), e.get("old"),
             e.get("new"), e.get("summary"), now))
    db.execute("DELETE FROM listing_snapshots")
    db.executemany("INSERT INTO listing_snapshots (listing_key, data, updated_at) VALUES (?, ?, ?)",
                   [(k, json.dumps(v, sort_keys=True), now) for k, v in new.items()])
    audit(db, "change snapshot refresh", "%d changes" % len(entries) if old else "baseline")
    db.commit()
    flash("Change baseline saved." if not old else "Changes refreshed: %d new entries." % len(entries))
    return redirect(url_for("admin_data_quality"))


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
    # Public pages only: the home page, pricing, the preview,
    # sign up, log in, how verification works, the correction
    # form, and the county proof pages. Everything else on the
    # site sits behind a log in — the directory, search, browse,
    # situations, handouts, saved lists, frontline modes, forms,
    # reviews, the invite page, the suggestion page, account
    # pages, and admin — and
    # none of it is for search engines. This list names every
    # signed-in door in the app; anything new and signed-in
    # belongs here too. Robots is not the lock, though: the
    # log in is. This only tells search engines where not to
    # knock.
    private = ("search", "browse", "zip", "resource", "right-now",
               "situations", "cheat-sheet", "meetings", "saved", "saved-searches",
               "admin", "subscription", "tonight", "more", "border",
               "modes", "patrol-sheet", "season-calendar", "benefits",
               "changes", "on-scene", "wellness",
               "smart", "nationwide", "safe-spaces", "packet", "claim-it",
               "funding-watch", "deadlines", "questions", "reviews",
               "forms", "frontline", "invite", "suggest",
               "forgot-password", "reset-password", "logout",
               "language", "healthz")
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
        url_for("proof_index", _external=True),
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
