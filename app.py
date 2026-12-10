"""Verified Aid — one directory of social services, State ->
County -> City, every state, verified daily.

Built by Melanie Kennon, Eden NC. For professionals only:
social workers, addiction counselors, and other professionals
who find help FOR a person they are trying to help. It is not
for the general public.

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

import datetime
import hmac
import os
import re
import threading
from functools import wraps

from flask import (
    Flask, flash, g, redirect, render_template, request,
    Response, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db as dbmod
import help_types as htmod
import seed as seedmod

app = Flask(__name__)
# A real site on the internet needs a long random secret key kept private.
# It comes from the SECRET_KEY setting on the host. The fallback is only
# for running it on Melanie's own computer.
app.secret_key = os.environ.get(
    "SECRET_KEY", "verified-help-dev-key-change-this-before-going-live"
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
            help_types TEXT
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
                   "service_zips", "help_types"):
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


def zip_tier(resource, zip_code, places):
    """Rank a listing for a ZIP search: (tier, plain-words label),
    or None when the listing does not belong in this ZIP's results.

    Tier 0: the listing serves this ZIP (its own ZIP, or the ZIP
    is in its published service-area ZIPs). Tier 1: the listing is
    in the ZIP's county — or, when the ZIP is not in the data at
    all, in the same first-3-digits ZIP area. Tier 2: national.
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
    if resource["is_national"]:
        return (2, "Nationwide")
    if not places:
        prefix = zip_code[:3]
        own = resource["zip"] or ""
        if own.startswith(prefix) or any(
                z.startswith(prefix) for z in zips):
            return (1, "Same ZIP area (" + prefix + "xx)")
    return None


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
        return render_template(
            "index.html", national=national, states_with=states_with,
            total=total)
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
        places = resolve_zip_places(db, zip_code)
        tiered = []
        for r in rows:
            tier = zip_tier(r, zip_code, places)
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
    return render_template(
        "search.html", results=rows, q=q, state=state, county=county,
        city=city, zip_code=zip_code, category=category,
        audience=audience, help_type=help_type,
        tier_labels=tier_labels)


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
    national listings."""
    if not (len(zip_code) == 5 and zip_code.isdigit()):
        return render_template("404.html"), 404
    db = get_db()
    rows = db.execute(
        "SELECT * FROM resources WHERE " + public_where()
        + " ORDER BY state, county, city, name").fetchall()
    places = resolve_zip_places(db, zip_code)
    help_type = requested_help_type()
    rows = filter_by_help_type(rows, help_type)
    tier_labels = {}
    groups = {0: [], 1: [], 2: []}
    for r in rows:
        tier = zip_tier(r, zip_code, places)
        if tier is not None:
            tier_labels[r["id"]] = tier[1]
            groups[tier[0]].append(r)
    if places:
        middle_label = ", ".join(sorted(
            {label for label in tier_labels.values()
             if label not in ("Serves ZIP " + zip_code, "Nationwide")}))
    else:
        middle_label = "Same ZIP area (" + zip_code[:3] + "xx)"
    return render_template(
        "zip.html", zip_code=zip_code, serves=groups[0],
        area=groups[1], national=groups[2], tier_labels=tier_labels,
        middle_label=middle_label, help_type=help_type,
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
    resources = filter_by_help_type(resources, help_type)
    return render_template(
        "browse_county.html", state=state, county=county, cities=cities,
        resources=resources, help_type=help_type)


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
    return render_template(
        "resource.html", resource=resource, place=place_label(resource))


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
        db.execute(
            "INSERT INTO reports (resource_id, reason, note, created_at)"
            " VALUES (?, ?, ?, datetime('now'))",
            (resource_id, reason, note))
        db.commit()
        return render_template("report_thanks.html", resource=resource)
    return render_template("report.html", resource=resource)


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
        pro = db.execute(
            "SELECT * FROM professionals WHERE work_email = ?",
            (work_email,)).fetchone()
        if pro is None or not check_password_hash(
                pro["password_hash"], password):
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
        if ok:
            session["is_admin"] = True
            return redirect(url_for("admin"))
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
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/reject", methods=["POST"])
@admin_required
def admin_pro_reject(pro_id):
    db = get_db()
    db.execute("DELETE FROM professionals WHERE id = ?", (pro_id,))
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
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/report/<int:report_id>/handled", methods=["POST"])
@admin_required
def admin_report_handled(report_id):
    db = get_db()
    db.execute("UPDATE reports SET handled = 1 WHERE id = ?",
               (report_id,))
    db.commit()
    return redirect(url_for("admin"))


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
    return Response(
        "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n"
        % _site_url(), mimetype="text/plain")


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
