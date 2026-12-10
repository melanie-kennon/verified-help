"""Seed loader for Verified Aid.

Loads seed_resources.json (a JSON array of resources, same schema
as the resources table minus id) into the database. Safe to run
more than once: a resource is only added when no resource with
the same name, phone, and county is already there, so re-running
it after the seed file grows just adds the new entries.

The key is name + phone + county, not name + phone alone: a
regional organization (a food bank, a crisis line) serves many
counties and keeps one row per county it serves, so the county
filter finds it everywhere it operates. A true duplicate — same
org, same phone, same county — is still skipped.

The bigger state-by-state seed files are merged into
seed_resources.json later — this loader does not change, only
the JSON file grows.

Run it by hand with:  python3 seed.py
The app also runs it on first use, when the database is empty.
"""

import datetime
import json
import os

import db as dbmod
import help_types as htmod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SEED_PATH = os.path.join(BASE_DIR, "seed_resources.json")
DB_PATH = os.path.join(BASE_DIR, "verifiedhelp.db")

RESOURCE_FIELDS = [
    "name", "category", "description", "phone", "website", "address",
    "city", "county", "state", "zip", "hours", "verified_on",
    "last_checked", "status", "source", "is_national", "hide_address",
    "eligibility", "what_to_bring", "intake_how", "intake_hours",
    "cost", "waitlist", "languages", "accessibility", "audience",
    "service_zips", "help_types",
]


def _ensure_schema(db):
    """Create the resources table (and add any missing columns) so
    `python3 seed.py` works on a fresh or older local database,
    the same way the app's init_db does on first use. The app
    imports this module, so this cannot import the app."""
    db.execute(
        "CREATE TABLE IF NOT EXISTS resources ("
        " id INTEGER PRIMARY KEY,"
        " name TEXT NOT NULL,"
        " category TEXT NOT NULL,"
        " description TEXT, phone TEXT, website TEXT, address TEXT,"
        " city TEXT, county TEXT, state TEXT, zip TEXT, hours TEXT,"
        " verified_on TEXT, last_checked TEXT,"
        " status TEXT DEFAULT 'verified', source TEXT,"
        " is_national INTEGER DEFAULT 0, hide_address INTEGER DEFAULT 0,"
        " eligibility TEXT, what_to_bring TEXT, intake_how TEXT,"
        " intake_hours TEXT, cost TEXT, waitlist TEXT, languages TEXT,"
        " accessibility TEXT, consecutive_failures INTEGER DEFAULT 0,"
        " audience TEXT, service_zips TEXT, help_types TEXT)")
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
    db.commit()


def load_seed(db=None, seed_path=None):
    """Insert seed resources that are not already in the database.

    Returns (added, skipped). db is an open connection, or None to
    open the app database. seed_path defaults to seed_resources.json
    next to this file.
    """
    seed_path = seed_path or SEED_PATH
    own_db = False
    if db is None:
        db = dbmod.connect(DB_PATH)
        own_db = True
        _ensure_schema(db)
    try:
        with open(seed_path) as f:
            entries = json.load(f)
        today = datetime.date.today().isoformat()
        added = 0
        skipped = 0
        for entry in entries:
            # Normalize missing values to "" so the duplicate check
            # works: a NULL phone or county would never match
            # (NULL = NULL is false in SQL) and the same entry
            # would load twice. The key is name + phone + county:
            # a regional org keeps one row per county it serves.
            phone = entry.get("phone") or ""
            county = entry.get("county") or ""
            existing = db.execute(
                "SELECT id FROM resources"
                " WHERE name = ? AND phone = ? AND COALESCE(county, '') = ?",
                (entry.get("name", ""), phone, county),
            ).fetchone()
            if existing is not None:
                skipped += 1
                continue
            values = []
            for field in RESOURCE_FIELDS:
                value = entry.get(field, "")
                if value is None:
                    value = ""
                if field in ("verified_on", "last_checked") and not value:
                    value = today
                if field == "status" and not value:
                    value = "verified"
                if field in ("is_national", "hide_address"):
                    value = int(value or 0)
                if field == "help_types":
                    # A wave may supply verified help_types codes;
                    # only real codes are kept. When it does not,
                    # types derive from the listing's own verified
                    # category, audience, name, and description.
                    codes = (htmod.valid_help_types(value)
                             or htmod.derive_help_types(entry))
                    value = ",".join(codes)
                values.append(value)
            db.execute(
                "INSERT INTO resources (" + ", ".join(RESOURCE_FIELDS) + ")"
                " VALUES (" + ", ".join("?" * len(RESOURCE_FIELDS)) + ")",
                values,
            )
            added += 1
        db.commit()
        return added, skipped
    finally:
        if own_db:
            db.close()


if __name__ == "__main__":
    added, skipped = load_seed()
    print("Seed loaded: %d added, %d already there." % (added, skipped))
