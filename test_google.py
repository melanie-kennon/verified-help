"""Tests for the Google search fix (Dec 30, 2026).
Run with:
python3 test_google.py

Uses a throwaway database file. Never touches the live site.

The rule being tested: search engines may read the public
pages — the home page, pricing, the preview, sign up, log in,
how verification works, the correction form, and the county
proof pages — and nothing else. The directory and every
signed-in page stay out of search, the sitemap lists only the
public pages, the Google ownership file still answers, and
the home page tells search engines plainly what Verified Aid
is, with the structured name and address of the site.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TEST_DB = "/tmp/test_verifiedhelp.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
os.environ.pop("ALLOW_DEMO_LOGINS", None)

client = appmod.app.test_client()

PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


# ---------------------------------------------------------------------------
# robots.txt: public pages in, signed-in pages out
# ---------------------------------------------------------------------------

r = client.get("/robots.txt")
check("robots.txt loads", r.status_code == 200)
robots = r.data
check("robots.txt allows crawling", b"Allow: /" in robots)
check("robots.txt does not block the whole site",
      b"\nDisallow: /\n" not in b"\n" + robots + b"\n")
check("robots.txt points at the sitemap", b"Sitemap:" in robots
      and b"/sitemap.xml" in robots)

for path in ("/search", "/browse", "/invite", "/frontline", "/forms",
             "/reviews", "/questions", "/admin", "/subscription",
             "/forgot-password", "/reset-password", "/saved"):
    check("robots.txt disallows %s" % path,
          ("Disallow: %s\n" % path).encode() in robots)

for path in ("/subscribe", "/preview", "/signup", "/login",
             "/how-it-works", "/provider-correction", "/proof",
             "/googled9f5c351498206b7.html"):
    check("robots.txt does not disallow %s" % path,
          ("Disallow: %s" % path).encode() not in robots)

# ---------------------------------------------------------------------------
# sitemap.xml: only the public pages
# ---------------------------------------------------------------------------

r = client.get("/sitemap.xml")
check("sitemap.xml loads", r.status_code == 200)
sitemap = r.data
for path in ("/how-it-works", "/preview", "/subscribe", "/signup",
             "/login"):
    check("sitemap lists %s" % path, path.encode() in sitemap)
for path in ("/search", "/browse", "/invite", "/admin", "/situations",
             "/subscription", "/saved"):
    check("sitemap leaves out %s" % path, path.encode() not in sitemap)

# ---------------------------------------------------------------------------
# The Google ownership file still answers
# ---------------------------------------------------------------------------

r = client.get("/googled9f5c351498206b7.html")
check("google verification file answers", r.status_code == 200
      and b"google-site-verification: googled9f5c351498206b7.html" in r.data)

# ---------------------------------------------------------------------------
# The home page says what the site is, plainly
# ---------------------------------------------------------------------------

r = client.get("/")
check("home page loads for a signed-out visitor", r.status_code == 200)
check("home title carries the one-search line",
      b"Verified Aid" in r.data
      and b"One site. One search. Help tonight." in r.data)
check("home description carries the plain pitch",
      b"one place for every kind of help" in r.data)
check("home page has the Organization structured data",
      b"application/ld+json" in r.data and b'"Organization"' in r.data
      and b'"WebSite"' in r.data
      and b"https://verifiedaid.org" in r.data)

print("All %d google checks passed." % PASSED)
