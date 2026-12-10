#!/usr/bin/env python3
"""Apply a researched data patch to seed_resources.json, safely.

Patch shape (the contract the NC + VA data agents are using):

    {
      "updates": [
        {"match": {"name": "...", "phone": "...",
                   "county": "...", "state": "NC"},
         "fields": {"hours": "Mon-Fri 9:00 AM-5:00 PM",
                    "answers_24_7": "yes",
                    "barriers": {"no_id_needed": "yes"},
                    "referral_accepts": ["police", "ems"]},
         "source_url": "https://..."}
      ],
      "new_listings": [ {a full seed row}, ... ]
    }

Rules, all enforced here:

- Dry run by default. Nothing is written without --apply.
- An update must match exactly one seed row on name + phone +
  county + state (exact strings after stripping). Zero or several
  matches are reported and skipped, never guessed.
- Only known fields may be updated. In-depth fields are validated
  with indepth.py (barriers keeps only real keys with yes/no,
  referral_accepts only real codes); barriers merge key by key so
  a patch never blanks a known answer by omitting it.
- A domestic violence row can never gain an address through a
  patch, and a new domestic violence listing with an address has
  it stripped and reported.
- A new listing that already exists (name + phone + county) is
  reported and skipped. A new listing needs name, category, and
  a phone or website.
- source_url is appended to the row's source when it is not
  already there, so the trust record keeps where this came from.

Usage:
    python3 tools/apply_data_patch.py patch.json [more.json ...]
    python3 tools/apply_data_patch.py --apply patch.json
    python3 tools/apply_data_patch.py --seed other.json patch.json

Exit code 0 when everything applied cleanly, 1 when anything was
unmatched or refused (the report says what), 2 on a bad file.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

import indepth as idmod  # noqa: E402
from config import CATEGORIES  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SEED = os.path.join(BASE_DIR, "seed_resources.json")

UPDATABLE = {
    "description", "phone", "website", "address", "city", "zip",
    "hours", "verified_on", "last_checked", "source", "audience",
    "service_zips", "help_types", "eligibility", "what_to_bring",
    "intake_how", "intake_hours", "cost", "waitlist", "languages",
    "accessibility", "hide_address",
} | set(idmod.INDEPTH_FIELDS)


def _key(row):
    return tuple(str(row.get(f) or "").strip()
                 for f in ("name", "phone", "county", "state"))


def apply_patch(seed, patch):
    """(report lines, problems). Mutates `seed` in memory only."""
    report, problems = [], 0
    index = {}
    for row in seed:
        index.setdefault(_key(row), []).append(row)
    for update in patch.get("updates") or []:
        match = update.get("match") or {}
        key = tuple(str(match.get(f) or "").strip()
                    for f in ("name", "phone", "county", "state"))
        rows = index.get(key) or []
        if len(rows) != 1:
            problems += 1
            report.append("UNMATCHED (%d rows): %s"
                          % (len(rows), " | ".join(key)))
            continue
        row = rows[0]
        changed = []
        for name, value in (update.get("fields") or {}).items():
            if name not in UPDATABLE:
                problems += 1
                report.append("REFUSED field %r for %s"
                              % (name, row.get("name")))
                continue
            if name == "address" \
                    and row.get("category") == "domestic_violence":
                problems += 1
                report.append("REFUSED domestic violence address "
                              "for %s" % row.get("name"))
                continue
            if name == "barriers":
                merged = idmod.clean_barriers(row.get("barriers"))
                merged.update(idmod.clean_barriers(value))
                value = merged
            elif name == "referral_accepts":
                value = idmod.clean_referral_accepts(value)
            elif name in idmod.INDEPTH_FIELDS:
                value = idmod.normalize_field(name, value)
            if row.get(name) != value:
                row[name] = value
                changed.append(name)
        source_url = str(update.get("source_url") or "").strip()
        if source_url and source_url not in str(row.get("source") or ""):
            row["source"] = ((str(row.get("source") or "").strip()
                              + " " + source_url).strip())
            changed.append("source")
        report.append("UPDATE %s (%s, %s): %s"
                      % (row.get("name"), row.get("county"),
                         row.get("state"),
                         ", ".join(changed) or "no change"))
    existing = {(str(r.get("name") or "").strip(),
                 str(r.get("phone") or "").strip(),
                 str(r.get("county") or "").strip()) for r in seed}
    for listing in patch.get("new_listings") or []:
        name = str(listing.get("name") or "").strip()
        if not name or listing.get("category") not in CATEGORIES \
                or not (listing.get("phone") or listing.get("website")):
            problems += 1
            report.append("REFUSED new listing %r: needs a name, a "
                          "real category, and a phone or website"
                          % name)
            continue
        key = (name, str(listing.get("phone") or "").strip(),
               str(listing.get("county") or "").strip())
        if key in existing:
            problems += 1
            report.append("DUPLICATE new listing skipped: %s (%s)"
                          % (name, key[2]))
            continue
        row = dict(listing)
        if row.get("category") == "domestic_violence" \
                and (row.get("address") or "").strip():
            row["address"] = ""
            row["hide_address"] = 1
            report.append("STRIPPED domestic violence address: %s"
                          % name)
        for name_field in idmod.INDEPTH_FIELDS:
            if name_field in row:
                if name_field == "barriers":
                    row[name_field] = idmod.clean_barriers(
                        row[name_field])
                elif name_field == "referral_accepts":
                    row[name_field] = idmod.clean_referral_accepts(
                        row[name_field])
                else:
                    row[name_field] = idmod.normalize_field(
                        name_field, row[name_field])
        seed.append(row)
        existing.add(key)
        report.append("NEW %s (%s, %s)"
                      % (name, row.get("county"), row.get("state")))
    return report, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patches", nargs="+")
    parser.add_argument("--apply", action="store_true",
                        help="write the seed (default: dry run)")
    parser.add_argument("--seed", default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    try:
        with open(args.seed) as f:
            seed = json.load(f)
        patches = []
        for path in args.patches:
            with open(path) as f:
                patches.append((path, json.load(f)))
    except (OSError, ValueError) as exc:
        print("Bad file: %s" % exc)
        return 2
    problems = 0
    for path, patch in patches:
        print("== %s" % path)
        lines, found = apply_patch(seed, patch)
        problems += found
        for line in lines:
            print(" ", line)
    print("%d listings, %d problem(s). %s"
          % (len(seed), problems,
             "Writing." if args.apply else "Dry run — nothing written."))
    if args.apply:
        tmp = args.seed + ".tmp"
        with open(tmp, "w") as f:
            json.dump(seed, f, indent=1, sort_keys=True,
                      ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, args.seed)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
