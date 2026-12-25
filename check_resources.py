"""Daily resource check for Verified Aid.

Every day this script checks the listings that need it most
and works through the whole directory a slice at a time:

- flagged and removed listings are checked every single day -
  they are the ones already in question, so they never wait.
- a listing added since the last check is checked on the
  next run, while it is still new.
- every other listing is checked in a daily slice of the
  directory, smallest id first, one slice a day, so the whole
  directory is checked at least once a week. (Until Dec 24,
  2026 one run read the whole directory - about 24,000
  listings - and Turso warned the reads were running out.
  A slice a day reads about a seventh as much and still
  catches everything, just not all on the same day.)

That is what keeps the directory honest:

- a resource with a website gets its website checked (a plain
  HEAD request, with a GET try if the site refuses HEAD).
- one failed day: the resource is flagged, but it stays on the
  public list — a one-day network blip never hides a good
  listing. Running the check again on the same day never counts
  as another failed day.
- the check NEVER takes a listing off the public list, however
  many days in a row its website fails. A listing that keeps
  failing stays flagged ("Re-check pending - call first") until
  the owner re-checks it herself and either clears the flag or
  removes the listing by hand; owner removals are written to the
  removed log with the reason and date. Only the owner removes.
- a "failed day" is counted only when the website is really
  gone: an HTTP 404 or 410, or a domain that no longer resolves.
  A site that refuses the check (403), asks it to slow down
  (429), errors (5xx), times out, or cannot be reached counts as
  "could not tell" - never a failure, never a flag. (On Dec 13,
  2026 hundreds of good listings were flagged in one run because
  sites blocking automated checks were counted as dead.)
- a removed listing is still checked every day, but the check
  never restores it: if its site answers again, the owner
  decides whether it comes back.
- a flagged listing whose site loads again clears its flag.
- resources with no website are NOT marked checked: nothing was
  checked, so last_checked keeps the date the listing was really
  verified and the stale badge can fire for exactly the listings
  most likely to be dead. They belong on the admin phone-check
  queue; if a professional reports one closed, the owner removes
  it by hand and it goes into the same removed log. The same rule
  covers a check that could not run at all (network trouble).
- if the network cannot be reached, nothing is flagged for that
  reason — the problem is written to the log instead, and the
  check tries again tomorrow.
- new listings are found during research passes (new 211
  entries, new food bank partners) and logged in the
  new_candidates table for the owner to review — see
  add_candidate() and the README.

The directory is far too large to check inside one web request,
and a check must never hold the database locked while it waits
for thousands of websites. A run therefore works in small
batches: read a batch, close the database connection, check the
websites (a few at a time, each exact URL only once per run),
then save that batch and the progress in one short transaction.

One row in resource_check_state is the shared run lock and
progress record. Claiming it is a single conditional UPDATE, so
two clicks, two web workers, or a click plus the command line
cannot start two checks at once. The running check refreshes a
heartbeat after every batch. If a process dies or the host
restarts mid-check, the run is treated as interrupted after
STALE_AFTER and a new check may claim the row; the run token
stops an old process that wakes up later from writing over the
new run.

Run it by hand with:  python3 check_resources.py
Run it every day with cron (see the README), or press the
"Run daily check now" button on the admin page in the app. The
button only starts a background thread and returns at once; the
command line waits for the check to finish.

The tests in test_app.py use a fake website check, so they never
touch the live internet.
"""

import datetime
import os
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

import db as dbmod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "verifiedhelp.db")
LOG_PATH = os.path.join(BASE_DIR, "resource_check.log")

BATCH_SIZE = 50
# The flagged list is short, so it is read in one big batch
# instead of fifty at a time - same listings, far fewer reads.
FLAGGED_BATCH_SIZE = 500
MAX_WORKERS = 8
# The whole directory is swept a slice a day, one slice per
# day, so every listing is checked at least once in this many
# days. Seven days, with flagged listings still checked daily.
SWEEP_DAYS = 7
# A batch of website checks is bounded by the fetch timeouts and
# normally heartbeats in well under a minute. Fifteen minutes is
# generous room for a slow network or database, while still
# letting Melanie restart a check that a host restart killed.
STALE_AFTER = datetime.timedelta(minutes=15)
_WRITE_RETRY_DELAYS = (0.1, 0.25, 0.5, 1.0)
_MAX_NOTES = 20


