"""Approved-account follow-up email for Verified Aid.

One email, once per professional account, only when an Admin
action newly approves that account. Since Dec 30, 2026 an
approval starts the account's 7 free days, so the email goes
out at approval — the account is active right away, paid or
not. Marking the account paid later never sends a second one.

Safety rules built in here:

- Accounts already approved when this table is first set up
  get a durable ``existing`` marker and are never backfilled. The
  same sweep on later starts also suppresses any approved
  account with no marker, so a restart can never turn old
  accounts into a mailing list.
- The known local test account and reserved test/example addresses
  are never emailed.
- A durable marker row is claimed in the database *before* any
  network call. Later Admin edits, repeated saves, restarts and
  unpaid/paid toggles find that marker and do not resend.
- If the provider outcome is uncertain (timeout, connection error,
  5xx, or a success response we cannot read), the marker stays
  blocking as ``uncertain``; nothing automatically sends a duplicate.
  A definite provider rejection is ``failed`` and also blocks
  automatic retries, so Melanie can follow up by hand.
- If sending is not explicitly enabled and fully configured, no
  network call is made. A transition then records
  ``not_sent_disabled`` rather than silently queueing stale mail to
  surprise someone when settings appear later.

Sending uses Resend's HTTPS API, not SMTP: Verified Aid runs on a
free Render web service, and Render blocks outbound SMTP ports
25/465/587 on free services. All settings come only from deployment
environment variables; see EMAIL_SETUP.md. No password or other
private account detail is ever put in the message, marker detail,
or logs.
"""

import json
import os
import re
import urllib.error
import urllib.request
import uuid

SUBJECT = "You're in — you can now log in to Verified Aid"
LOGIN_URL = "https://verifiedaid.org/login"
RESEND_ENDPOINT = "https://api.resend.com/emails"

ENABLED_ENV = "VERIFIED_AID_FOLLOWUP_EMAIL_ENABLED"
API_KEY_ENV = "RESEND_API_KEY"
FROM_ENV = "VERIFIED_AID_EMAIL_FROM"
REPLY_TO_ENV = "VERIFIED_AID_EMAIL_REPLY_TO"

_TEST_DOMAINS = {
    "test.com", "example.com", "example.org", "example.net",
    "localhost",
}
_TEST_TLDS = {"test", "invalid", "localhost", "example"}
_TITLES = {
    "dr", "doctor", "mr", "mrs", "ms", "miss", "prof", "professor",
    "rev", "reverend",
}


def ensure_schema_and_baseline(db):
    """Create the once-only marker table and suppress existing access.

    Called from init_db. Inserting an ``existing`` marker for every
    currently approved account with no marker is deliberate on every
    start: a proper new approval claims its marker in the same
    commit as the Admin change, before sending, so the only
    unmarked approved rows a start can see are pre-feature accounts
    or rows changed outside the Admin approval path. Neither should
    ever be backfilled automatically.
    """
    db.execute(
        "CREATE TABLE IF NOT EXISTS professional_followup_emails ("
        " professional_id INTEGER PRIMARY KEY,"
        " status TEXT NOT NULL,"
        " claim_token TEXT,"
        " provider_message_id TEXT,"
        " detail TEXT,"
        " created_at TEXT,"
        " updated_at TEXT)")
    db.execute(
        "INSERT OR IGNORE INTO professional_followup_emails"
        " (professional_id, status, detail, created_at, updated_at)"
        " SELECT id, 'existing', 'already approved',"
        " datetime('now'), datetime('now') FROM professionals"
        " WHERE approved = 1")
    db.commit()


