"""Standalone tests for onscene.py (fake fetchers, no network).

Run:  python3 test_onscene.py
"""
import datetime
import unittest
import urllib.parse
from zoneinfo import ZoneInfo

import onscene as o

EASTERN = ZoneInfo("America/New_York")
NOW = datetime.datetime(2026, 12, 10, 18, 0, tzinfo=EASTERN)


class Clock:
    def __init__(self):
        self.now = NOW

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += datetime.timedelta(seconds=seconds)


class FakeFetcher:
    """URL substring -> payload / (payload, headers) / Exception."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, url, headers, timeout):
        self.calls.append((url, dict(headers), timeout))
        for needle, result in self.routes.items():
            if needle in url:
                if isinstance(result, Exception):
                    raise result
                return result
        raise o.FeedError("no fixture for " + url)


def alert(**kw):
    p = {"id": "urn:oid:1", "event": "Winter Storm Warning",
         "headline": "Winter Storm Warning issued December 10",
         "areaDesc": "Rockingham; Caswell", "severity": "Severe",
         "urgency": "Expected", "certainty": "Likely",
         "status": "Actual", "messageType": "Alert",
         "sent": "2026-12-10T15:00:00-05:00",
         "effective": "2026-12-10T15:00:00-05:00",
         "onset": "2026-12-10T19:00:00-05:00",
         "expires": "2026-12-11T07:00:00-05:00", "ends": None,
         "senderName": "NWS Blacksburg VA",
         "description": "Snow.", "instruction": "Stay off roads."}
    p.update(kw)
    return {"type": "Feature", "properties": p}


ALERTS = {"type": "FeatureCollection", "features": [
    alert(id="minor", event="Special Weather Statement",
          severity="Minor", headline="Minor"),
    alert(),
    alert(id="old", event="Frost Advisory",
          expires="2026-12-09T07:00:00-05:00"),
    alert(id="test", event="Tornado Warning", status="Test",
          severity="Extreme"),
]}

POINTS = {"properties": {
    "forecast": "https://api.weather.gov/gridpoints/RNK/1,2/forecast",
    "relativeLocation": {"properties": {"city": "Eden", "state": "NC"}}}}
FORECAST = {"properties": {
    "generatedAt": "2026-12-10T17:30:00-05:00",
    "updateTime": "2026-12-10T17:00:00-05:00", "periods": [
        {"name": "This Afternoon", "isDaytime": True, "temperature": 41,
         "temperatureUnit": "F",
         "startTime": "2026-12-10T17:00:00-05:00",
         "endTime": "2026-12-10T18:00:00-05:00"},
        {"name": "Tonight", "isDaytime": False, "temperature": 27,
         "temperatureUnit": "F", "shortForecast": "Clear",
         "detailedForecast": "Clear, low around 27.",
         "startTime": "2026-12-10T18:00:00-05:00",
         "endTime": "2026-12-11T06:00:00-05:00"},
        {"name": "Friday Night", "isDaytime": False, "temperature": 20,
         "temperatureUnit": "F",
         "startTime": "2026-12-11T18:00:00-05:00",
         "endTime": "2026-12-12T06:00:00-05:00"}]}}

FEMA = {"features": [
    {"attributes": {"shelter_name": "Example School", "address": "1 Rd",
                    "city": "Eden", "state": "NC", "zip": "27288",
                    "shelter_status": "Open", "hours_open": "24",
                    "hours_close": "", "org_name": "County",
                    "ada_compliant": "Y", "pet_accommodations_code": "N",
                    "wheelchair_accessible": "Y", "latitude": 36.5,
                    "longitude": -79.7, "evacuation_capacity": 400,
                    "post_impact_capacity": 200, "total_population": 37}},
    {"attributes": {"shelter_name": "Elsewhere", "state": "SC",
                    "city": "X"}},
]}


def client(routes, clock=None):
    fetcher = FakeFetcher(routes)
    return o.OnSceneClient(fetcher=fetcher, clock=clock or Clock(),
                           contact="ops@example.org"), fetcher


def row(**kw):
    base = {"id": 1, "name": "Example", "category": "mental_health",
            "description": "", "eligibility": "", "intake_how": "",
            "help_types": ["crisis_suicide_help"], "phone": "336-555-0100",
            "after_hours_phone": "", "referral_phone": "", "website": "",
            "address": "1 Secret St", "city": "Eden",
            "county": "Rockingham", "state": "NC", "zip": "27288",
            "hours": "24/7", "answers_24_7": "", "drop_off": "",
            "referral_accepts": [], "hide_address": 0,
            "status": "verified", "last_checked": "2026-12-01",
            "source": "Organization website", "temp_threshold": ""}
    base.update(kw)
    return base


class AlertsTests(unittest.TestCase):
    def test_exact_fields_expired_and_test_dropped_severity_order(self):
        c, f = client({"alerts/active": ALERTS})
        result = c.nws_alerts("nc")
        self.assertEqual(result["status"], "ok")
        self.assertEqual([a["event"] for a in result["alerts"]],
                         ["Winter Storm Warning",
                          "Special Weather Statement"])
        first = result["alerts"][0]
        self.assertEqual(first["areas"], "Rockingham; Caswell")
        self.assertEqual(first["issued"], "2026-12-10T15:00:00-05:00")
        self.assertEqual(first["expires"], "2026-12-11T07:00:00-05:00")
        self.assertEqual(first["headline"],
                         "Winter Storm Warning issued December 10")
        self.assertIn("updated Dec 10, 2026 6:00 PM ET",
                      result["updated_label"])
        url, headers, _ = f.calls[0]
        self.assertEqual(url, "https://api.weather.gov/alerts/active?area=NC")
        self.assertEqual(headers["User-Agent"],
                         "(verifiedaid.org, ops@example.org)")

    def test_cache_then_refresh_and_bad_area(self):
        clock = Clock()
        c, f = client({"alerts/active": ALERTS}, clock)
        c.nws_alerts("VA")
        clock.advance(299)
        c.nws_alerts("VA")
        self.assertEqual(len(f.calls), 1)
        clock.advance(2)
        c.nws_alerts("VA")
        self.assertEqual(len(f.calls), 2)
        with self.assertRaises(ValueError):
            c.nws_alerts("SC")

    def test_shorter_cache_control_wins(self):
        clock = Clock()
        c, f = client({"alerts/active": (ALERTS,
                                         {"cache-control": "max-age=60"})},
                      clock)
        c.nws_alerts("NC")
        clock.advance(61)
        c.nws_alerts("NC")
        self.assertEqual(len(f.calls), 2)

    def test_feed_down_since_and_stale_never_served(self):
        clock = Clock()
        routes = {"alerts/active": ALERTS}
        c, f = client(routes, clock)
        self.assertEqual(c.nws_alerts("NC")["status"], "ok")
        routes["alerts/active"] = o.FeedError("boom")
        clock.advance(301)
        down = c.nws_alerts("NC")
        self.assertEqual(down["status"], "unavailable")
        self.assertEqual(down["alerts"], [])
        self.assertIn("unavailable since Dec 10, 2026 6:05 PM ET",
                      down["message"])
        clock.advance(3600)
        again = c.nws_alerts("NC")
        self.assertEqual(again["unavailable_since"],
                         down["unavailable_since"])  # outage start kept
        routes["alerts/active"] = ALERTS
        self.assertEqual(c.nws_alerts("NC")["status"], "ok")

    def test_malformed_and_empty(self):
        c, _ = client({"alerts/active": {"nope": 1}})
        self.assertEqual(c.nws_alerts("NC")["status"], "unavailable")
        c, _ = client({"alerts/active": {"features": []}})
        result = c.nws_alerts("NC")
        self.assertEqual(result["status"], "ok")
        self.assertIn("No active", result["message"])


class ForecastTests(unittest.TestCase):
    def test_follows_points_link_and_caches(self):
        clock = Clock()
        c, f = client({"/points/": POINTS, "gridpoints/": FORECAST}, clock)
        result = c.nws_tonight_low(36.50901, -79.75201)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["place"], "Eden, NC")
        self.assertEqual(result["tonight"]["low_f"], 27)
        self.assertEqual(result["tonight"]["name"], "Tonight")
        self.assertIn("points/36.509,-79.752", f.calls[0][0])
        self.assertEqual(f.calls[1][0], POINTS["properties"]["forecast"])
        clock.advance(599)
        c.nws_tonight_low(36.50901, -79.75201)
        self.assertEqual(len(f.calls), 2)
        self.assertNotIn("shelter is open because", result["message"]
                         .replace("Never tell anyone a shelter is open "
                                  "because", ""))

    def test_foreign_forecast_link_refused(self):
        bad = {"properties": {"forecast": "https://example.org/f"}}
        c, f = client({"/points/": bad})
        result = c.nws_tonight_low(36.5, -79.7)
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["tonight"])
        self.assertEqual(len(f.calls), 1)

    def test_bad_point_and_no_night_period(self):
        c, _ = client({})
        with self.assertRaises(ValueError):
            c.nws_tonight_low(91, 0)
        with self.assertRaises(ValueError):
            c.nws_tonight_low("Eden", 0)
        self.assertIsNone(o.parse_tonight_low(
            {"properties": {"periods": []}}, now=NOW))

    def test_threshold_explicit_only(self):
        cases = [
            (31, "White Flag below 32F", True),
            (32, "White Flag below 32F", False),      # strict
            (32, "White Flag: 32F or below", True),
            (35, "at or below 35 degrees", True),
            (20, "below 32F; supersedes older 40F rule", True),
        ]
        for low, text, met in cases:
            result = o.threshold_comparison(low, text)
            self.assertEqual(result["may_be_met"], met, text)
            self.assertIn("call to confirm", result["label"])
            self.assertNotIn(" is open", result["label"])
        self.assertIn("threshold may be met — call to confirm",
                      o.threshold_comparison(27, "below 32F")["label"])

    def test_threshold_complex_and_unknown_never_claim(self):
        for text in ("32F or below, or 35F or below with rain/snow",
                     "actual/feels-like 32F for 2+ hours",
                     "35F or below / severe weather per Wake CoC",
                     "33-40F"):
            result = o.threshold_comparison(10, text)
            self.assertEqual(result["status"], "complex", text)
            self.assertIsNone(result["may_be_met"])
        for text in ("below freezing", "exact threshold not published",
                     "nightly", ""):
            self.assertEqual(o.threshold_comparison(10, text)["status"],
                             "unknown", text)
        self.assertEqual(o.threshold_comparison(
            10, "Last season (Jan 2026): below 20F")["status"], "stale")
        self.assertEqual(o.threshold_comparison(
            10, "White Flag below 32F (unconfirmed)")["status"],
            "complex")
        self.assertIsNone(o.threshold_comparison(None, "below 32F")
                          ["may_be_met"])
        self.assertEqual(o.threshold_comparison(
            27, row(temp_threshold="below 32F"))["may_be_met"], True)


class FemaTests(unittest.TestCase):
    def test_disaster_mode_only_no_fetch_when_off(self):
        c, f = client({"OpenShelters": FEMA})
        result = c.fema_disaster_shelters("NC")
        self.assertEqual(result["status"], "disabled")
        self.assertEqual(f.calls, [])

    def test_query_filter_no_counts_and_honest_copy(self):
        c, f = client({"OpenShelters": FEMA})
        result = c.fema_disaster_shelters(disaster_mode=True)
        self.assertEqual(result["status"], "ok")
        self.assertEqual([s["name"] for s in result["shelters"]],
                         ["Example School"])  # SC re-checked out
        shelter = result["shelters"][0]
        for banned in ("evacuation_capacity", "post_impact_capacity",
                       "total_population", "capacity", "beds"):
            self.assertNotIn(banned, shelter)
        url = f.calls[0][0]
        self.assertTrue(url.startswith(o.FEMA_QUERY_URL + "?"))
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        self.assertEqual(query["where"], ["state IN ('NC','VA')"])
        self.assertNotIn("capacity", query["outFields"][0])
        self.assertNotIn("population", query["outFields"][0])
        self.assertIn("not a bed guarantee", result["message"])
        self.assertIn("can be stale", result["message"])

    def test_empty_down_and_arcgis_error(self):
        c, _ = client({"OpenShelters": {"features": []}})
        result = c.fema_disaster_shelters("VA", disaster_mode=True)
        self.assertIn("empty does not mean no local shelter",
                      result["message"])
        c, _ = client({"OpenShelters": {"error": {"code": 500}}})
        result = c.fema_disaster_shelters("VA", disaster_mode=True)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["shelters"], [])
        self.assertIn("211", result["message"])
        with self.assertRaises(ValueError):
            c.fema_disaster_shelters("SC", disaster_mode=True)


class LinkAndCardTests(unittest.TestCase):
    def test_link_outs(self):
        nc = {l["slug"] for l in o.link_outs("NC")}
        self.assertTrue({"readync-open-shelters", "nc-know-your-zone",
                         "drivenc", "988", "red-cross-shelters",
                         "nc-bh-scan"} <= nc)
        self.assertNotIn("va-511", nc)
        public = {l["slug"] for l in
                  o.link_outs(include_eligible_only=False)}
        self.assertNotIn("nc-bh-scan", public)
        self.assertNotIn("va-bed-registry-law", public)
        for link in o.link_outs():
            self.assertTrue(link["url"].startswith("https://"))
            self.assertEqual(link["verified_on"], "2026-12-10")
        blob = str(o.link_outs()).lower()
        for banned in ("duke-energy", "dominion", "scanner", "warrant",
                       "mugshot", "outage map"):
            self.assertNotIn(banned, blob)

    def test_classifiers_explicit_only(self):
        self.assertEqual(o.classify_onscene(row(
            name="Daymark Behavioral Health Urgent Care (BHUC)")), ["bhuc"])
        self.assertIn("facility_based_crisis", o.classify_onscene(row(
            description="Facility-based crisis unit.")))
        self.assertIn("crisis_receiving", o.classify_onscene(row(
            name="Western Tidewater Crisis Receiving Center")))
        self.assertIn("cit_assessment", o.classify_onscene(row(
            name="Crisis Services / CIT Assessment Center")))
        self.assertEqual(o.classify_onscene(row(
            description="CIT-trained officers and CIT training.")), [])
        self.assertIn("mobile_crisis", o.classify_onscene(row(
            description="Mobile crisis team, 24/7.")))
        self.assertIn("co_response", o.classify_onscene(row(
            description="Police co-response team with a clinician.")))
        self.assertEqual(o.classify_onscene(row(
            description="Scheduled outpatient detox by appointment.")), [])
        self.assertIn("detox_diversion", o.classify_onscene(row(
            description="Sobering center; police drop-off accepted.")))
        self.assertEqual(o.classify_onscene(row(
            category="medical", description="Hospital emergency "
            "department.")), [])
        self.assertIn("sane", o.classify_onscene(row(
            category="medical",
            description="Sexual assault nurse examiner on call.")))
        self.assertEqual(o.classify_onscene(row(
            description="No mobile crisis team; referrals to mobile "
            "crisis elsewhere.")), [])
        self.assertEqual(o.classify_onscene(row(
            description="Mental health counseling.")), [])
        # Real seed research note, Dec 10: a refusal to claim, not a claim.
        self.assertEqual(o.classify_onscene(row(
            description="Residential crisis stabilization.",
            intake_how="direct admission, detox, bed and drop-off "
                       "rules not verified on official page checked")),
            ["crisis_stabilization"])

    def test_checklist(self):
        card = o.onscene_listing(row(
            name="Crisis Receiving Center",
            description="Police drop-off and custody transfer accepted. "
                        "Voluntary only. Medical clearance is not "
                        "required. Call first."))
        values = {c["key"]: c["value"] for c in card["checklist"]}
        self.assertEqual(values, {
            "drop_off": "yes", "custody_transfer": "yes",
            "voluntary": "yes", "involuntary": "no",
            "medical_clearance": "no", "call_first": "yes"})
        bare = o.onscene_listing(row(name="Mobile Crisis Line",
                                     referral_accepts=["police"]))
        self.assertTrue(all(c["display"] == "Call to ask"
                            for c in bare["checklist"]))
        drop = [c for c in bare["checklist"] if c["key"] == "drop_off"][0]
        self.assertIn("referral recorded", drop["evidence"])
        recorded = o.onscene_listing(row(
            name="BHUC", drop_off="no",
            description="Behavioral health urgent care. Police "
                        "drop-off mentioned in an old note."))
        self.assertEqual([c for c in recorded["checklist"]
                          if c["key"] == "drop_off"][0]["value"], "no")

        # "no drop-off permission published here" is unknown, not no.
        note = o.onscene_listing(row(
            description="Crisis stabilization. Call first for "
                        "location - no drop-off permission published here"))
        self.assertEqual([c for c in note["checklist"]
                          if c["key"] == "drop_off"][0]["value"], "unknown")

    def test_dv_hidden_removed_and_no_address(self):
        text = {"name": "Mobile Crisis", "description": "Mobile crisis."}
        self.assertIsNone(o.onscene_listing(row(
            category="domestic_violence", **text)))
        self.assertIsNone(o.onscene_listing(row(hide_address=1, **text)))
        self.assertIsNone(o.onscene_listing(row(status="removed", **text)))
        self.assertIsNone(o.onscene_listing(row(category="", **text)))
        card = o.onscene_listing(row(**text))
        self.assertNotIn("address", card)
        self.assertNotIn("1 Secret St", str(card))
        self.assertEqual(len(o.onscene_listings(
            [row(**text), row(state="VA", **text)], state="VA")), 1)
        with self.assertRaises(ValueError):
            o.onscene_listings([], model="beds")

    def test_guide_cards(self):
        self.assertEqual(len(o.guide_cards()), 16)
        self.assertEqual(len(o.guide_cards("NC")), 8)
        self.assertEqual(len(o.guide_cards("VA")), 8)
        for card in o.guide_cards():
            self.assertEqual(card["checked_on"], "2026-12-10")
            self.assertTrue(card["sources"])
            self.assertTrue(all(s["url"].startswith("https://")
                                for s in card["sources"]))
            self.assertIn("not medical or legal advice", card["disclaimer"])
        self.assertIn("30 days", o.guide_card("nc-safe-surrender")["title"])
        self.assertIn("30 days", o.guide_card("va-safe-haven")["title"])
        va = str(o.guide_card("va-eco-tdo"))
        self.assertIn("eight hours", va)
        self.assertIn("72 hours", va)
        self.assertIn("1-888-832-3858", str(o.guide_card("va-aps")))
        self.assertIn("1-800-733-2767", str(o.guide_card("nc-house-fire")))
        wellness = o.guide_card("nc-responder-wellness")
        self.assertIn("not a crisis line", str(wellness))
        self.assertIn("(866) 731-6901", str(wellness))
        self.assertIsNone(o.guide_card("court-dates"))
        # Copies, not the module's own cards.
        o.guide_cards()[0]["steps"].append("x")
        self.assertNotIn("x", o.guide_cards()[0]["steps"])

    def test_user_agent_placeholder(self):
        self.assertEqual(o.user_agent("a@b.org"),
                         "(verifiedaid.org, a@b.org)")
        self.assertNotIn("\n", o.user_agent("a@b.org\nX-Evil: 1"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
