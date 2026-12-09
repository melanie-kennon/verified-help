"""Verified Help — one directory of social services, State ->
County -> City, every state, verified daily.

Built by Melanie Kennon, Eden NC. For people who need help most:
food, clothing, shelters, domestic violence support, mental
health, addiction services, utility help, childcare, legal aid,
transport, jobs help, and more.

Safety rule, non-negotiable: domestic violence entries NEVER
show a street address anywhere — not in lists, not on the detail
page, not in the sitemap, not in any export. Hotline +
organization name + general area only. The rule is enforced in
one place, can_show_address(), and every template goes through it.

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
            hide_address INTEGER DEFAULT 0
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
    """)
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
    return {
        "categories": CATEGORIES,
        "states": STATES,
        "can_show_address": can_show_address,
        "tel_link": tel_link,
        "category_name": lambda code: CATEGORIES.get(code, "Other"),
        "state_name": lambda code: STATES.get(code, code),
        "using_turso": dbmod.using_turso(),
    }


def public_where():
    """Only verified resources are shown to the public."""
    return "status = 'verified'"


def place_label(resource):
    """A short place label: city, county, state — or Nationwide."""
    if resource["is_national"]:
        return "Nationwide"
    parts = [p for p in (resource["city"], resource["county"],
                         resource["state"]) if p]
    return ", ".join(parts) if parts else "Nationwide"


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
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


@app.route("/search")
def search():
    db = get_db()
    q = (request.args.get("q") or "").strip()
    state = (request.args.get("state") or "").strip().upper()
    county = (request.args.get("county") or "").strip()
    city = (request.args.get("city") or "").strip()
    zip_code = (request.args.get("zip") or "").strip()
    category = (request.args.get("category") or "").strip()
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
    return render_template(
        "search.html", results=rows, q=q, state=state, county=county,
        city=city, zip_code=zip_code, category=category)


@app.route("/browse")
def browse():
    db = get_db()
    states_with = db.execute(
        "SELECT state, COUNT(*) AS n FROM resources"
        " WHERE is_national = 0 AND " + public_where()
        + " AND state != '' GROUP BY state ORDER BY state").fetchall()
    return render_template("browse.html", states_with=states_with)


@app.route("/browse/<state>")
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
def resource_detail(resource_id):
    db = get_db()
    resource = db.execute(
        "SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if resource is None or resource["status"] != "verified":
        return render_template("404.html"), 404
    return render_template(
        "resource.html", resource=resource, place=place_label(resource))


@app.route("/resource/<int:resource_id>/report", methods=["GET", "POST"])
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
    return render_template(
        "admin.html", resources=resources, reports=reports,
        checks=checks, counts={row["status"]: row["n"] for row in counts},
        using_turso=dbmod.using_turso())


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
    flash("Daily check done: %(checked)d checked, %(flagged)d flagged."
          % result)
    return redirect(url_for("admin"))


# ---------------------------------------------------------------------------
# Search engines: robots.txt and sitemap
# ---------------------------------------------------------------------------

def _site_url():
    return (request.url_root or "https://verified-help.onrender.com"
            ).rstrip("/")


@app.route("/robots.txt")
def robots_txt():
    return Response(
        "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n"
        % _site_url(), mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    db = get_db()
    urls = [
        url_for("index", _external=True),
        url_for("browse", _external=True),
        url_for("how_it_works", _external=True),
    ]
    # Resource pages only — addresses are never in the sitemap,
    # only the page address. Domestic violence pages are included
    # because their detail page shows no street address.
    rows = db.execute(
        "SELECT id FROM resources WHERE " + public_where()
        + " ORDER BY id").fetchall()
    for row in rows:
        urls.append(url_for("resource_detail", resource_id=row["id"],
                            _external=True))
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
    app.run(debug=True)
