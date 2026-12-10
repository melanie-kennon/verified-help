"""Daily resource check for Verified Help.

Every day this script looks at every verified, flagged, or
removed resource and keeps the directory honest:

- a resource with a website gets its website checked (a plain
  HEAD request, with a GET try if the site refuses HEAD).
- one failed day: the resource is flagged, but it stays on the
  public list — a one-day network blip never hides a good
  listing.
- two failed days in a row: the listing comes OFF the public
  list (status "removed"). The row is never deleted: the removal
  is written to the removed log with the reason and date, so the
  listing can come back if the place reopens.
- a removed listing is still checked every day. If its site
  answers again, it comes back as verified and the removed log
  records when it was restored.
- a flagged listing whose site loads again clears its flag.
- resources with no website are marked as checked on the date,
  so the owner can see they were looked at. They cannot be
  checked this way — if a professional reports one closed, or a
  phone number disconnected, the owner removes it by hand from
  the admin page and it goes into the same removed log.
- if the network cannot be reached, nothing is flagged for that
  reason — the problem is written to the log instead, and the
  check tries again tomorrow.
- new listings are found during research passes (new 211
  entries, new food bank partners) and logged in the
  new_candidates table for the owner to review — see
  add_candidate() and the README.

Run it by hand with:  python3 check_resources.py
Run it every day with cron (see the README), or press the
"Run daily check now" button on the admin page in the app.

The tests in test_app.py use a fake website check, so they never
touch the live internet.
"""

import datetime
import os

import db as dbmod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "verifiedhelp.db")
LOG_PATH = os.path.join(BASE_DIR, "resource_check.log")


def _log(line):
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    with open(LOG_PATH, "a") as f:
        f.write(stamp + " " + line + "\n")


def _default_fetch(url):
    """Return True when the website answers, False when it does not,
    None when the check itself could not run (network trouble).

    A site that answers HEAD with 405/501 gets a GET try instead —
    some sites refuse HEAD but load fine in a browser.
    """
    import requests

    try:
        response = requests.head(url, timeout=10, allow_redirects=True)
        if response.status_code in (405, 501):
            response = requests.get(url, timeout=10, allow_redirects=True)
        return response.status_code < 400
    except Exception:
        return None


def _resolve_db_path(db_path):
    """The local SQLite file to check.

    The app's configured DB_PATH, not this module's default file —
    the app may point at a different file (and the tests do). In
    Turso mode the path is ignored, so None means "use Turso".
    """
    if db_path is not None:
        return db_path
    if dbmod.using_turso():
        return None
    import app as appmod

    return appmod.DB_PATH


def _ensure_db(db_path=None):
    """Make sure the tables exist (the app normally creates them on
    its first run; the checker must not crash if it runs first).

    Uses the same database as the app: Turso when it is configured,
    otherwise the local file at db_path (or the app's DB_PATH).
    """
    db_path = _resolve_db_path(db_path)
    db = dbmod.connect(db_path)
    try:
        db.execute("SELECT 1 FROM resources LIMIT 1")
        return
    except Exception:
        pass
    finally:
        db.close()
    import app as appmod
    if db_path is not None:
        appmod.DB_PATH = db_path
    with appmod.app.app_context():
        appmod.init_db()


def _ensure_tables(db):
    """Create the checker's tables if they are missing.

    The app normally creates them on first run; the checker must
    not crash if it runs first, or against a database made before
    these tables existed.
    """
    db.execute("""
        CREATE TABLE IF NOT EXISTS removed_log (
            id INTEGER PRIMARY KEY,
            resource_id INTEGER,
            name TEXT,
            reason TEXT,
            removed_at TEXT,
            restored_at TEXT
        )""")
    db.execute("""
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
        )""")
    try:
        db.execute("SELECT consecutive_failures FROM resources LIMIT 1")
    except Exception:
        db.execute("ALTER TABLE resources ADD COLUMN"
                   " consecutive_failures INTEGER DEFAULT 0")
    db.commit()


def add_candidate(db, name, category, city, county, state,
                  source_url, notes=""):
    """Log a possible new listing for the owner to review.

    Research passes (new 211 entries, new food bank partners,
    small outfits found in community guides) call this instead
    of adding a listing straight to the directory. The owner
    reviews candidates on the admin page.
    """
    _ensure_tables(db)
    today = datetime.date.today().isoformat()
    db.execute(
        "INSERT INTO new_candidates (name, category, city, county,"
        " state, source_url, notes, created_at, reviewed)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)",
        (name, category, city, county, state, source_url, notes,
         today))
    db.commit()


