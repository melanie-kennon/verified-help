"""Tests for the complete Spanish build (Dec 19, 2026).

Run: python3 -m unittest test_spanish -v

The Spanish site is a parallel content layer, not a machine
translation: spanish_ui.UI_ES holds every static template
string, spanish_data + data/*_es.json hold the playbooks,
situations, help types, and the Dec 19 pages, and the search
parser understands Spanish need words.  These tests pin the
completeness rules Melanie set:

* every static template string has a Spanish entry (a new
  English string fails this suite until it is translated);
* every playbook / situation / Dec-19 structure is exactly
  parallel to its English source;
* Spanish sentences find the same listings as English ones;
* the toggle persists, English stays fully intact, and DV
  street addresses are never shown in either language.
"""

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import claim_it as cimod
import deadlines as dlmod
import funding_watch as fwmod
import help_types as htmod
import nationwide as nwmod
import official_forms as ofmod
import rides as ridesmod
import safe_spaces as spmod
import search_quality as sqmod
import situations as sitmod
import smart_search as ssmod

import spanish_data as es
import spanish_ui as ui

HERE = os.path.dirname(os.path.abspath(__file__))


def load_json(name):
    with open(os.path.join(HERE, "data", name),
              encoding="utf-8") as fh:
        return json.load(fh)


PLAYBOOKS_ES = load_json("step_by_step_es.json")
SITUATIONS_ES = load_json("situations_es.json")


# ---------------------------------------------------------------------------
# Data parallelism: nothing half-translated, nothing dropped
# ---------------------------------------------------------------------------

class PlaybookData(unittest.TestCase):
    def test_all_22_playbooks_parallel(self):
        en = ofmod.playbooks()
        self.assertEqual(len(en), 22)
        self.assertEqual(len(PLAYBOOKS_ES), 22)
        self.assertEqual([p["group"] for p in PLAYBOOKS_ES],
                         [p["group"] for p in en])
        for epb, enpb in zip(PLAYBOOKS_ES, en):
            with self.subTest(playbook=enpb["slug"]):
                self.assertTrue(epb["title"].strip())
                self.assertNotEqual(epb["title"], enpb["title"])
                self.assertEqual(len(epb["steps"]),
                                 len(enpb["steps"]))
                for es_step, en_step in zip(epb["steps"],
                                            enpb["steps"]):
                    self.assertTrue(es_step["heading"].strip())
                    self.assertEqual(len(es_step["items"]),
                                     len(en_step["items"]))
                    for item in es_step["items"]:
                        self.assertTrue(item.strip())

    def test_playbook_numbers_and_names_survive(self):
        # Phone numbers, dates, and dollar figures in a playbook
        # must be identical in Spanish -- translation never
        # rewrites a fact.
        num = re.compile(r"\d[\d,./-]*\d|\d")
        for epb, enpb in zip(PLAYBOOKS_ES, ofmod.playbooks()):
            en_text = " ".join(
                [enpb["title"]] +
                [s["heading"] for s in enpb["steps"]] +
                [i for s in enpb["steps"] for i in s["items"]])
            es_text = " ".join(
                [epb["title"]] +
                [s["heading"] for s in epb["steps"]] +
                [i for s in epb["steps"] for i in s["items"]])
            self.assertEqual(sorted(num.findall(en_text)),
                             sorted(num.findall(es_text)),
                             enpb["slug"])

    def test_no_promise_language(self):
        text = json.dumps(PLAYBOOKS_ES, ensure_ascii=False).lower()
        for promise in ("garantizado", "garantizamos",
                        "usted califica", "será aprobado"):
            self.assertNotIn(promise, text)


class SituationData(unittest.TestCase):
    def test_all_99_situations_parallel(self):
        es_sits = SITUATIONS_ES["situations"]
        self.assertEqual(len(es_sits), 100)
        self.assertEqual(set(es_sits), set(sitmod.SITUATIONS))
        for slug, en in sitmod.SITUATIONS.items():
            with self.subTest(situation=slug):
                s = es_sits[slug]
                for field in ("group", "title", "who", "summary"):
                    self.assertTrue(s[field].strip(), field)
                self.assertEqual(len(s["tonight"]),
                                 len(en["tonight"]))
                self.assertEqual(len(s["tomorrow"]),
                                 len(en["tomorrow"]))
        self.assertEqual(len(SITUATIONS_ES["groups"]), 6)
        self.assertTrue(SITUATIONS_ES["disclaimer"].strip())


