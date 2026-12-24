"""Password reset for Verified Aid professional accounts.

Built Dec 22, 2026, ahead of any problems: people will forget
passwords, and there was no way back in except asking Melanie.

How it works:

- The login page links to a "Forgot your password?" page. The
  person types the work email they signed up with.
- The answer page says the same thing whether or not that email
  has an account, so the page never tells anyone which emails are
  signed up. Only an address with an account gets an email.
- The email carries a one-time link that works for one hour.
  Opening it lets the person set a new password. Once it is used,
  or the hour passes, the link is dead and they can ask for a new
  one.
- Only the newest link works: asking again kills the older links.
- At most three reset emails go to one account in an hour, so the
  form cannot be used to spam someone's inbox.

Safety rules built in here:

- The database stores only a SHA-256 hash of each link's token,
  never the token itself, and never a password or password hash
  beyond the account's own.
- Tokens and passwords are never logged or printed.
- Sending uses the same Resend setup as the approved-and-paid
  follow-up email (followup_email.settings_from_env): same sender,
  same reply-to, enabled by the same deployment settings. If that
  sending is not configured, no network call is made; the request
  still answers the same on the page, and Melanie can help by hand.
- What happened with the send is written on the reset row itself
  (send_status / send_detail), and a send that did not go out also
  lands in the admin action log. A failed send used to leave no
  trace at all — Dec 23, 2026 a reset email never arrived and
  nothing anywhere said why. Now the row and the log say it plain:
  sent, or not sent and the reason (sender not configured, the
  provider's http code, a network error). The API key and the
  provider's response body are never written anywhere.
"""

import hashlib
import json
import secrets
import time
import urllib.error
import urllib.request

import followup_email

SUBJECT = "Reset your Verified Aid password"
RESET_URL_BASE = "https://verifiedaid.org/reset-password/"
TOKEN_TTL_SECONDS = 3600  # one hour
MAX_SENDS_PER_HOUR = 3
RESEND_ENDPOINT = "https://api.resend.com/emails"


def ensure_schema(db):
    """Create the reset table. Called from init_db."""
    db.execute(
        "CREATE TABLE IF NOT EXISTS password_resets ("
        " id INTEGER PRIMARY KEY,"
        " professional_id INTEGER NOT NULL,"
        " token_hash TEXT NOT NULL,"
        " created_epoch INTEGER NOT NULL,"
        " expires_epoch INTEGER NOT NULL,"
        " used_epoch INTEGER,"
        " send_status TEXT,"
        " send_detail TEXT)")
    # The table already lives in the real database without the two
    # send columns; add them when they are missing so old rows and
    # new rows read the same way.
    columns = [row[1] for row in db.execute(
        "PRAGMA table_info(password_resets)").fetchall()]
    if columns and "send_status" not in columns:
        db.execute(
            "ALTER TABLE password_resets ADD COLUMN send_status TEXT")
    if columns and "send_detail" not in columns:
        db.execute(
            "ALTER TABLE password_resets ADD COLUMN send_detail TEXT")
    db.execute(
        "CREATE INDEX IF NOT EXISTS password_resets_token"
        " ON password_resets (token_hash)")
    db.commit()


def _record_send(db, reset_id, professional_id, status, detail):
    """Write what happened with one reset email, in two places.

    On the reset row, so the answer sits with the request. And —
    when the email did not go out — in the admin action log Melanie
    already reads, saying which account and why, in plain words.
    Only safe words are stored: a status, an http code, or the
    provider's message id. Never the API key, never the provider's
    response body. A logging hiccup must never break the reset
    page, so both writes are guarded.
    """
    try:
        db.execute(
            "UPDATE password_resets SET send_status = ?,"
            " send_detail = ? WHERE id = ?",
            (status, detail, reset_id))
        db.commit()
    except Exception:  # noqa: BLE001 - the page answer comes first
        pass
    if status == "sent":
        return
    try:
        db.execute(
            "INSERT INTO admin_actions (action, detail, created_at)"
            " VALUES (?, ?, datetime('now'))",
            ("password reset email not sent",
             "account %d: %s (%s)"
             % (professional_id, status, detail or "no detail")))
        db.commit()
    except Exception:  # noqa: BLE001 - a log must not block the page
        pass


def _token_hash(token):
    return hashlib.sha256((token or "").encode("utf-8")).hexdigest()


def message_text(name, reset_url):
    """Melanie's plain words for the reset email."""
    return (
        "Hi %s,\n\n"
        "You asked to reset your Verified Aid password. Tap this "
        "link to set a new one:\n\n"
        "%s\n\n"
        "The link works for one hour, and it can only be used "
        "once.\n\n"
        "If you did not ask for this, you can ignore this email. "
        "Your password stays the same.\n\n"
        "— Melanie Kennon\n"
        "Verified Aid\n"
        "Real help, right now — built for the person who needs help "
        "tonight.\n" % (followup_email.first_name(name), reset_url))