class _RunLost(Exception):
    """This process no longer owns the shared check run."""


def _log(line):
    stamp = datetime.datetime.now().isoformat(timespec="seconds")
    with open(LOG_PATH, "a") as f:
        f.write(stamp + " " + line + "\n")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).replace(
        microsecond=0)


def _stamp(moment=None):
    return (moment or _now()).isoformat(timespec="seconds")


def _parse_stamp(value):
    if not value:
        return None
    try:
        parsed = datetime.datetime.fromisoformat(str(value))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.timezone.utc)
    return parsed


def _is_locked_error(exc):
    message = str(exc).lower()
    return "database is locked" in message or "database table is locked" in message \
        or "database is busy" in message or "sqlite_busy" in message


def _write_with_retry(db_path, operation):
    """Run one short write transaction, retrying only lock errors.

    A fresh connection is used for every attempt. WAL and the busy
    timeout in db.py handle ordinary overlap; this is the second
    line of defence for a brief lock on SQLite or Turso. Network
    fetching never happens inside operation().
    """
    for attempt in range(len(_WRITE_RETRY_DELAYS) + 1):
        db = dbmod.connect(db_path)
        try:
            result = operation(db)
            db.commit()
            return result
        except Exception as exc:
            try:
                db.rollback()
            except Exception:
                pass
            if not _is_locked_error(exc) \
                    or attempt >= len(_WRITE_RETRY_DELAYS):
                raise
            time.sleep(_WRITE_RETRY_DELAYS[attempt])
        finally:
            db.close()


_CHECK_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
             "AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/120.0 Safari/537.36")

_GONE_CODES = (404, 410)

_DNS_FAILURE_MARKERS = (
    "failed to resolve", "name or service not known",
    "temporary failure in name resolution",
    "nodename nor servname", "no address associated with hostname",
)


