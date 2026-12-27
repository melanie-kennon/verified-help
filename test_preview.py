"""Tests for the public /preview page of Verified Aid. Run with:
python3 test_preview.py

Uses a throwaway database file. Never touches the live site.

The preview page is public on purpose: real coverage numbers and
a small FIXED sample of listings, so a professional or organization can see what
the directory is before subscribing. It must never become a back
door into the directory — no search, no browse, no filtering, and
the domestic violence address rule applies to the sample exactly
as it does everywhere else.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp_preview.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


# The fixed sample the preview page must show, in order.
SAMPLE_NAMES = [
    "North Raleigh Ministries",
    "New Directions of Horry County",
    "Bethany House of Northern Virginia",
    "REAL Crisis Intervention",
    "Tennessee REDLINE (Addiction Treatment Referral Line)",
    "Covenant HomeCare",
    "Atlanta Legal Aid Society - Fulton (Downtown Headquarters)",
    "Randolph County Partnership for Children",
]

CARD_MARKER = b'class="card mb-3 sample-listing"'


# --- the page itself, logged out -------------------------------------------

r = client.get("/preview")
check("preview loads logged out", r.status_code == 200)
check("preview has the crisis banner", b"In danger right now? Call" in r.data)
check("preview says Built by Melanie Kennon",
      b"Built by Melanie Kennon" in r.data)
check("preview labels its sample section", b"Sample listings" in r.data)
check("preview says what a paid account unlocks",
      b"What a paid account unlocks" in r.data)
check("preview shows both new prices",
      b"$15.00/month for one person" in r.data
      and b"One flat price a month for your whole company" in r.data
      and b"Up to 10 people" in r.data and b"$99/month" in r.data
      and b"11 to 25 people" in r.data and b"$199/month" in r.data
      and b"26 to 50 people" in r.data and b"$349/month" in r.data
      and b"Over 50 people" in r.data
      and b"$12.00" not in r.data)
check("preview shows the whole-company package card",
      b"Whole company" in r.data
      and b"One bill for the whole group" in r.data)
check("preview has no old price, checkout, or QR",
      b"$29" not in r.data
      and b"https://buy.stripe.com/8x200idtx25Q3H0dwl4Ni01" not in r.data
      and b"/static/qr-subscribe.png" not in r.data)
check("preview shows the individual button and QR code only",
      b'href="https://buy.stripe.com/00w14m0GL7qaa5ofEt4Ni02"' in r.data
      and b"Subscribe as an individual" in r.data
      and b"Individual QR code" in r.data
      and b"qr-subscribe-individual.png" in r.data
      and b"https://buy.stripe.com/fZucN42OT5i24L44ZP4Ni03" not in r.data
      and b"Subscribe as an organization" not in r.data
      and b"Organization QR code" not in r.data
      and b"qr-subscribe-organization.png" not in r.data)
check("preview shows the three package pay buttons",
      b'href="https://buy.stripe.com/4gMbJ06154dYfpIeAp4Ni05"' in r.data
      and b"Pay $99/month" in r.data
      and b'href="https://buy.stripe.com/5kQ5kC7596m6gtMdwl4Ni06"' in r.data
      and b"Pay $199/month" in r.data
      and b'href="https://buy.stripe.com/bJe8wO0GL11M7Xg63T4Ni07"' in r.data
      and b"Pay $349/month" in r.data)
check("preview shows veterans, rental, and power bill counts",
      b"Veterans Services:" in r.data
      and b"Rental Assistance:" in r.data
      and b"Power Bill Help:" in r.data
      and b"types of help" in r.data)
check("preview sample cards show help offered",
      b"Help offered:" in r.data)
check("preview links to the subscribe page", b'href="/subscribe"' in r.data)
check("preview links to the access-request page",
      b'href="/signup"' in r.data)

# --- live coverage numbers, read from the database --------------------------

with appmod.app.app_context():
    db = appmod.get_db()
    expected_total = db.execute(
        "SELECT COUNT(*) FROM resources WHERE " + appmod.public_where()
    ).fetchone()[0]
    expected_nc = db.execute(
        "SELECT COUNT(*) FROM resources WHERE state = 'NC'"
        " AND is_national = 0 AND " + appmod.public_where()
    ).fetchone()[0]
check("preview shows the live total listing count",
      ("<strong>%d verified listings</strong>" % expected_total).encode()
      in r.data)
check("preview shows the live per-state count",
      ("North Carolina: %d" % expected_nc).encode() in r.data)
check("preview shows category counts",
      b"Domestic Violence Support:" in r.data
      and b"Home Health:" in r.data)

# --- the fixed sample --------------------------------------------------------

check("preview renders exactly the fixed number of sample listings",
      r.data.count(CARD_MARKER) == len(SAMPLE_NAMES))
for name in SAMPLE_NAMES:
    check("sample includes %s" % name, name.encode() in r.data)
check("sample shows intake details",
      b"Who can use it:" in r.data and b"What to bring:" in r.data
      and b"How intake works:" in r.data)
check("a real listing outside the sample does not leak onto preview",
      b"Augusta Rescue Mission" not in r.data)

# --- the domestic violence address rule holds on the sample -----------------

with appmod.app.app_context():
    db = appmod.get_db()
    dv_row = db.execute(
        "SELECT * FROM resources WHERE name = ?",
        ("Bethany House of Northern Virginia",)).fetchone()
check("the DV sample listing is in the database", dv_row is not None)
check("can_show_address refuses the DV sample listing",
      dv_row is not None and not appmod.can_show_address(dv_row))
check("preview prints the DV no-address safety note",
      r.data.count(b"No street address is shown for domestic violence"
                   b" services") == 1)

# --- no search, browse, or filtering through /preview ------------------------

r2 = client.get("/preview?q=shelter&state=NC&category=shelter&zip=27288"
                "&county=Forsyth&audience=families")
check("preview with query params still loads", r2.status_code == 200)
check("query params do not change the sample size",
      r2.data.count(CARD_MARKER) == len(SAMPLE_NAMES))
for name in SAMPLE_NAMES:
    check("query params keep sample listing %s" % name,
          name.encode() in r2.data)
check("query params do not pull in other listings",
      b"Augusta Rescue Mission" not in r2.data)

# --- the links from the public pages -----------------------------------------

r = client.get("/")
check("landing page links to the preview", b'href="/preview"' in r.data)
check("landing page labels the preview button",
      b"Preview the directory" in r.data)
r = client.get("/subscribe")
check("subscribe page links to the preview", b'href="/preview"' in r.data)
check("subscribe page labels the preview button",
      b"Preview the directory" in r.data)

r = client.get("/preview")
check("preview page has no setup-updated copy now the link exists",
      b"Online subscription setup is being updated" not in r.data
      and b"Subscribe as an individual" in r.data
      and b"Subscribe as an organization" not in r.data)

print("\n%d checks passed" % PASSED)