def fixed_from_address(value):
    """Put back a closing bracket that went missing from the sender.

    The sender setting is typed by hand in the hosting dashboard.
    On Dec 23, 2026 the live value read "Verified Aid
    <hello@mail.verifiedaid.org" — the closing ">" never made it
    in, the dashboard field would not take typing to fix it, and
    Resend refused every email over it (http 422): the follow-up
    email and the password reset email both stopped. So the site
    fixes the address itself, right here, the one place both
    senders get their settings from. The repair is only that one
    character: a value with a "<" that does not end with ">" gets
    its ">" back. Nothing else about the value is changed.
    """
    value = (value or "").strip()
    if "<" in value and not value.endswith(">"):
        value += ">"
    return value


def settings_from_env(env=None):
    """Return complete sender settings, or None to stay disabled.

    Explicit enablement plus all three sender fields are required.
    Reply-To is required because the approved wording says "just
    reply to this email"; a sending subdomain may have no inbox.
    Values are never logged or returned anywhere user-facing.
    """
    env = os.environ if env is None else env
    if (env.get(ENABLED_ENV) or "").strip() != "1":
        return None
    settings = {
        "api_key": (env.get(API_KEY_ENV) or "").strip(),
        "from": fixed_from_address(env.get(FROM_ENV)),
        "reply_to": (env.get(REPLY_TO_ENV) or "").strip(),
    }
    if not all(settings.values()):
        return None
    if any(("\r" in value or "\n" in value)
           for value in settings.values()):
        return None
    if any(ch.isspace() for ch in settings["api_key"]):
        return None
    if "@" not in settings["from"] or "@" not in settings["reply_to"]:
        return None
    return settings


def is_test_account(email):
    email = (email or "").strip().lower()
    if email == "test@test.com" or "@" not in email:
        return True
    domain = email.rsplit("@", 1)[1].strip().rstrip(".")
    return (domain in _TEST_DOMAINS
            or domain.rsplit(".", 1)[-1] in _TEST_TLDS
            or domain.endswith((".example.com", ".example.org",
                                ".example.net")))


def first_name(name):
    """First given name, skipping a courtesy/professional title."""
    clean = re.sub(r"[\r\n]+", " ", name or "").strip()
    parts = [p.strip(",") for p in clean.split() if p.strip(",")]
    while parts and parts[0].lower().rstrip(".") in _TITLES:
        parts.pop(0)
    return parts[0] if parts else "there"


def message_text(name):
    """Melanie's approved wording, with the step-by-step login and
    how-to-use guide she asked for on Dec 17, 2026."""
    return (
        "Hi %s,\n\n"
        "Good news — your Verified Aid account is approved and active.\n\n"
        "HOW TO LOG IN\n"
        "1. Go to: %s\n"
        "2. Type the email address you used when you signed up.\n"
        "3. Type the password you chose when you signed up.\n"
        "4. Tap Log in.\n\n"
        "HOW TO FIND HELP\n"
        "1. On the first screen, under \"Find help near you,\" type what "
        "the person needs in the \"What do you need?\" box — for example, "
        "\"shelter tonight\" or \"food pantry.\"\n"
        "2. Type the ZIP code, city, or county where the person is.\n"
        "3. Tap the blue Search button. The places that can help will "
        "show on the next screen.\n\n"
        "In a hurry? Use the \"Quick help — one tap\" buttons instead: "
        "type the place first, then tap Shelter Tonight, Meals / Bag "
        "Lunches, Food Pantry, Power Bill Help, Crisis Help, or Domestic "
        "Violence.\n\n"
        "For someone who needs help tonight, tap Tonight's Plan and "
        "enter the ZIP or county — it puts a warm place, a meal, crisis "
        "help, and who to call first on one page.\n\n"
        "For forms and step-by-step guides, tap Forms in the menu at "
        "the top, then tap the situation that fits.\n\n"
        "If you can't get in, just reply to this email and we'll help.\n\n"
        "Thank you for the work you do.\n\n"
        "— Melanie Kennon\n"
        "Verified Aid\n"
        "Real help, right now — built for the person who needs help "
        "tonight.\n" % (first_name(name), LOGIN_URL))


def _approved(row):
    if row is None:
        return False
    return bool(row["approved"])


