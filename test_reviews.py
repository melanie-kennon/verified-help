"""Tests for Reviews (Melanie, Dec 23, 2026).

Run with: python3 test_reviews.py

Throwaway database, no seed, nothing reaches the internet. The
rules under test, the same as Stars, Strings & Cards: a
professional with full access can leave a review, it shows
nowhere until Melanie approves it by hand in Admin, approved
reviews show on the landing page for people who have not signed
up yet and on the Reviews tab for professionals, and deleting
a review takes it off for good. No fake reviews, ever: with
none approved, no reviews section shows at all.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = "/tmp/test_va_reviews_%d.db" % os.getpid()
for _s in ("", "-wal", "-shm"):
    if os.path.exists(DB + _s):
        os.remove(DB + _s)
import app as appmod  # noqa: E402

appmod.DB_PATH = DB
appmod.app.config["TESTING"] = True
appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
client = appmod.app.test_client()
anon = appmod.app.test_client()
PASSED = 0

REVIEW_WORDS = "Found a warming station bed for a man in one search."


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def rows():
    with appmod.app.app_context():
        return appmod.get_db().execute(
            "SELECT * FROM reviews ORDER BY id").fetchall()


# --- the gate -------------------------------------------------------------
r = anon.get("/reviews")
check("logged out cannot see the reviews tab",
      r.status_code == 302 and "/login" in r.headers["Location"])
r = anon.post("/reviews/leave", data={
    "name": "Sneaky", "rating": "5", "review": REVIEW_WORDS})
check("logged out cannot leave a review",
      r.status_code == 302 and not rows())
check("admin queue needs the owner",
      anon.get("/admin/reviews").status_code == 302)
body = anon.get("/").get_data(as_text=True)
check("no reviews section on the landing page yet",
      "What professionals say" not in body
      and REVIEW_WORDS not in body)

client.post("/signup", data={"name": "Pro Person", "organization": "County",
                             "work_email": "pro@test.gov", "role": "Deputy",
                             "password": "pro-test-password"})
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})
r = client.post("/reviews/leave", data={
    "name": "Pro Person", "rating": "5", "review": REVIEW_WORDS})
check("unapproved cannot leave a review",
      r.status_code == 302 and not rows())
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved=1")
    db.commit()
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})
r = client.post("/reviews/leave", data={
    "name": "Pro Person", "rating": "5", "review": REVIEW_WORDS})
check("approved but unpaid cannot leave a review",
      r.status_code == 302 and "/subscription" in r.headers["Location"]
      and not rows())
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET paid=1")
    db.commit()

# --- the tab: honest empty state, prefilled form, nav tab -----------------
body = client.get("/reviews").get_data(as_text=True)
check("honest empty state, no fake reviews",
      "No reviews yet" in body and "nothing here is made up" in body)
check("form is prefilled from the account",
      'value="Pro Person"' in body and 'value="County"' in body
      and 'value="Deputy"' in body)
check("reviews tab is in the signed-in nav",
      'href="/reviews"' in client.get("/").get_data(as_text=True))

# --- sending a review: saved as waiting, shows nowhere --------------------
r = client.post("/reviews/leave", data={
    "name": "Pro Person", "organization": "County", "role": "Deputy",
    "rating": "5", "review": REVIEW_WORDS}, follow_redirects=True)
check("thank-you says it waits for approval",
      "shows on the site after Melanie reads it" in r.get_data(as_text=True))
saved = rows()
check("one waiting row, not approved",
      len(saved) == 1 and saved[0]["approved"] == 0
      and saved[0]["rating"] == 5 and saved[0]["review"] == REVIEW_WORDS
      and saved[0]["name"] == "Pro Person")
check("waiting review is not on the reviews tab",
      REVIEW_WORDS not in client.get("/reviews").get_data(as_text=True))
check("waiting review is not on the landing page",
      REVIEW_WORDS not in anon.get("/").get_data(as_text=True)
      and "What professionals say" not in anon.get("/").get_data(as_text=True))

# --- bad sends are refused -------------------------------------------------
for bad in ({"name": "Pro Person", "rating": "0", "review": REVIEW_WORDS},
            {"name": "Pro Person", "rating": "6", "review": REVIEW_WORDS},
            {"name": "Pro Person", "rating": "x", "review": REVIEW_WORDS},
            {"name": "Pro Person", "rating": "5", "review": ""},
            {"name": "Pro Person", "rating": "5", "review": "x" * 1001}):
    client.post("/reviews/leave", data=bad)
check("bad rating, empty, and too-long reviews refused", len(rows()) == 1)

# --- admin reads, approves -------------------------------------------------
admin = appmod.app.test_client()
admin.post("/admin/login", data={"password": "owner-test-password"})
body = admin.get("/admin").get_data(as_text=True)
check("admin home shows the waiting count",
      "Reviews" in body and "1 waiting for you" in body)
body = admin.get("/admin/reviews").get_data(as_text=True)
check("queue shows the review and who sent it",
      REVIEW_WORDS in body and "Pro Person" in body and "County" in body)

rid = rows()[0]["id"]
admin.post("/admin/reviews/%d/approve" % rid)
check("approved in the database", rows()[0]["approved"] == 1)
body = anon.get("/").get_data(as_text=True)
check("approved review shows on the landing page",
      "What professionals say" in body and REVIEW_WORDS in body
      and "Pro Person" in body and "County" in body
      and "&#9733;" in body)
body = client.get("/reviews").get_data(as_text=True)
check("approved review shows on the reviews tab", REVIEW_WORDS in body)

# --- Spanish: the new words are there --------------------------------------
client.get("/language/es")
body = client.get("/reviews").get_data(as_text=True)
check("reviews tab in Spanish",
      "Reseñas" in body and "Deje una reseña" in body)
anon_es = appmod.app.test_client()
anon_es.get("/language/es")
body = anon_es.get("/").get_data(as_text=True)
check("landing reviews in Spanish",
      "Lo que dicen los profesionales" in body and REVIEW_WORDS in body)
client.get("/language/en")

# --- delete takes it off for good ------------------------------------------
admin.post("/admin/reviews/%d/delete" % rid)
check("delete removes the row", not rows())
check("deleted review is off the landing page",
      REVIEW_WORDS not in anon.get("/").get_data(as_text=True)
      and "What professionals say" not in anon.get("/").get_data(as_text=True))
check("deleted review is off the reviews tab",
      REVIEW_WORDS not in client.get("/reviews").get_data(as_text=True))
with appmod.app.app_context():
    actions = [tuple(r) for r in appmod.get_db().execute(
        "SELECT action, detail FROM admin_actions").fetchall()]
check("audit log holds ids, never review words",
      actions and not any("warming station" in str(a) for a in actions))

print("\n%d checks passed" % PASSED)
