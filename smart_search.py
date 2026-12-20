"""Sentence understanding for Verified Aid's smart search.

Pure standard library plus ``search_quality``; no database, no
Flask, no I/O.  This module answers one question: what did the
professional probably mean by this whole sentence?  It is NOT a
chatbot and never invents an answer -- it only picks out the
place, the kinds of help, and the urgency already present in the
words, so ``app.py`` can run the ordinary verified search for
each need.  A listing is admitted by its own verified
``help_types`` tags, exactly as in normal search.

Interface for ``app.py``
------------------------
>>> parsed = parse_need("Food tonight in Greensboro", PLACES)
>>> parsed["needs"], parsed["location"]["name"], parsed["urgent"]
(['food_pantry_groceries'], 'Greensboro', True)

``places`` is the directory's own place vocabulary, built by the
caller from the listings themselves (never guessed):

    [{"name": "Eden", "kind": "city", "county": "Rockingham",
      "state": "NC"},
     {"name": "Rockingham", "kind": "county", "state": "NC"}]

``parse_need(text, places)`` always returns a dict with:

``original``   The sentence as given (stringified, stripped).
``needs``      Help-type codes from ``config.HELP_TYPES``, in the
               order the sentence mentioned them -- except that
               when the sentence is urgent, tonight-critical
               kinds of help (shelter, meals, DV, crisis) are
               moved first, because that is the order a worker
               in a hurry needs them.
``zip``        A 5-digit ZIP found in the sentence, else ``""``.
``state``      A state code when a full state name was written
               ("North Carolina"), else ``""``.
``location``   ``{"name", "kind", "state"}`` for the place named,
               else ``None``.  ``kind`` is ``"county"`` only when
               the sentence said "county"; otherwise ``"place"``
               and the caller resolves city-or-county from the
               data, the same way normal search does.
``intents``    Urgency hints from ``search_quality``.
``urgent``     True when any tonight/right-now intent is present.
``tokens``     Residual words worth matching against a listing's
               name ("Salvation Army"), with the place words and
               need words already removed.
``suggestion`` A "did you mean" sentence when a need word was
               confidently corrected, else ``None``.
``corrections``  ``{typed: corrected}`` for the same purpose.
``place_correction``
               ``(typed, place name)`` when a misspelled place
               was matched to a real directory place, else None.
``phrases``    Recognised help phrases, for "showing: ..." UI.
``understood`` True when anything usable was found (a need, a
               ZIP, a place, or a name word).  When False the
               caller should fall back to the normal keyword
               search rather than show an error.

Safety rules, inherited from ``search_quality`` and kept here:
- "domestic violence shelter" is domestic violence only, never
  general shelter; no bare ambiguous word is guessed.
- Place names are matched only against the directory's own
  places, longest first; a misspelled place is corrected only
  when exactly one real place is close (same first letter, edit
  distance 1, or 2 for names of 7+ letters).
- Nothing here knows or returns an address, and nothing the
  professional types is stored anywhere by this module.
"""

import re

import search_quality as sqmod

__all__ = ["parse_need", "TONIGHT_FIRST", "URGENT_INTENTS"]

# Tonight-critical help, in the order it should surface when a
# sentence says tonight / right now / urgent.  Safety first,
# then a bed, then food.
TONIGHT_FIRST = (
    "domestic_violence", "sexual_assault", "crisis_suicide_help",
    "emergency_shelter", "winter_shelter", "warming_station",
    "street_outreach", "hot_meals",
)

URGENT_INTENTS = frozenset(
    {"tonight", "open_now", "24_7", "same_day", "after_hours"})

# Full state names a professional might write out.  Two-letter
# codes are deliberately not read from a sentence: "in" and "or"
# are words, and a bare "va" is too easy to mistype or misread.
_STATE_NAMES = {
    "north carolina": "NC", "south carolina": "SC",
    "virginia": "VA", "west virginia": "WV",
    "tennessee": "TN", "georgia": "GA",
    # Spanish state names (normalised: accents stripped).
    "carolina del norte": "NC", "carolina del sur": "SC",
    "virginia occidental": "WV",
}


