"""Official NC/VA/federal forms + plain step-by-step playbooks.

Checked Dec 16, 2026 on official state, court, and federal sites
only. The Medicaid work-rules guide (group 21) was added Dec 19,
2026, checked on the CMS interim-final-rule fact sheet (CMS-2454-
IFC, June 1, 2026), the NC DHHS work and community engagement
page and Nov 25, 2026 grace-period release, and the Virginia
DMAS H.R. 1 provider bulletin and the Governor's November 2026
hold-harmless announcement. The Virginia dates in the work-rules
guide and the deadline calendar were re-checked Dec 30, 2026 on
the Virginia Department of Social Services announcement of
December 21, 2026: with CMS approval, Virginia delayed the work
rule from January 1 to March 1, 2027, and the hold-harmless
protection still runs through June 30, 2027. North Carolina did
not delay; its January 1, 2027 start and grace period stand as
NC DHHS states them. It states only what those official
pages state; where a state has not announced a detail, the guide
says to ask DSS. The Medicaid renewals guide (group 22) was
added Dec 19, 2026, checked on CMS State Medicaid Director
letter SMD 26-001 (March 6, 2026, sections 71107 and 71112 of
Public Law 119-21) and the NC DHHS "NC Medicaid is Changing"
flyer for adults 19-64 (12/2026): six-month renewals for
expansion adults from January 1, 2027, shorter back-coverage,
and the plain warning that the states' work-rule grace period
through June 30, 2027 does not excuse a missed renewal. Verified Aid links OUT to the official site; it never hosts
or rebuilds a copy of an official form, never promises a bed,
money, or eligibility, and never stores client information.
Where no statewide public form was shown on the official page
checked, the record says so plainly and the blank worksheet is
the tool instead. No domestic-violence shelter address is here.
"""

import copy
import json
import os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

SLUGS = {
    1: "no-food-snap", 2: "no-insurance-medicaid",
    3: "power-heat-water-cut-off", 4: "nowhere-to-sleep-tonight",
    5: "evicted-today", 6: "domestic-violence",
    7: "cps-aps-worry", 8: "mental-health-crisis",
    9: "detox-treatment-now", 10: "veteran-crisis",
    11: "no-id-documents", 12: "no-income-benefits",
    13: "homeless-school-child", 14: "jail-release-reentry",
    15: "fire-flood-storm", 16: "death-no-burial-money",
    17: "baby-pregnant-wic-childcare", 18: "no-ride-transport",
    19: "no-phone-lifeline", 20: "hospital-discharge-no-home",
    21: "medicaid-work-rules", 22: "medicaid-renewals",
}

# Which playbooks each official-forms area belongs under. A form
# may help in more than one group; it is still one official link.
AREA_GROUPS = {
    "food-snap": [1], "medicaid": [2, 20, 21, 22],
    "authorized-rep": [2],
    "energy": [3], "housing-ce": [4, 20], "eviction-legal": [5],
    "protective-order": [6], "victim-compensation": [6],
    "address-confidentiality": [6], "cps": [7], "aps": [7],
    "guardianship": [7], "commitment": [8, 9],
    "consent-roi": [8, 9, 20], "veterans": [10],
    "id-documents": [11], "cash": [12], "disability-ssi": [12],
    "unemployment": [12], "appeal": [12],
    "child-support": [12, 17], "school-mckinney": [13],
    "reentry": [14], "disaster": [15], "burial": [16],
    "wic": [17], "childcare": [17], "transport": [18, 20],
    "lifeline": [19], "employment": [12, 14],
    "long-term-care": [2, 20],
}

HOW_LABELS = {"both": "Online or paper", "online": "Online",
              "paper": "Paper", "phone": "By phone",
              "in-person": "In person"}

DISCLAIMER = (
    "Agency policy and the official form come first. Verified Aid "
    "links to the official NC, Virginia, or federal site and never "
    "hosts a copy. Nothing here promises a bed, money, or "
    "eligibility, and no client information is stored. Never write "
    "a domestic-violence shelter address on paper.")


def _load(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as fh:
        return json.load(fh)


FORMS = _load("official_forms.json")
PLAYBOOKS = []
for _p in _load("step_by_step.json"):
    _p = dict(_p)
    _p["slug"] = SLUGS[_p["group"]]
    for _s in _p["steps"]:
        _s["items"] = [i.replace(
            " [official form link from forms index]", "")
            .replace("[official form link from forms index]",
                     "The official links are listed under this guide.")
            for i in _s["items"]]
    PLAYBOOKS.append(_p)
PLAYBOOKS.sort(key=lambda p: p["group"])
_BY_SLUG = {p["slug"]: p for p in PLAYBOOKS}


def playbooks():
    return copy.deepcopy(PLAYBOOKS)


def playbook_by_slug(slug):
    p = _BY_SLUG.get(slug)
    return copy.deepcopy(p) if p else None


def _form(f):
    f = copy.deepcopy(f)
    f["how"] = HOW_LABELS.get(f.get("online_or_paper"), "")
    return f


def forms_for_playbook(slug):
    p = _BY_SLUG.get(slug)
    if p is None:
        return []
    return [_form(f) for f in FORMS
            if p["group"] in AREA_GROUPS.get(f["area"], [])]


def forms_for_situation(slug):
    return [_form(f) for f in FORMS if slug in f["situations"]]


def playbooks_for_situation(slug):
    return [copy.deepcopy(p) for p in PLAYBOOKS
            if slug in p["situations"]]


def playbooks_for_job(slug):
    return [copy.deepcopy(p) for p in PLAYBOOKS
            if slug in p["professions"]]


def counts():
    return {"records": len(FORMS),
            "official": sum(1 for f in FORMS
                            if f["official_form_exists"]),
            "gaps": sum(1 for f in FORMS
                        if not f["official_form_exists"]),
            "playbooks": len(PLAYBOOKS)}