def _default_fetch(url):
    """Return True when the website answers, False when the website
    is really gone, None when the check cannot tell.

    "Really gone" is only an HTTP 404 or 410, or a domain that no
    longer resolves. Everything else that is not a clean answer -
    403 (the site refuses automated checks), 429 (slow down), 5xx,
    timeouts, connection trouble - is None: the listing is left
    exactly as it was. A site that answers HEAD with 405/501 gets
    a GET try instead - some sites refuse HEAD but load fine in a
    browser.
    """
    import requests

    try:
        response = requests.head(url, timeout=10, allow_redirects=True,
                                 headers={"User-Agent": _CHECK_UA})
        if response.status_code in (405, 501):
            response = requests.get(url, timeout=10,
                                    allow_redirects=True,
                                    headers={"User-Agent": _CHECK_UA})
    except Exception as exc:
        message = str(exc).lower()
        if any(marker in message for marker in _DNS_FAILURE_MARKERS):
            return False
        return None
    if response.status_code < 400:
        return True
    if response.status_code in _GONE_CODES:
        return False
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
        CREATE TABLE IF NOT EXISTS resource_checks (
            id INTEGER PRIMARY KEY,
            checked_at TEXT,
            total INTEGER,
            flagged INTEGER,
            notes TEXT
        )""")
    db.execute("""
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
        )""")
    # The sweep columns came with the Dec 24, 2026 slice-a-day
    # check. A state table made before then gains them here.
    state_columns = {row[1] for row in db.execute(
        "PRAGMA table_info(resource_check_state)").fetchall()}
    for column in ("sweep_next_id", "sweep_from", "sweep_to",
                   "new_from"):
        if column not in state_columns:
            db.execute("ALTER TABLE resource_check_state ADD COLUMN"
                       " %s INTEGER DEFAULT 0" % column)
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
    columns = {row[1] for row in db.execute(
        "PRAGMA table_info(resources)").fetchall()}
    if "consecutive_failures" not in columns:
        db.execute("ALTER TABLE resources ADD COLUMN"
                   " consecutive_failures INTEGER DEFAULT 0")
    if "last_failure_date" not in columns:
        db.execute("ALTER TABLE resources ADD COLUMN"
                   " last_failure_date TEXT")
        # A listing already carrying failures was last checked on
        # its failure date under the old checker. Backfilling keeps
        # a same-day rerun after this upgrade from removing it.
        db.execute(
            "UPDATE resources SET last_failure_date = last_checked"
            " WHERE COALESCE(consecutive_failures, 0) > 0")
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


def _state_dict(row):
    state = {
        "status": "idle", "run_token": None, "check_date": None,
        "started_at": None, "heartbeat_at": None,
        "finished_at": None, "max_resource_id": 0, "total": 0,
        "checked": 0, "flagged": 0, "removed": 0, "restored": 0,
        "last_error": None, "sweep_next_id": 0, "sweep_from": 0,
        "sweep_to": 0, "new_from": 0,
    }
    if row is not None:
        # A state row written before a new column existed just
        # leaves that key at its default - never a crash.
        available = set(row.keys())
        for key in state:
            if key in available:
                state[key] = row[key]
    for key in ("max_resource_id", "total", "checked", "flagged",
                "removed", "restored", "sweep_next_id",
                "sweep_from", "sweep_to", "new_from"):
        state[key] = int(state[key] or 0)
    heartbeat = _parse_stamp(state["heartbeat_at"])
    state["is_stale"] = bool(
        state["status"] == "running"
        and (heartbeat is None or _now() - heartbeat > STALE_AFTER))
    state["is_running"] = bool(
        state["status"] == "running" and not state["is_stale"])
    return state


def _read_state(db):
    try:
        return db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()
    except Exception as exc:
        if "no such table" not in str(exc).lower():
            raise
        try:
            db.rollback()
        except Exception:
            pass
        _ensure_tables(db)
        return db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()


def check_status(db_path=None, db=None):
    """The persisted daily-check progress, for the admin page."""
    if db is not None:
        return _state_dict(_read_state(db))
    resolved = _resolve_db_path(db_path)
    _ensure_db(resolved)
    connection = dbmod.connect(resolved)
    try:
        return _state_dict(_read_state(connection))
    finally:
        connection.close()

def _claim_run(db_path, check_date):
    """Atomically claim the one shared run, or return (None, state).

    Claiming also works out today's list, from a few small
    counts - never a read of the whole directory:

    - every flagged or removed listing (checked daily),
    - every listing added since the last claimed run (its id
      is bigger than the biggest id that run wrote down),
    - today's slice of the sweep: a run of ids one seventh of
      the directory wide, starting where the last finished run
      left off, so the whole directory is swept once a week.

    The day's total starts as that list's size - the slice is
    counted by its id span, so it can be a few over - and the
    finish writes the true checked count over it.
    """
    _ensure_db(db_path)
    _write_with_retry(db_path, _ensure_tables)

    token = uuid.uuid4().hex
    now = _now()
    started = _stamp(now)
    stale_before = _stamp(now - STALE_AFTER)

    def claim(db):
        db.execute(
            "INSERT OR IGNORE INTO resource_check_state (id, status)"
            " VALUES (1, 'idle')")
        prior = _state_dict(db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1"
        ).fetchone())
        max_id = int(db.execute(
            "SELECT COALESCE(MAX(id), 0) FROM resources"
        ).fetchone()[0])
        new_from = prior["max_resource_id"]
        flagged_count = int(db.execute(
            "SELECT COUNT(*) FROM resources"
            " WHERE status IN ('flagged', 'removed')"
        ).fetchone()[0])
        new_count = int(db.execute(
            "SELECT COUNT(*) FROM resources"
            " WHERE id > ? AND id <= ?",
            (new_from, max_id)).fetchone()[0])
        span = max(1, -(-max_id // SWEEP_DAYS))
        sweep_from = prior["sweep_next_id"]
        if sweep_from > new_from:
            # The list shrank under the saved spot (a listing
            # was taken out by hand). Start the sweep over.
            sweep_from = 0
        if new_from > sweep_from:
            sweep_to = min(sweep_from + span, new_from)
        else:
            sweep_to = sweep_from
        total = flagged_count + new_count \
            + max(0, sweep_to - sweep_from)
        cursor = db.execute(
            "UPDATE resource_check_state SET status = 'running',"
            " run_token = ?, check_date = ?, started_at = ?,"
            " heartbeat_at = ?, finished_at = NULL,"
            " max_resource_id = ?, total = ?, checked = 0,"
            " flagged = 0, removed = 0, restored = 0,"
            " last_error = NULL, sweep_from = ?, sweep_to = ?,"
            " new_from = ?"
            " WHERE id = 1 AND (status != 'running'"
            " OR heartbeat_at IS NULL OR heartbeat_at < ?"
            " OR run_token = ?)",
            (token, check_date, started, started, max_id, total,
             sweep_from, sweep_to, new_from, stale_before, token))
        row = db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()
        return cursor.rowcount == 1, _state_dict(row)

    claimed, state = _write_with_retry(db_path, claim)
    return (state if claimed else None), state


def _read_batch(db_path, max_resource_id, last_id, batch_size,
                where=None, params=()):
    """Read the next batch of listings by id, smallest first.

    Plain id ranges only, on purpose: asking the database for
    an id range reads just those rows, while filtering by
    status made it scan the whole directory for every batch
    (about 49,000 rows read to fetch 50 listings, measured on
    the live database Dec 24, 2026). The one place a status
    filter is used is the short flagged list, and that is read
    in one big batch. Callers skip any status the check does
    not cover, the same rows the old status filter left out.
    """
    sql = (
        "SELECT id, name, website, status,"
        " COALESCE(consecutive_failures, 0) AS failures,"
        " last_failure_date FROM resources"
        " WHERE id > ? AND id <= ?")
    if where:
        sql += " AND " + where
    sql += " ORDER BY id LIMIT ?"
    connection = dbmod.connect(db_path)
    try:
        rows = connection.execute(
            sql, (last_id, max_resource_id) + tuple(params)
            + (batch_size,)).fetchall()
        return [{key: row[key] for key in row.keys()} for row in rows]
    finally:
        connection.close()


def _fetch_url(fetch, url):
    try:
        ok = fetch(url)
    except Exception as exc:  # network trouble: change nothing
        return url, None, str(exc)
    return url, (None if ok is None else bool(ok)), None


def _fetch_batch(rows, fetch, cache, max_workers):
    """Check a batch's websites with no database connection open."""
    urls = []
    seen = set()
    for row in rows:
        url = (row["website"] or "").strip()
        if url and url not in cache and url not in seen:
            seen.add(url)
            urls.append(url)
    if urls:
        if max_workers <= 1 or len(urls) == 1:
            fetched = [_fetch_url(fetch, url) for url in urls]
        else:
            with ThreadPoolExecutor(
                    max_workers=min(max_workers, len(urls))) as pool:
                fetched = list(pool.map(
                    lambda url: _fetch_url(fetch, url), urls))
        for url, ok, error in fetched:
            cache[url] = (ok, error)
    return cache