class SpanishData(unittest.TestCase):
    def test_help_types_complete(self):
        self.assertEqual(set(es.HELP_TYPES_ES),
                         set(htmod.HELP_TYPES))
        for code, name in es.HELP_TYPES_ES.items():
            self.assertTrue(name.strip(), code)

    def test_forms_parallel(self):
        self.assertEqual(len(es.FORMS_ES), len(ofmod.FORMS))
        for pair in es.FORMS_ES:
            self.assertEqual(len(pair), 2)
            self.assertTrue(pair[0].strip())
            self.assertTrue(pair[1].strip())

    def test_dec19_pages_parallel(self):
        self.assertEqual(len(es.NW_ENTRIES_ES), len(nwmod.ENTRIES))
        self.assertEqual(len(es.NW_STATE_ROUTES_ES),
                         len(nwmod.STATE_ROUTES))
        self.assertEqual(set(es.NW_GROUPS_ES),
                         {g[0] for g in nwmod.groups()})
        self.assertEqual(len(es.SS_ZONES_ES),
                         len(spmod.EXCHANGE_ZONES))
        self.assertEqual(set(es.CI_ITEMS_ES),
                         {i["id"] for i in cimod.ITEMS})
        self.assertEqual(len(es.FW_PROGRAMS_ES),
                         len(fwmod.PROGRAMS))
        self.assertEqual(len(es.FW_POINTS_ES), len(fwmod.POINTS))
        self.assertEqual(len(es.DL_DATED_ES), len(dlmod.DATED))
        self.assertEqual(len(es.DL_RHYTHMS_ES), len(dlmod.RHYTHMS))
        for state in ridesmod.STATES:
            self.assertEqual(
                len(es.RIDES_ES[state]["lines"]),
                len(ridesmod.BLOCKS[state]["lines"]), state)

    def test_dec19_numbers_survive(self):
        # The Safe Place text number changed in 2026; the Spanish
        # page must carry the new one and never the retired one.
        self.assertIn("44357", es.SS_PLACE_ES["text"])
        self.assertNotIn("698377", json.dumps(es.SS_PLACE_ES))
        self.assertEqual(es.FW_DATE_ES, "19 de marzo de 2027")
        by_name = {e["name"]: s for e, s in
                   zip(nwmod.ENTRIES, es.NW_ENTRIES_ES)}
        dv = by_name["National Domestic Violence Hotline"]
        # The entry's phone field itself is data and is never
        # translated; the Spanish extra must keep the text
        # number and TTY exactly.
        self.assertIn("88788", dv["extra"])
        self.assertIn("1-800-787-3224", dv["extra"])


# ---------------------------------------------------------------------------
# Template completeness: every static string has a translation
# ---------------------------------------------------------------------------

JINJA_RE = re.compile(r"{{.*?}}|{%.*?%}|{#.*?#}", re.S)
ATTRS = {"placeholder", "title", "aria-label", "alt"}
# The one bilingual notice in base.html is bilingual on purpose:
# Spanish first, then the same sentence in English in a lang="en"
# span.  It is the scope statement, not an untranslated string.
NOTICE = {
    "El contenido del sitio está en español. Los datos de cada "
    "servicio — nombres, direcciones y lo que publican las "
    "organizaciones — quedan exactamente como se publicaron.",
    "Site content is in Spanish; listing data — names, addresses, "
    "and what organizations publish — stays exactly as published.",
}