def run_check(db_path=None, fetch=None):
    """Check every verified, flagged, or removed resource once.

    Returns a dict of counts: checked, flagged, removed,
    restored, note.

    db_path is the local SQLite file to check. Leave it out to
    check the same database the app uses (Turso when configured).
    fetch is a function taking a URL and returning True/False;
    it defaults to a real HEAD request.
    """
    fetch = fetch or _default_fetch
    _ensure_db(db_path)
    db = dbmod.connect(_resolve_db_path(db_path))
    _ensure_tables(db)
    today = datetime.date.today().isoformat()
    checked = 0
    flagged = 0
    removed = 0
    restored = 0
    notes = []

    rows = db.execute(
        "SELECT id, name, website, status,"
        " COALESCE(consecutive_failures, 0) AS failures FROM resources"
        " WHERE status IN ('verified', 'flagged', 'removed')").fetchall()
    for row in rows:
        checked += 1
        website = (row["website"] or "").strip()
        if not website:
            db.execute(
                "UPDATE resources SET last_checked = ? WHERE id = ?",
                (today, row["id"]))
            continue
        try:
            ok = fetch(website)
        except Exception as exc:  # network trouble: change nothing
            ok = None
            notes.append("Could not reach %s for %s (%s)"
                         % (website, row["name"], exc))
            _log("SKIP %s (%s): check failed (%s)"
                 % (row["name"], website, exc))
        if ok is None:
            # The check itself could not run. Never count this as
            # a failure — a network blip must not hide a listing.
            db.execute(
                "UPDATE resources SET last_checked = ? WHERE id = ?",
                (today, row["id"]))
            continue
        if ok:
            if row["status"] == "flagged":
                # The site loads again — the flag clears itself.
                db.execute(
                    "UPDATE resources SET status = 'verified',"
                    " consecutive_failures = 0, last_checked = ?"
                    " WHERE id = ?",
                    (today, row["id"]))
                _log("OK AGAIN %s: website loads again, flag cleared"
                     % row["name"])
            elif row["status"] == "removed":
                # The place is back — restore it to the public list
                # and record when it came back.
                db.execute(
                    "UPDATE resources SET status = 'verified',"
                    " consecutive_failures = 0, last_checked = ?"
                    " WHERE id = ?",
                    (today, row["id"]))
                db.execute(
                    "UPDATE removed_log SET restored_at = ?"
                    " WHERE resource_id = ? AND restored_at IS NULL",
                    (today, row["id"]))
                restored += 1
                _log("BACK %s: website loads again, listing restored"
                     % row["name"])
            else:
                db.execute(
                    "UPDATE resources SET consecutive_failures = 0,"
                    " last_checked = ? WHERE id = ?",
                    (today, row["id"]))
        else:
            failures = (row["failures"] or 0) + 1
            if failures >= 2:
                # Second failed day in a row: off the public list.
                # The row stays, and the removal is logged so it
                # can come back if the place reopens.
                db.execute(
                    "UPDATE resources SET status = 'removed',"
                    " consecutive_failures = ?, last_checked = ?"
                    " WHERE id = ?",
                    (failures, today, row["id"]))
                existing = db.execute(
                    "SELECT id FROM removed_log WHERE resource_id = ?"
                    " AND restored_at IS NULL",
                    (row["id"],)).fetchone()
                if existing is None:
                    db.execute(
                        "INSERT INTO removed_log (resource_id, name,"
                        " reason, removed_at) VALUES (?, ?, ?, ?)",
                        (row["id"], row["name"],
                         "Website did not answer on two daily checks",
                         today))
                removed += 1
                _log("REMOVE %s: website %s did not answer twice"
                     % (row["name"], website))
            else:
                db.execute(
                    "UPDATE resources SET status = 'flagged',"
                    " consecutive_failures = ?, last_checked = ?"
                    " WHERE id = ?",
                    (failures, today, row["id"]))
                flagged += 1
                _log("FLAG %s: website %s did not answer"
                     % (row["name"], website))

    note = "; ".join(notes) if notes else ""
    db.execute(
        "INSERT INTO resource_checks (checked_at, total, flagged, notes)"
        " VALUES (datetime('now'), ?, ?, ?)",
        (checked, flagged, note))
    db.commit()
    db.close()
    _log("CHECK done: %d checked, %d flagged, %d removed, %d restored%s"
         % (checked, flagged, removed, restored,
            (" — " + note) if note else ""))
    return {"checked": checked, "flagged": flagged,
            "removed": removed, "restored": restored, "note": note}


if __name__ == "__main__":
    result = run_check()
    print("Checked %(checked)d resources, flagged %(flagged)d,"
          " removed %(removed)d, restored %(restored)d." % result)
    if result["note"]:
        print("Note:", result["note"])
