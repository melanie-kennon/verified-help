"""Tests for Questions others asked (Melanie, Dec 10, 2026).

Run with: python3 test_questions.py

Throwaway database, no seed, nothing reaches the internet. The
rules under test: paid gate, no asker identity stored anywhere,
nothing auto-published, Melanie cleans and answers in Admin, and
the published answer lives inside Situations under its situation.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = "/tmp/test_va_questions_%d.db" % os.getpid()
for _s in ("", "-wal", "-shm"):
    if os.path.exists(DB + _s):
        os.remove(DB + _s)
import app as appmod  # noqa: E402

appmod.DB_PATH = DB
appmod.app.config["TESTING"] = True
appmod.seedmod.load_seed = lambda db=None, seed_path=None: (0, 0)
os.environ["ADMIN_PASSWORD"] = "owner-test-password"
client = appmod.app.test_client()
PASSED = 0


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def rows():
    with appmod.app.app_context():
        return appmod.get_db().execute(
            "SELECT * FROM community_questions ORDER BY id").fetchall()


# --- the gate -------------------------------------------------------------
for path in ("/questions", "/situations"):
    r = client.get(path)
    check("logged out cannot see %s" % path, r.status_code == 302)
r = client.post("/questions/ask", data={"question": "Can a pet stay?",
                                        "step": "send"})
check("logged out cannot ask", r.status_code == 302 and not rows())
check("admin queue needs the owner",
      client.get("/admin/questions").status_code == 302)

client.post("/signup", data={"name": "Pro Person", "organization": "County",
                             "work_email": "pro@test.gov", "role": "Deputy",
                             "password": "pro-test-password"})
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})
check("unapproved cannot see questions",
      client.get("/questions").status_code == 302)
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved=1")
    db.commit()
client.post("/login", data={"work_email": "pro@test.gov",
                            "password": "pro-test-password"})
r = client.get("/questions")
check("approved but unpaid sees no questions",
      r.status_code == 302 and "/subscription" in r.headers["Location"])
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET paid=1")
    db.commit()

body = client.get("/questions").get_data(as_text=True)
check("honest empty state, no fake questions",
      "No questions have been answered here yet" in body
      and "nothing here is made up" in body)
check("ask box warns plainly",
      "No names, no client details, no addresses" in body)

# --- check first, store nothing until the explicit send -------------------
r = client.post("/questions/ask", data={
    "question": "Can they bring their pet with them to the shelter?",
    "county": "Rockingham", "state": "NC"})
body = r.get_data(as_text=True)
check("check step stores nothing", not rows())
check("help right now: situation plans and searches",
      "Situation plans" in body and "person-with-dog" in body
      and "Search the real listings" in body
      and "never guess" in body)
check("question never in the web address",
      "pet" not in (r.headers.get("Location") or ""))

r = client.post("/questions/ask", data={
    "step": "send",
    "question": "Can they bring their pet with them to the shelter?",
    "situation": "person-with-dog", "county": "Rockingham", "state": "NC"})
check("sent, not posted", "not posted yet" in r.get_data(as_text=True))
saved = rows()
check("one pending row", len(saved) == 1 and saved[0]["status"] == "pending")
with appmod.app.app_context():
    cols = [c[1] for c in appmod.get_db().execute(
        "PRAGMA table_info(community_questions)").fetchall()]
check("no identity column exists",
      not any(w in c for c in cols
              for w in ("name", "email", "professional", "user", "asker")))
check("no identity in the row",
      "Pro Person" not in str(tuple(saved[0]))
      and "pro@test.gov" not in str(tuple(saved[0])))
for path in ("/questions", "/situations",
             "/situations/person-with-dog"):
    check("pending invisible on %s" % path,
          "pet with them to the shelter" not in client.get(path).get_data(as_text=True))

# --- limits ---------------------------------------------------------------
client.post("/questions/ask", data={"step": "send", "question": "x" * 501})
client.post("/questions/ask", data={"step": "send", "question": "hi"})
client.post("/questions/ask", data={"step": "send",
                                    "question": "A real question here?",
                                    "state": "ZZ"})
check("too long, too short, bad state refused", len(rows()) == 1)
client.post("/questions/ask", data={
    "step": "send", "question": "<script>alert(1)</script> zzzz?",
    "situation": "not-a-situation"})
check("bad situation dropped, row pending",
      len(rows()) == 2 and rows()[1]["situation"] == "")

# --- admin cleans, answers, publishes -------------------------------------
admin = appmod.app.test_client()
admin.post("/admin/login", data={"password": "owner-test-password"})
body = admin.get("/admin").get_data(as_text=True)
check("admin shows waiting count", "2 waiting for you" in body)
body = admin.get("/admin/questions").get_data(as_text=True)
check("queue shows question, no asker, safety rules",
      "bring their pet" in body and "Pro Person" not in body
      and "pro@test.gov" not in body
      and "never a domestic violence shelter address" in body
      and "call to confirm" in body)
check("sent words are escaped", "<script>alert(1)</script>" not in body)

qid = rows()[0]["id"]
admin.post("/admin/questions/%d/publish" % qid, data={
    "question": "Can a person bring their pet to a shelter?",
    "answer": ""})
check("no answer, no publish", rows()[0]["status"] == "pending")
admin.post("/admin/questions/%d/publish" % qid, data={
    "question": "Can a person bring their pet to a shelter?",
    "answer": "It depends on the shelter. Check the listing, then "
              "call to confirm before you go.",
    "situation": "person-with-dog", "category": "shelter",
    "county": "Rockingham", "state": "NC"})
row = rows()[0]
check("cleaned words replace the sent words",
      row["status"] == "published"
      and row["question"] == "Can a person bring their pet to a shelter?"
      and row["published_at"])

body = client.get("/situations/person-with-dog").get_data(as_text=True)
check("published inside its situation, ask box there",
      "Questions others asked" in body
      and "Can a person bring their pet" in body
      and "call to confirm" in body and "Ask a question" in body)
body = client.get("/situations").get_data(as_text=True)
check("grouped on the situations page",
      "Questions others asked (1)" in body and 'id="ask-question"' in body)
check("searchable",
      "Can a person bring" in client.get(
          "/questions?q=pet+shelter").get_data(as_text=True)
      and "Can a person bring" not in client.get(
          "/questions?q=insulin").get_data(as_text=True))
check("category filter",
      "Can a person bring" in client.get(
          "/questions?category=shelter").get_data(as_text=True)
      and "Can a person bring" not in client.get(
          "/questions?category=legal_aid").get_data(as_text=True))
check("tonight links to it",
      "Questions others asked" in client.get("/tonight").get_data(as_text=True))

# A similar new question sees the published answer before sending.
body = client.post("/questions/ask", data={
    "question": "Can someone take a pet into the shelter tonight?"}
    ).get_data(as_text=True)
check("similar published answer shown first",
      "Can a person bring their pet" in body and len(rows()) == 2)

# --- admin adds her own, reject deletes -----------------------------------
admin.post("/admin/questions/add", data={
    "question": "What if they have no ID at all?",
    "answer": "Call first and ask what happens if the person has nothing.",
    "situation": "no-id-documents", "category": "other"})
check("admin can add one herself",
      any(r["question"].startswith("What if they have no ID")
          and r["status"] == "published" for r in rows()))
bad = [r for r in rows() if "script" in r["question"]][0]
admin.post("/admin/questions/%d/reject" % bad["id"])
check("reject deletes the words",
      not any("script" in r["question"] for r in rows()))
with appmod.app.app_context():
    actions = [tuple(r) for r in appmod.get_db().execute(
        "SELECT action, detail FROM admin_actions").fetchall()]
check("audit log holds ids, never question words",
      actions and not any("pet" in str(a) for a in actions))

print("\n%d checks passed" % PASSED)
