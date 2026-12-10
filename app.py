"""Verified Aid — one directory of social services, State ->
County -> City, every state, verified daily.

Built by Melanie Kennon, Eden NC. For professionals only:
social workers, addiction counselors, and other professionals
who find help FOR a person they are trying to help. It is not
for individuals to pull up themselves.

Professionals sign up with their name, organization, work email
and role, and the owner (Melanie) approves each account before
it can see anything. The public side is only a landing page —
no resources are shown to anyone who is not a logged-in,
approved professional.

Access is PAID. Verified Aid is a paid product: organizations
subscribe through Melanie, and an account can use the directory
only when it is logged in AND approved by Melanie AND marked
paid. An approved account whose organization has not paid sees
a page saying the subscription is not active — never a
resource. The owner marks accounts paid or unpaid in the admin
page. The price is not hard-coded here: the price label
($29/month per organization, set by Melanie) and the Stripe
payment link live in config.py, and the subscribe page shows
the price but no payment button until she sets the link.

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
from functools import wraps

from flask import (
    Flask, flash, g, redirect, render_template, request,
    Response, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db as dbmod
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
            audience TEXT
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
                   "accessibility", "consecutive_failures", "audience"):
        if column not in existing:
            if column == "consecutive_failures":
                db.execute("ALTER TABLE resources ADD COLUMN %s"
                           " INTEGER DEFAULT 0" % column)
            else:
                db.execute("ALTER TABLE resources ADD COLUMN %s TEXT"
                           % column)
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


def place_label(resource):
    """A short place label: city, county, state — or Nationwide."""
    if resource["is_national"]:
        return "Nationwide"
    parts = [p for p in (resource["city"], resource["county"],
                         resource["state"]) if p]
    return ", ".join(parts) if parts else "Nationwide"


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
    that says their organization's subscription is not active."""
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
        # Approved, but the organization has not paid: the account
        # sees the subscription page, never a resource.
        return render_template("subscription_inactive.html", pro=pro)
    # Everyone else — including professionals still waiting for
    # approval — sees only the landing page. No resources, no
    # counts, no search results.
    waiting = pro is not None
    return render_template("landing.html", waiting=waiting)


@app.route("/subscribe")
def subscribe():
    """Public page for organizations: what a subscription gets
    them and how to start one. The price label comes from
    config.py ($29/month per organization; major government
    agencies are custom-priced). The Stripe payment button
    appears only when Melanie has set the link in config.py —
    until then the page honestly says subscription setup is in
    progress and to contact her. No price is ever invented."""
    return render_template(
        "subscribe.html",
        price_label=config.SUBSCRIPTION_PRICE_LABEL,
        stripe_link=config.STRIPE_PAYMENT_LINK)


@app.route("/subscription")
def subscription():
    """Where an approved-but-unpaid professional lands: their
    account is approved, but their organization's subscription is
    not active, so the directory stays closed to them."""
    pro = current_professional()
    if pro is None:
        return redirect(url_for("subscribe"))
    if pro_can_use_directory(pro):
        return redirect(url_for("index"))
    if not pro["approved"]:
        return redirect(url_for("index"))
    return render_template("subscription_inactive.html", pro=pro)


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
    where = [public_where()]
    params = []
    if q:
        where.append(
            "(name LIKE ? OR description LIKE ? OR city LIKE ?"
            " OR county LIKE ? OR state LIKE ?)")
        like = "%" + q + "%"
        params.extend([like, like, like, like, like])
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
    if zip_code:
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
    return render_template(
        "search.html", results=rows, q=q, state=state, county=county,
        city=city, zip_code=zip_code, category=category,
        audience=audience)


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
    return render_template(
        "browse_state.html", state=state, counties=counties,
        resources=resources)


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
    return render_template(
        "browse_county.html", state=state, county=county, cities=cities,
        resources=resources)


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
    return render_template(
        "browse_city.html", state=state, county=county, city=city,
        resources=resources)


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
        candidates=candidates,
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
    """Owner marks an approved account paid — the organization's
    subscription is active, so the account can use the
    directory."""
    db = get_db()
    db.execute("UPDATE professionals SET paid = 1 WHERE id = ?",
               (pro_id,))
    db.commit()
    return redirect(url_for("admin"))


@app.route("/admin/professional/<int:pro_id>/unpaid", methods=["POST"])
@admin_required
def admin_pro_unpaid(pro_id):
    """Owner marks an account unpaid — for example when an
    organization's subscription lapses. The account keeps its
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
    result = check_resources.run_check()
    flash("Daily check done: %(checked)d checked, %(flagged)d flagged,"
          " %(removed)d removed, %(restored)d restored." % result)
    return redirect(url_for("admin"))


# ---------------------------------------------------------------------------
# Search engines: robots.txt and sitemap
# ---------------------------------------------------------------------------

def _site_url():
    return (request.url_root or "https://verified-aid.onrender.com"
            ).rstrip("/")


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