def template_strings(path):
    """Static text pieces and translatable attribute values of
    one template, split the same way the build wrapped them:
    Jinja constructs are boundaries, script/style bodies are
    code, and t() arguments live inside Jinja constructs."""
    src = open(path, encoding="utf-8").read()
    toks = []
    pos = 0
    for m in JINJA_RE.finditer(src):
        if m.start() > pos:
            toks.append(("s", src[pos:m.start()]))
        toks.append(("j", m.group(0)))
        pos = m.end()
    if pos < len(src):
        toks.append(("s", src[pos:]))
    flat = []
    for typ, val in toks:
        if typ == "j":
            flat.append((typ, val))
        else:
            flat.extend(("c", ch) for ch in val)
    texts, attrs = [], []

    def flush(parts):
        buf = ""
        for typ, val in parts:
            if typ == "c":
                buf += val
            else:
                nv = " ".join(buf.split())
                buf = ""
                if re.search(r"[A-Za-z]", nv):
                    texts.append(nv)
        nv = " ".join(buf.split())
        if re.search(r"[A-Za-z]", nv):
            texts.append(nv)

    def process_tag(parts):
        rec, ph = "", []
        for typ, val in parts:
            if typ == "j":
                rec += "\x00%d\x00" % len(ph)
                ph.append(val)
            else:
                rec += val
        for am in re.finditer(
                r'([:\w-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')', rec, re.S):
            if am.group(1).lower() not in ATTRS:
                continue
            val = am.group(3) if am.group(3) is not None \
                else am.group(4)
            for chunk in re.split(r"\x00\d+\x00", val):
                nv = " ".join(chunk.split())
                if re.search(r"[A-Za-z]", nv):
                    attrs.append(nv)
        m = re.match(r"<\s*(/?)\s*([A-Za-z][\w:-]*)", rec)
        return (m.group(2).lower() if m else "",
                bool(m and m.group(1)),
                rec.rstrip().endswith("/>"))

    mode, quote, raw = "text", None, None
    text_parts, tag_parts = [], []
    idx = 0
    while idx < len(flat):
        typ, val = flat[idx]
        if mode == "text":
            if typ == "j":
                text_parts.append((typ, val))
                idx += 1
                continue
            if val == "<":
                nxt = flat[idx + 1] if idx + 1 < len(flat) else None
                if nxt and nxt[0] == "c" and (
                        nxt[1].isalpha() or nxt[1] in "/!"):
                    flush(text_parts)
                    text_parts = []
                    mode, quote = "tag", None
                    tag_parts = [("c", "<")]
                    idx += 1
                    continue
            text_parts.append((typ, val))
            idx += 1
            continue
        if mode == "tag":
            tag_parts.append((typ, val))
            if typ == "c":
                if quote:
                    if val == quote:
                        quote = None
                elif val in ("\"", "'"):
                    quote = val
                elif val == ">":
                    name, closing, selfclose = process_tag(tag_parts)
                    tag_parts = []
                    if not closing and not selfclose and name in (
                            "script", "style"):
                        mode, raw = "raw", name
                    else:
                        mode = "text"
            idx += 1
            continue
        # raw script/style body: code, not prose
        if typ == "c" and val == "<":
            target = "</" + raw
            j, ok = idx, True
            for expected in target:
                if j >= len(flat) or flat[j][0] != "c" or \
                        flat[j][1].lower() != expected:
                    ok = False
                    break
                j += 1
            if ok:
                mode, quote = "tag", None
                tag_parts = [("c", c) for c in target]
                idx = j
                continue
        idx += 1
    flush(text_parts)
    return texts, attrs


