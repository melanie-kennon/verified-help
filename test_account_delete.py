"""Tests for account deletion with the members archive
(Melanie, Dec 23, 2026).

Run with: python3 test_account_delete.py

Throwaway database, no seed, nothing reaches the internet. The
rules under test, in Melanie's words: she needs a way to delete
accounts that are no longer needed, and a spreadsheet that is
always kept of all members at any time, with dates of service
and all account info, for later use. So: deleting an account
archives its full record first — there is no delete path that
skips the archive — the log-in stops working, and the members
spreadsheet (CSV) holds current and removed members together.
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DB = "/tmp/test_va_acct_delete_%d.db" % os.getpid()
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


def check(name, ok):
    global PASSED
    assert ok, name
    PASSED += 1
    print("ok -", name)


def pros():
    with appmod.app.app_context():
        return appmod.get_db().execute(
            "SELECT * FROM professionals ORDER BY id").fetchall()


def archived():
    with appmod.app.app_context():
        return appmod.get_db().execute(
            "SELECT * FROM archived_members ORDER BY id").fetchall()


def signup(client_obj, name, email, password):
    return client_obj.post("/signup", data={
        "name": name, "organization": "County Services",
        "work_email": email, "role": "Social worker",
        "password": password})


# --- two members sign up; one stays, one will be deleted ------------------
stay = appmod.app.test_client()
gone = appmod.app.test_client()
signup(stay, "Stay Person", "stay@test.gov", "stay-test-password")
signup(gone, "Go Person", "gone@test.gov", "gone-test-password")
signup(client, "Wait Person", "wait@test.gov", "wait-test-password")
with appmod.app.app_context():
    db = appmod.get_db()
    db.execute("UPDATE professionals SET approved = 1, paid = 1,"
               " paid_through = '2027-03-31'"
               " WHERE work_email IN ('stay@test.gov', 'gone@test.gov')")
    db.commit()
stay_created = [p for p in pros()
                if p["work_email"] == "stay@test.gov"][0]["created_at"]
gone_row = [p for p in pros() if p["work_email"] == "gone@test.gov"][0]
gone_id = gone_row["id"]
gone_created = gone_row["created_at"]
wait_id = [p for p in pros() if p["work_email"] == "wait@test.gov"][0]["id"]
check("three accounts to start, archive empty",
      len(pros()) == 3 and not archived())

gone.post("/login", data={"work_email": "gone@test.gov",
                          "password": "gone-test-password"})
check("member can log in before deletion",
      gone.get("/reviews").status_code == 200)

# --- the new pages are the owner's only ------------------------------------
for url in ("/admin/archived-members", "/admin/members.csv",
            "/admin/professional/%d/delete" % gone_id):
    r = anon.get(url)
    check("logged out is kept out of %s" % url,
          r.status_code == 302 and "/admin/login" in r.headers["Location"])
r = anon.post("/admin/professional/%d/delete" % gone_id)
check("logged out cannot delete an account",
      r.status_code == 302 and len(pros()) == 3 and not archived())

# --- the owner deletes: ask once, naming the account -----------------------
admin = appmod.app.test_client()
admin.post("/admin/login", data={"password": "owner-test-password"})
body = admin.get("/admin").get_data(as_text=True)
check("admin home links the spreadsheet and the archive",
      'href="/admin/members.csv"' in body
      and 'href="/admin/archived-members"' in body)
check("approved rows carry a delete control naming the page",
      'href="/admin/professional/%d/delete"' % gone_id in body)
body = admin.get("/admin/professional/%d/delete" % gone_id) \
    .get_data(as_text=True)
check("the ask-once page names the account",
      "Go Person" in body and "gone@test.gov" in body
      and "Yes, delete this account" in body)

admin.post("/admin/professional/%d/delete" % gone_id)
left = pros()
check("account is gone from professionals",
      len(left) == 2
      and all(p["work_email"] != "gone@test.gov" for p in left))
arch = archived()
check("the full record landed in the archive first",
      len(arch) == 1 and arch[0]["original_id"] == gone_id
      and arch[0]["name"] == "Go Person"
      and arch[0]["organization"] == "County Services"
      and arch[0]["work_email"] == "gone@test.gov"
      and arch[0]["role"] == "Social worker"
      and arch[0]["created_at"] == gone_created
      and arch[0]["approved"] == 1 and arch[0]["paid"] == 1
      and arch[0]["paid_through"] == "2027-03-31"
      and arch[0]["archived_at"])
check("the archive holds no password hash",
      "password_hash" not in arch[0].keys())

# --- the deleted log-in stops working --------------------------------------
gone2 = appmod.app.test_client()
gone2.post("/login", data={"work_email": "gone@test.gov",
                           "password": "gone-test-password"})
check("deleted account can no longer log in",
      gone2.get("/reviews").status_code == 302)
stay.post("/login", data={"work_email": "stay@test.gov",
                          "password": "stay-test-password"})
check("the member who stayed can still log in",
      stay.get("/reviews").status_code == 200)

# --- the archived view shows the removed member ----------------------------
body = admin.get("/admin/archived-members").get_data(as_text=True)
check("archived view shows the removed member and removal date",
      "Go Person" in body and "gone@test.gov" in body
      and arch[0]["archived_at"][:10] in body
      and "2027-03-31" in body)

# --- the spreadsheet: every member ever, dates of service ------------------
r = admin.get("/admin/members.csv")
check("spreadsheet downloads as a CSV file",
      r.status_code == 200 and "text/csv" in r.headers["Content-Type"]
      and "verified-aid-members.csv"
      in r.headers.get("Content-Disposition", ""))
table = list(csv.reader(io.StringIO(r.get_data(as_text=True))))
check("spreadsheet header names the service dates",
      table[0] == ["Name", "Organization", "Work email", "Role",
                   "Signed up", "Approved", "Paid", "Paid through",
                   "Status", "Removed on"])
by_email = {row[2]: row for row in table[1:]}
check("spreadsheet holds every member ever, one row each",
      len(table) == 1 + 3 and set(by_email) == {
          "stay@test.gov", "gone@test.gov", "wait@test.gov"})
check("current member reads Current with her paid-through date",
      by_email["stay@test.gov"][8] == "Current"
      and by_email["stay@test.gov"][9] == ""
      and by_email["stay@test.gov"][7] == "2027-03-31"
      and by_email["stay@test.gov"][4] == stay_created[:10])
check("removed member reads Removed with the removal date",
      by_email["gone@test.gov"][8] == "Removed"
      and by_email["gone@test.gov"][9] == arch[0]["archived_at"][:10]
      and by_email["gone@test.gov"][7] == "2027-03-31")

# --- rejecting a waiting request archives it too ----------------------------
admin.post("/admin/professional/%d/reject" % wait_id)
check("reject removes the waiting account",
      all(p["work_email"] != "wait@test.gov" for p in pros()))
arch = archived()
check("reject archived the record too — no path skips the archive",
      len(arch) == 2
      and any(a["work_email"] == "wait@test.gov" and a["approved"] == 0
              for a in arch))
body = admin.get("/admin/members.csv").get_data(as_text=True)
check("spreadsheet still holds every member ever after the reject",
      "wait@test.gov" in body and "stay@test.gov" in body
      and "gone@test.gov" in body)

# --- deleting what is not there changes nothing -----------------------------
admin.post("/admin/professional/99999/delete")
check("deleting a missing account archives nothing",
      len(archived()) == 2 and len(pros()) == 1)

# --- the audit log holds ids only -------------------------------------------
with appmod.app.app_context():
    actions = [tuple(r) for r in appmod.get_db().execute(
        "SELECT action, detail FROM admin_actions").fetchall()]
check("audit log holds the delete by id, never account info",
      any(a[0] == "account deleted and archived"
          and a[1] == str(gone_id) for a in actions)
      and not any("gone@test.gov" in str(a) or "Go Person" in str(a)
                  for a in actions))

print("\n%d checks passed" % PASSED)