def _apply_batch(db_path, token, rows, cache, today, counts):
    """Save one fetched batch plus progress in a short transaction."""

    def apply(db):
        # Fencing first: if this run was declared stale and another
        # run claimed the row, this process must not write anything.
        cursor = db.execute(
            "UPDATE resource_check_state SET heartbeat_at = ?"
            " WHERE id = 1 AND status = 'running' AND run_token = ?",
            (_stamp(), token))
        if cursor.rowcount != 1:
            raise _RunLost()

        delta = {"checked": len(rows), "flagged": 0,
                 "removed": 0, "restored": 0}
        logs = []
        notes = []
        for row in rows:
            website = (row["website"] or "").strip()
            if not website:
                # Nothing was checked, so nothing is stamped. The
                # run still counts the row as visited for progress,
                # but last_checked stays the real verification date.
                continue
            ok, error = cache[website]
            if error is not None:
                notes.append("Could not reach %s for %s (%s)"
                             % (website, row["name"], error))
                logs.append("SKIP %s (%s): check failed (%s)"
                            % (row["name"], website, error))
            if ok is None:
                # The check itself could not run. Never count this
                # as a failure — a network blip must not hide a
                # listing — and never stamp it checked either.
                continue
            if ok:
                if row["status"] == "removed":
                    # The check never restores a removed listing:
                    # only the owner brings one back. Stamp the
                    # check and clear the failure count, nothing
                    # more.
                    db.execute(
                        "UPDATE resources SET consecutive_failures = 0,"
                        " last_failure_date = NULL, last_checked = ?"
                        " WHERE id = ?",
                        (today, row["id"]))
                    logs.append(
                        "STILL REMOVED %s: website loads again, left"
                        " removed for the owner to decide"
                        % row["name"])
                    continue
                if row["status"] == "flagged":
                    logs.append(
                        "OK AGAIN %s: website loads again, flag cleared"
                        % row["name"])
                db.execute(
                    "UPDATE resources SET status = 'verified',"
                    " consecutive_failures = 0, last_failure_date = NULL,"
                    " last_checked = ? WHERE id = ?",
                    (today, row["id"]))
                continue

            if row["last_failure_date"] == today:
                # Already counted today. A second click, a retry,
                # or a restarted check is not a second failed day.
                db.execute(
                    "UPDATE resources SET last_checked = ? WHERE id = ?",
                    (today, row["id"]))
                continue
            failures = (row["failures"] or 0) + 1
            # However many days in a row the site stays gone, the
            # listing stays flagged and on the public list. Only
            # the owner takes a listing off, after re-checking it
            # herself.
            db.execute(
                "UPDATE resources SET status = 'flagged',"
                " consecutive_failures = ?, last_failure_date = ?,"
                " last_checked = ? WHERE id = ?",
                (failures, today, today, row["id"]))
            if failures == 1:
                delta["flagged"] += 1
                logs.append("FLAG %s: website %s did not answer"
                            % (row["name"], website))
            else:
                logs.append(
                    "STILL DOWN %s: website %s failed day %d - stays"
                    " flagged, owner decides"
                    % (row["name"], website, failures))

        db.execute(
            "UPDATE resource_check_state SET heartbeat_at = ?,"
            " checked = ?, flagged = ?, removed = ?, restored = ?"
            " WHERE id = 1 AND status = 'running' AND run_token = ?",
            (_stamp(),
             counts["checked"] + delta["checked"],
             counts["flagged"] + delta["flagged"],
             counts["removed"] + delta["removed"],
             counts["restored"] + delta["restored"], token))
        return delta, logs, notes

    return _write_with_retry(db_path, apply)