def send_reset_email(settings, professional, reset_url, reset_id,
                     opener=None):
    """Send one reset email through Resend HTTPS.

    Returns (status, provider_message_id, safe_detail), the same
    shape as followup_email.send_via_resend: sent, failed, or
    uncertain. Provider response bodies are not stored.
    """
    opener = opener or urllib.request.urlopen
    payload = {
        "from": settings["from"],
        "to": [professional["work_email"]],
        "reply_to": settings["reply_to"],
        "subject": SUBJECT,
        "text": message_text(professional["name"], reset_url),
    }
    request = urllib.request.Request(
        RESEND_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + settings["api_key"],
            "Content-Type": "application/json",
            "User-Agent": "VerifiedAid/1.0",
            "Idempotency-Key": "verified-aid-password-reset/%d"
                               % int(reset_id),
        })
    try:
        with opener(request, timeout=10) as response:
            code = int(getattr(response, "status", 200) or 200)
            body = response.read()
    except urllib.error.HTTPError as exc:
        code = int(exc.code)
        if code in (408, 409) or code >= 500:
            return "uncertain", None, "http_%d" % code
        return "failed", None, "http_%d" % code
    except Exception:  # timeout / DNS / connection: outcome unknown
        return "uncertain", None, "network_error"
    if code < 200 or code >= 300:
        if code in (408, 409) or code >= 500:
            return "uncertain", None, "http_%d" % code
        return "failed", None, "http_%d" % code
    try:
        message_id = (json.loads(body.decode("utf-8")) or {}).get("id")
    except Exception:
        return "uncertain", None, "invalid_success_response"
    if not message_id:
        return "uncertain", None, "missing_message_id"
    return "sent", str(message_id), None


def request_reset(db, work_email, env=None, sender=None, now=None):
    """Start a reset for an email address, if it has an account.

    Internal result only — the page answers the same either way.
    Returns a dict whose status is one of: sent, no_account,
    limited (too many this hour), not_sent_disabled (sender not
    configured), failed, uncertain.
    """
    now = int(time.time()) if now is None else int(now)
    email = (work_email or "").strip().lower()
    pro = db.execute(
        "SELECT id, name, work_email FROM professionals"
        " WHERE work_email = ?", (email,)).fetchone()
    if pro is None:
        return {"status": "no_account"}
    recent = db.execute(
        "SELECT COUNT(*) AS n FROM password_resets"
        " WHERE professional_id = ? AND created_epoch > ?",
        (pro["id"], now - 3600)).fetchone()["n"]
    if recent >= MAX_SENDS_PER_HOUR:
        return {"status": "limited"}
    token = secrets.token_urlsafe(32)
    # Older unused links for this account stop working now; only
    # the newest link can be used.
    db.execute(
        "UPDATE password_resets SET used_epoch = ?"
        " WHERE professional_id = ? AND used_epoch IS NULL",
        (now, pro["id"]))
    cur = db.execute(
        "INSERT INTO password_resets (professional_id, token_hash,"
        " created_epoch, expires_epoch) VALUES (?, ?, ?, ?)",
        (pro["id"], _token_hash(token), now,
         now + TOKEN_TTL_SECONDS))
    db.commit()
    reset_id = cur.lastrowid
    settings = followup_email.settings_from_env(env)
    if settings is None:
        # No network call is made. Say so on the row and in the
        # admin log instead of letting it pass in silence — that
        # silence is how the Dec 23, 2026 reset email went missing
        # with nothing anywhere saying why.
        _record_send(db, reset_id, pro["id"], "not_sent_disabled",
                     "sender_not_configured")
        return {"status": "not_sent_disabled"}
    if sender is None:
        sender = send_reset_email
    reset_url = RESET_URL_BASE + token
    try:
        status, message_id, detail = sender(
            settings,
            {"id": pro["id"], "name": pro["name"],
             "work_email": pro["work_email"]},
            reset_url, reset_id)
    except Exception:  # a sender bug still answers the same page
        status, message_id, detail = "uncertain", None, "sender_error"
    if status not in ("sent", "failed", "uncertain"):
        status, message_id, detail = "uncertain", None, "sender_error"
    if status == "sent":
        detail = message_id
    _record_send(db, reset_id, pro["id"], status, detail)
    return {"status": status}


def find_valid_reset(db, token, now=None):
    """The reset row for a live link, or None if the link is dead."""
    now = int(time.time()) if now is None else int(now)
    if not token:
        return None
    return db.execute(
        "SELECT * FROM password_resets WHERE token_hash = ?"
        " AND used_epoch IS NULL AND expires_epoch > ?",
        (_token_hash(token), now)).fetchone()


def complete_reset(db, token, password_hash, now=None):
    """Set the new password and burn the link. True when it worked."""
    now = int(time.time()) if now is None else int(now)
    row = find_valid_reset(db, token, now=now)
    if row is None:
        return False
    db.execute(
        "UPDATE professionals SET password_hash = ? WHERE id = ?",
        (password_hash, row["professional_id"]))
    db.execute(
        "UPDATE password_resets SET used_epoch = ? WHERE id = ?",
        (now, row["id"]))
    db.commit()
    return True