def claim_transition(db, before, after, env=None):
    """Claim the once-only marker for a genuinely new approval.

    Must be called in the same database transaction as the Admin
    update, before commit. Returns None when the account was not
    newly approved by this action — it was already approved, or it
    still is not. Otherwise returns a small dict; only a returned
    ``sending`` claim whose token is in the database may make a
    network call, and only after the caller commits.
    """
    if _approved(before) or not _approved(after):
        return None
    professional_id = int(after["id"])
    settings = settings_from_env(env)
    if is_test_account(after["work_email"]):
        status, detail = "suppressed_test", "test account"
        settings = None
    elif settings is None:
        status, detail = "not_sent_disabled", "sender not configured"
    else:
        status, detail = "sending", None
    token = uuid.uuid4().hex
    db.execute(
        "INSERT OR IGNORE INTO professional_followup_emails"
        " (professional_id, status, claim_token, detail, created_at,"
        " updated_at) VALUES (?, ?, ?, ?, datetime('now'),"
        " datetime('now'))",
        (professional_id, status, token, detail))
    marker = db.execute(
        "SELECT * FROM professional_followup_emails"
        " WHERE professional_id = ?", (professional_id,)).fetchone()
    if marker is None or marker["claim_token"] != token:
        # Another request, an earlier transition, the baseline, or a
        # prior sent/failed/uncertain attempt owns this account.
        return {"professional_id": professional_id,
                "status": "already_recorded",
                "marker_status": marker["status"] if marker else None}
    return {
        "professional_id": professional_id,
        "status": status,
        "claim_token": token,
        "settings": settings,
        # Only what the email needs; never the password hash.
        "professional": {
            "id": professional_id,
            "name": after["name"],
            "work_email": after["work_email"],
        },
    }


def send_via_resend(settings, professional, opener=None):
    """Send one message through Resend HTTPS.

    Returns (status, provider_message_id, safe_detail), where status
    is sent, failed, or uncertain. Provider response bodies are not
    stored: they can echo addresses and are not needed to block a
    duplicate.
    """
    opener = opener or urllib.request.urlopen
    payload = {
        "from": settings["from"],
        "to": [professional["work_email"]],
        "reply_to": settings["reply_to"],
        "subject": SUBJECT,
        "text": message_text(professional["name"]),
    }
    request = urllib.request.Request(
        RESEND_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + settings["api_key"],
            "Content-Type": "application/json",
            "User-Agent": "VerifiedAid/1.0",
            # Second line of defence within Resend's 24-hour window;
            # the database marker is the permanent once-only rule.
            "Idempotency-Key": "verified-aid-followup/%d"
                               % int(professional["id"]),
        })
    try:
        with opener(request, timeout=10) as response:
            code = int(getattr(response, "status", 200) or 200)
            body = response.read()
    except urllib.error.HTTPError as exc:
        code = int(exc.code)
        # 408/409 and 5xx may mean the request was processed.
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


def deliver_claim(db, claim, sender=None):
    """Make the one network attempt for a committed sending claim."""
    if not claim or claim.get("status") != "sending":
        return claim
    sender = sender or send_via_resend
    try:
        status, message_id, detail = sender(
            claim["settings"], claim["professional"])
    except Exception:  # a sender bug still must not allow a retry
        status, message_id, detail = "uncertain", None, "sender_error"
    if status not in ("sent", "failed", "uncertain"):
        status, message_id, detail = "uncertain", None, "sender_error"
    db.execute(
        "UPDATE professional_followup_emails SET status = ?,"
        " provider_message_id = ?, detail = ?,"
        " updated_at = datetime('now')"
        " WHERE professional_id = ? AND claim_token = ?"
        " AND status = 'sending'",
        (status, message_id, detail, claim["professional_id"],
         claim["claim_token"]))
    db.commit()
    result = dict(claim)
    result.pop("settings", None)  # never carry the API key onward
    result["status"] = status
    result["detail"] = detail
    return result