def _finish_run(db_path, token, counts, note, sweep_next_id):
    finished = _now()

    def finish(db):
        row = db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()
        state = _state_dict(row)
        if state["run_token"] != token:
            raise _RunLost()
        if state["status"] == "finished":
            return state
        if state["status"] != "running":
            raise _RunLost()
        db.execute(
            "INSERT INTO resource_checks"
            " (checked_at, total, flagged, notes) VALUES (?, ?, ?, ?)",
            (finished.strftime("%Y-%m-%d %H:%M:%S"),
             counts["checked"], counts["flagged"], note))
        # The day's total becomes the true checked count (the
        # claim's total was the plan, counted by id span), and
        # the sweep spot moves to where this run stopped, so
        # tomorrow's run takes the next slice. A run that is
        # interrupted never gets here, so its slice is simply
        # taken again by the run that replaces it.
        db.execute(
            "UPDATE resource_check_state SET status = 'finished',"
            " heartbeat_at = ?, finished_at = ?, checked = ?,"
            " flagged = ?, removed = ?, restored = ?, total = ?,"
            " sweep_next_id = ?,"
            " last_error = NULL WHERE id = 1 AND run_token = ?",
            (_stamp(finished), _stamp(finished), counts["checked"],
             counts["flagged"], counts["removed"], counts["restored"],
             counts["checked"], sweep_next_id, token))
        row = db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()
        return _state_dict(row)

    return _write_with_retry(db_path, finish)