def _norm(text):
    """Normalised word list, the same normalising search uses."""
    return sqmod._normalise(text)


def _place_key(name):
    return " ".join(_norm(name))


def _match_place(words, places):
    """(place, start, size) for the longest directory place named
    in the words, else (None, -1, 0).  A trailing "county" after
    the name marks the match as a county."""
    joined = " " + " ".join(words) + " "
    best = None
    for place in places:
        key = _place_key(place.get("name") or "")
        if not key:
            continue
        needle = " " + key + " "
        start = joined.find(needle)
        if start < 0:
            continue
        size = len(key.split())
        is_county = (place.get("kind") == "county"
                     or joined[start + len(needle):].startswith(
                         "county ")
                     or joined[start + len(needle):].startswith(
                         "condado ")
                     # Spanish puts the marker first: "condado de X"
                     or (start >= 10 and joined[max(0, start - 10):start]
                         .endswith("condado de ")))
        rank = (size, 1 if is_county else 0)
        if best is None or rank > best[0]:
            best = (rank, place, key, is_county)
    if best is None:
        return None, -1, 0
    _rank, place, key, is_county = best
    found = dict(place)
    found["name"] = place.get("name") or ""
    found["kind"] = "county" if is_county else "place"
    return found, key, (len(key.split())
                         + (1 if is_county else 0))


def _fuzzy_place(tokens, places):
    """One unambiguous misspelled place, or None.

    Same caution as search_quality's typo rule: 5+ letters, same
    first letter, edit distance 1 (2 only for 7+ letters), and
    exactly one single-word directory place that close."""
    singles = {}
    for place in places:
        key = _place_key(place.get("name") or "")
        if key and " " not in key:
            singles.setdefault(key, place)
    for token in tokens:
        if len(token) < 5 or not token.isalpha() or token in singles:
            continue
        limit = 2 if len(token) >= 7 else 1
        best, best_d, ties = None, limit + 1, 0
        for key in singles:
            if key[0] != token[0] or abs(len(key) - len(token)) > limit:
                continue
            d = sqmod.edit_distance(token, key)
            if d < best_d:
                best, best_d, ties = key, d, 1
            elif d == best_d:
                ties += 1
        if best is not None and best_d <= limit and ties == 1:
            found = dict(singles[best])
            found["name"] = singles[best].get("name") or ""
            found["kind"] = ("county" if found.get("kind") == "county"
                             else "place")
            return found, (token, found["name"])
    return None, None


def parse_need(text, places=()):
    """Parse one whole sentence.  See the module docstring."""
    original = str(text or "").strip()[:300]
    expanded = sqmod.expand_query(original)
    words = _norm(expanded["original"])

    state = ""
    joined = " " + " ".join(words) + " "
    for name, code in sorted(_STATE_NAMES.items(),
                             key=lambda kv: -len(kv[0])):
        if " " + name + " " in joined:
            state = code
            break

    location, place_correction = None, None
    if places:
        location, _key, _size = _match_place(words, places)
        if location is None:
            location, place_correction = _fuzzy_place(
                expanded["tokens"], places)
    if location is not None and not state:
        state = (location.get("state") or "").strip().upper()

    needs = list(expanded["codes"])
    intents = list(expanded["intents"])
    urgent = bool(set(intents) & URGENT_INTENTS)
    if urgent:
        order = {code: i for i, code in enumerate(TONIGHT_FIRST)}
        needs.sort(key=lambda c: order.get(c, len(order)))

    place_words = set(_norm(location["name"])) if location else set()
    tokens = [t for t in expanded["tokens"]
              if t not in place_words
              and t not in ("county", "condado")]

    understood = bool(needs or expanded["zip"] or location or tokens)
    return {
        "original": original,
        "needs": needs,
        "zip": expanded["zip"],
        "state": state,
        "location": location,
        "intents": intents,
        "urgent": urgent,
        "tokens": tokens,
        "suggestion": expanded["suggestion"],
        "corrections": expanded["corrections"],
        "place_correction": place_correction,
        "phrases": expanded["phrases"],
        "understood": understood,
    }