class TemplateCompleteness(unittest.TestCase):
    def test_no_untranslated_static_strings(self):
        # After the build, a template's static strings live inside
        # t("...") calls.  Anything still sitting raw in a template
        # (outside Jinja) is either the bilingual notice or a bug.
        leftovers = {}
        tdir = os.path.join(HERE, "templates")
        for dp, _dn, fns in os.walk(tdir):
            for fn in fns:
                if not fn.endswith(".html"):
                    continue
                path = os.path.join(dp, fn)
                texts, attrs = template_strings(path)
                bad = [x for x in texts + attrs if x not in NOTICE]
                if bad:
                    leftovers[path] = bad
        self.assertEqual(leftovers, {})

    def test_every_t_argument_has_a_translation(self):
        used = set()
        tdir = os.path.join(HERE, "templates")
        for dp, _dn, fns in os.walk(tdir):
            for fn in fns:
                if not fn.endswith(".html"):
                    continue
                src = open(os.path.join(dp, fn),
                           encoding="utf-8").read()
                for m in re.finditer(
                        r'(?<![A-Za-z])t\("((?:[^"\\]|\\.)*)"\)', src):
                    used.add(m.group(1).replace('\\"', '"')
                             .replace("\\\\", "\\"))
                for m in re.finditer(
                        r"(?<![A-Za-z])t\('((?:[^'\\]|\\.)*)'\)", src):
                    used.add(m.group(1).replace("\\'", "'")
                             .replace("\\\\", "\\"))
        # t() looks in app.SPANISH first, then spanish_ui.UI_ES.
        missing = {u for u in used
                   if u not in ui.UI_ES and u not in appmod.SPANISH}
        self.assertEqual(missing, set())


# ---------------------------------------------------------------------------
# Parser: Spanish sentences understand needs like English ones
# ---------------------------------------------------------------------------

class ParserSpanish(unittest.TestCase):
    PAIRS = [
        ("Necesito comida y un refugio esta noche en Greensboro",
         "I need food and shelter tonight in Greensboro"),
        ("pañales y medicamentos en Eden",
         "diapers and prescriptions in Eden"),
        ("ayuda con la renta y la factura de luz",
         "help with rent and the power bill"),
        ("violencia domestica, necesito un albergue hoy",
         "domestic violence, I need a shelter today"),
    ]

    def test_spanish_matches_english_codes(self):
        for es_text, en_text in self.PAIRS:
            with self.subTest(sentence=es_text):
                es_r = sqmod.expand_query(es_text)
                en_r = sqmod.expand_query(en_text)
                self.assertEqual(es_r["codes"], en_r["codes"])
                self.assertEqual(es_r["intents"], en_r["intents"])

    def test_spanish_place_forms(self):
        r = ssmod.parse_need(
            "comida en el condado de Rockingham", {})
        self.assertIn("Rockingham", str(r))
        r = ssmod.parse_need(
            "refugio esta noche en Greensboro", {})
        self.assertTrue(r["needs"])


# ---------------------------------------------------------------------------
# Routes: the whole professional experience in Spanish
# ---------------------------------------------------------------------------

TEST_DB = "/tmp/test_spanish.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

import app as appmod  # noqa: E402

appmod.DB_PATH = TEST_DB
appmod.app.config["TESTING"] = True
os.environ.pop("ALLOW_DEMO_LOGINS", None)
client = appmod.app.test_client()


def add_resource(**fields):
    with appmod.app.app_context():
        db = appmod.get_db()
        base = {
            "name": "Test Resource", "category": "food",
            "description": "Test description.", "phone": "336-555-0100",
            "website": "", "address": "", "city": "Smartville",
            "county": "Smart", "state": "NC", "zip": "27999",
            "hours": "Mon-Fri 9-5", "verified_on": "2026-12-09",
            "last_checked": "2026-12-09", "status": "verified",
            "source": "test", "is_national": 0, "hide_address": 0,
            "help_types": "",
        }
        base.update(fields)
        cols = ["name", "category", "description", "phone", "website",
                "address", "city", "county", "state", "zip", "hours",
                "verified_on", "last_checked", "status", "source",
                "is_national", "hide_address", "help_types"]
        cur = db.execute(
            "INSERT INTO resources (%s) VALUES (%s)" % (
                ", ".join(cols), ", ".join("?" * len(cols))),
            [base[k] for k in cols])
        db.commit()
        return cur.lastrowid


PANTRY_ID = None