def _fail_run(db_path, token, exc):
    message = ("%s: %s" % (type(exc).__name__, exc))[:500]
    finished = _stamp()

    def fail(db):
        db.execute(
            "UPDATE resource_check_state SET status = 'failed',"
            " heartbeat_at = ?, finished_at = ?, last_error = ?"
            " WHERE id = 1 AND status = 'running' AND run_token = ?",
            (finished, finished, message, token))
        row = db.execute(
            "SELECT * FROM resource_check_state WHERE id = 1").fetchone()
        return _state_dict(row)

    return _write_with_retry(db_path, fail)


def _result(state, started, note=""):
    return {
        "checked": state["checked"], "flagged": state["flagged"],
        "removed": state["removed"], "restored": state["restored"],
        "total": state["total"], "note": note, "started": started,
        "status": state["status"], "error": state["last_error"],
        "state": state,
    }


_CHECKABLE_STATUSES = ("verified", "flagged", "removed")


def _execute_claimed(db_path, state, fetch, batch_size, max_workers):
    token = state["run_token"]
    today = state["check_date"]
    counts = {"checked": 0, "flagged": 0, "removed": 0, "restored": 0}
    notes = []
    extra_notes = 0
    cache = {}
    seen = set()

    def run_segment(max_id, last_id, size, where=None, params=()):
        """Check one part of today's list, batch by batch.

        Returns nothing; raises _RunLost if a newer run has
        taken over. A listing already checked in an earlier
        segment today (a flagged listing inside the sweep
        slice, say) is skipped here, never counted twice.
        """
        while True:
            rows = _read_batch(db_path, max_id, last_id, size,
                               where, params)
            if not rows:
                return
            last_id = rows[-1]["id"]
            rows = [row for row in rows
                    if row["status"] in _CHECKABLE_STATUSES
                    and row["id"] not in seen]
            if not rows:
                continue
            for row in rows:
                seen.add(row["id"])
            # _read_batch has closed its connection, so no database
            # transaction or lock is held during this network work.
            _fetch_batch(rows, fetch, cache, max_workers)
            delta, logs, batch_notes = _apply_batch(
                db_path, token, rows, cache, today, counts)
            for key in counts:
                counts[key] += delta[key]
            for line in logs:
                _log(line)
            for note in batch_notes:
                if len(notes) < _MAX_NOTES:
                    notes.append(note)
                else:
                    extra_notes += 1

    try:
        # Flagged and removed listings first - they are checked
        # every day, and the list is short enough to read in
        # one big batch at a time.
        run_segment(state["max_resource_id"], 0, FLAGGED_BATCH_SIZE,
                    where="status IN ('flagged', 'removed')")
        # Then the listings added since the last run, while
        # they are still new: the ids above the biggest id the
        # last claimed run wrote down.
        run_segment(state["max_resource_id"], state["new_from"],
                    batch_size)
        # Then today's slice of the sweep through the rest of
        # the directory.
        run_segment(state["sweep_to"], state["sweep_from"],
                    batch_size)
        note = "; ".join(notes)
        if extra_notes:
            note += "; and %d more check problems (see the log)" \
                % extra_notes
        # Where tomorrow's sweep starts: the end of today's
        # slice, unless the slice reached the end of the
        # listings the sweep covers - then it starts over.
        span = max(1, -(-state["max_resource_id"] // SWEEP_DAYS))
        raw_next = state["sweep_from"] + span
        sweep_next = raw_next if raw_next < state["new_from"] else 0
        finished = _finish_run(db_path, token, counts, note,
                               sweep_next)
        _log("CHECK done: %d checked, %d flagged, %d removed,"
             " %d restored%s"
             % (counts["checked"], counts["flagged"],
                counts["removed"], counts["restored"],
                (" — " + note) if note else ""))
        return _result(finished, True, note)
    except _RunLost:
        _log("CHECK stopped: a newer check owns the run")
        return _result(check_status(db_path=db_path), True)
    except Exception as exc:
        _log("CHECK failed: %s: %s" % (type(exc).__name__, exc))
        try:
            failed = _fail_run(db_path, token, exc)
        except Exception as fail_exc:
            # The stale-heartbeat rule is the final backstop if the
            # database cannot even record the failure right now.
            _log("CHECK failure could not be recorded: %s" % fail_exc)
            failed = dict(state, status="failed", last_error=str(exc),
                          is_running=False, is_stale=False, **counts)
        return _result(failed, True)


def _prepare(db_path, fetch, check_date, batch_size, max_workers):
    resolved = _resolve_db_path(db_path)
    today = check_date or datetime.date.today().isoformat()
    state, current = _claim_run(resolved, today)
    return (resolved, fetch or _default_fetch, state, current,
            max(1, int(batch_size)), max(1, int(max_workers)))


def run_check(db_path=None, fetch=None, check_date=None,
              batch_size=BATCH_SIZE, max_workers=MAX_WORKERS):
    """Run today's check: flagged and removed listings, the
    listings added since the last run, and today's slice of
    the sweep through the rest of the directory.

    This synchronous form is for the command line and tests. It
    still claims the shared run and commits batch by batch; if a
    check is already running it returns that run's state with
    started=False instead of starting another.

    db_path is the local SQLite file to check. Leave it out to
    check the same database the app uses (Turso when configured).
    fetch is a function taking a URL and returning True/False/None;
    it defaults to a real HEAD request. check_date exists so tests
    can prove one-day/two-day behaviour without waiting a day.
    """
    resolved, fetch, state, current, batch_size, max_workers = _prepare(
        db_path, fetch, check_date, batch_size, max_workers)
    if state is None:
        return _result(current, False)
    return _execute_claimed(resolved, state, fetch,
                            batch_size, max_workers)


def start_check(db_path=None, fetch=None, check_date=None,
                batch_size=BATCH_SIZE, max_workers=MAX_WORKERS):
    """Claim the shared run and check in a background thread.

    Returns as soon as the run is claimed (or refused because one
    is already running), so the admin button never waits for
    thousands of websites.
    """
    resolved, fetch, state, current, batch_size, max_workers = _prepare(
        db_path, fetch, check_date, batch_size, max_workers)
    if state is None:
        return _result(current, False)
    thread = threading.Thread(
        target=_execute_claimed,
        args=(resolved, state, fetch, batch_size, max_workers),
        name="verified-aid-daily-check", daemon=True)
    try:
        thread.start()
    except Exception as exc:
        _log("CHECK could not start: %s: %s"
             % (type(exc).__name__, exc))
        return _result(_fail_run(resolved, state["run_token"], exc), True)
    return _result(state, True)


def ensure_daily_check(db_path=None):
    """Start today's check if none has finished today and none is
    running. Returns the state dict either way.

    The app calls this (in a background thread, and only when the
    live Turso database is configured) so the daily check runs
    every day on its own - nobody has to press the admin button.
    start_check claims the run atomically, so two callers can
    never start two runs.

    A run whose heartbeat has gone stale (the host restarted or
    the thread died partway) is restarted even though its
    check_date is today - otherwise one stall would silently
    cancel the rest of today's check. Restarting is safe: a
    failure already counted today is never counted again, and
    the checker never removes a listing.
    """
    state = check_status(db_path)
    today = datetime.date.today().isoformat()
    if state["is_running"]:
        return state
    if state["check_date"] == today and not state.get("is_stale"):
        return state
    return start_check(db_path)


if __name__ == "__main__":
    result = run_check()
    if not result["started"]:
        print("A daily check is already running: %d of %d listings"
              " checked so far." % (result["checked"], result["total"]))
    elif result["status"] == "failed":
        print("Daily check stopped: %s" % result["error"])
        raise SystemExit(1)
    else:
        print("Checked %(checked)d resources, flagged %(flagged)d,"
              " removed %(removed)d, restored %(restored)d." % result)
        if result["note"]:
            print("Note:", result["note"])
