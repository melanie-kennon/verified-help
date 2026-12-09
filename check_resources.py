"""Daily resource check for Verified Help.

Every day this script looks at every verified or flagged resource
and keeps the directory honest:

- a resource with a website gets its website checked (a plain
  HEAD request, with a GET try if the site refuses HEAD). If the
  site is gone or returns an error, the resource is flagged so
  the owner can look at it — it is not deleted and it is not
  hidden from people who need it. If a flagged resource's site
  loads again, the flag clears itself.
- resources with no website are marked as checked on the date,
  so the owner can see they were looked at.
- nothing is ever deleted. A flagged resource comes back as
  verified as soon as its site answers again or the owner
  confirms it is fine.
- if the network cannot be reached, nothing is flagged for that
  reason — the problem is written to the log instead, and the
  check tries again tomorrow.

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


def run_check(db_path=None, fetch=None):
    """Check every verified resource once. Returns a dict of counts.

    db_path is the local SQLite file to check. Leave it out to
    check the same database the app uses (Turso when configured).
    fetch is a function taking a URL and returning True/False;
    it defaults to a real HEAD request.
    """
    fetch = fetch or _default_fetch
    _ensure_db(db_path)
    db = dbmod.connect(_resolve_db_path(db_path))
    today = datetime.date.today().isoformat()
    checked = 0
    flagged = 0
    notes = []

    rows = db.execute(
        "SELECT id, name, website, status FROM resources"
        " WHERE status IN ('verified', 'flagged')").fetchall()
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
            db.execute(
                "UPDATE resources SET last_checked = ? WHERE id = ?",
                (today, row["id"]))
            continue
        if ok:
            if row["status"] == "flagged":
                # The site loads again — the flag clears itself.
                db.execute(
                    "UPDATE resources SET status = 'verified',"
                    " last_checked = ? WHERE id = ?",
                    (today, row["id"]))
                _log("OK AGAIN %s: website loads again, flag cleared"
                     % row["name"])
            else:
                db.execute(
                    "UPDATE resources SET last_checked = ? WHERE id = ?",
                    (today, row["id"]))
        else:
            db.execute(
                "UPDATE resources SET status = 'flagged',"
                " last_checked = ? WHERE id = ?",
                (today, row["id"]))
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
    _log("CHECK done: %d checked, %d flagged%s"
         % (checked, flagged, (" — " + note) if note else ""))
    return {"checked": checked, "flagged": flagged, "note": note}


if __name__ == "__main__":
    result = run_check()
    print("Checked %(checked)d resources, flagged %(flagged)d."
          % result)
    if result["note"]:
        print("Note:", result["note"])