def setUpModule():
    global PANTRY_ID
    PANTRY_ID = add_resource(name="Smartville Community Pantry",
                             category="food",
                             help_types="food_pantry_groceries")
    add_resource(name="Smartville Night Shelter",
                 category="shelter",
                 help_types="emergency_shelter")
    add_resource(name="Smartville Safe House",
                 category="domestic_violence",
                 help_types="domestic_violence",
                 address="123 Secret Lane", hide_address=1,
                 phone="800-555-0119")
    client.post("/signup", data={
        "name": "Spanish Test Worker",
        "organization": "Test County DSS",
        "work_email": "es@testcounty.gov", "role": "Social worker",
        "password": "pro-test-password"}, follow_redirects=True)
    with appmod.app.app_context():
        db = appmod.get_db()
        db.execute("UPDATE professionals SET approved = 1, paid = 1"
                   " WHERE work_email = 'es@testcounty.gov'")
        db.commit()
    r = client.post("/login", data={
        "work_email": "es@testcounty.gov",
        "password": "pro-test-password"}, follow_redirects=True)
    assert b"Find help near you" in r.data, "pro login failed"
    client.get("/language/es")


class SpanishRoutes(unittest.TestCase):
    def test_toggle_persists_and_english_intact(self):
        r = client.get("/")
        self.assertIn("Encuentre ayuda cerca de usted".encode(),
                      r.data)
        self.assertNotIn(b"Find help near you", r.data)
        client.get("/language/en")
        r = client.get("/")
        self.assertIn(b"Find help near you", r.data)
        client.get("/language/es")

    def test_home_and_situations(self):
        r = client.get("/situations")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Huir de la violencia doméstica esta noche"
                      .encode(), r.data)
        r = client.get("/situations/dv-fleeing-tonight")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Huir de la violencia doméstica esta noche"
                      .encode(), r.data)

    def test_every_playbook_renders_in_spanish(self):
        es_by_group = {p["group"]: p for p in PLAYBOOKS_ES}
        for en in ofmod.playbooks():
            with self.subTest(playbook=en["slug"]):
                r = client.get("/forms/" + en["slug"])
                self.assertEqual(r.status_code, 200)
                epb = es_by_group[en["group"]]
                self.assertIn(epb["title"].encode(), r.data)
                if epb["title"] != en["title"]:
                    self.assertNotIn(en["title"].encode(), r.data)
                r = client.get("/forms/" + en["slug"] + "/worksheet")
                self.assertEqual(r.status_code, 200)
                self.assertIn(epb["title"].encode(), r.data)

    def test_dec19_pages(self):
        r = client.get("/nationwide")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Ayuda en todo el país".encode(), r.data)
        self.assertIn(b"1-800-799-7233", r.data)
        r = client.get("/safe-spaces")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"44357", r.data)
        self.assertNotIn(b"698377", r.data)
        r = client.get("/claim-it")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Trump Accounts".encode(), r.data)
        self.assertIn(b"$1,000", r.data)
        r = client.get("/funding-watch")
        self.assertEqual(r.status_code, 200)
        self.assertIn("19 de marzo de 2027".encode(), r.data)
        r = client.get("/deadlines")
        self.assertEqual(r.status_code, 200)
        self.assertIn("19 de marzo de 2027".encode(), r.data)
        for path in ("/modes", "/more", "/benefits", "/on-scene",
                     "/tonight", "/forms"):
            r = client.get(path)
            self.assertEqual(r.status_code, 200, path)
        # The Tonight Packet needs picks; with one listing id it
        # renders the printable packet in Spanish.
        r = client.get("/packet?ids=%d" % PANTRY_ID)
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Smartville Community Pantry", r.data)

    def test_smart_search_spanish_sentence(self):
        r = client.get("/smart?need=Necesito+comida+y+un+refugio"
                       "+esta+noche+en+Smartville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Smartville Community Pantry", r.data)
        self.assertIn(b"Smartville Night Shelter", r.data)
        self.assertIn("Despensa de alimentos".encode(), r.data)

    def test_smart_search_dv_address_never_shown(self):
        r = client.get("/smart?need=violencia+domestica+en+Smartville")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Smartville Safe House", r.data)
        self.assertNotIn(b"123 Secret Lane", r.data)

    def test_logged_out_gate_still_holds(self):
        anon = appmod.app.test_client()
        r = anon.get("/nationwide")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])


if __name__ == "__main__":
    unittest.main()
