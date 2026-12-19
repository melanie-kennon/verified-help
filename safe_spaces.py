"""Safe spaces: places published as safe by the program or
agency itself -- checked Dec 19, 2026.

Three kinds, and only these three:
  1. National Safe Place sites for youth (the yellow sign),
     found through the program's own directory and its
     TXT 4 HELP text service.  Individual sites join and
     leave, so no site list is copied here -- the text
     service always names the current nearest site.
  2. Police / sheriff safe exchange zones for custody
     exchanges and online-sale meetups, only where the
     agency publishes the zone on its own official page.
  3. Nothing else.  No ordinary listing in the directory is
     relabeled a "safe space" -- no other program publishes
     that promise for our counties, and the page says so.

Facts come from the official program / agency pages named
in each entry's source line.  A camera recording a zone is
not the same as an officer watching it, and the entries say
which is which, the way the agency itself does.
"""

CHECKED = "2026-12-19"

SAFE_PLACE = {
    "name": "National Safe Place",
    "what": ("A national program of places where a young "
             "person can walk in and ask for help right "
             "now. Designated sites -- libraries, fire "
             "stations, businesses, transit partners, and "
             "other community spots -- display the yellow "
             "Safe Place sign. Staff stay with the youth "
             "and call the local Safe Place agency, which "
             "sends a trained responder."),
    "who": ("Youth under 18 (up to age 21 in some "
            "communities) who feel unsafe, scared, hurt, or "
            "unsure what to do."),
    "text": ("Text SAFE and your location (city, state, or "
             "ZIP) to 4HELP (44357). You get back the "
             "nearest Safe Place site and the local youth "
             "shelter's number within seconds. Reply 2Chat "
             "to text with a trained mental health "
             "professional instead -- no location needed."),
    "url": "https://www.nationalsafeplace.org/find-a-safe-place",
    "url_label": "Official Safe Place directory",
    "notes": ("Free, confidential, 24/7. If there is no "
              "Safe Place program in the community, TXT 4 "
              "HELP connects the youth to the closest youth "
              "service agency instead. Message and data "
              "rates may apply."),
    "source": ("National Safe Place (nationalsafeplace.org), "
               "checked Dec 19, 2026"),
}

# Safe exchange zones, exactly as the agency publishes them.
# "where" is the agency's own building or lot -- these are
# police / sheriff addresses the agency itself posts so
# people can drive there; never a shelter address.
EXCHANGE_ZONES = [
    {
        "agency": "Butner Public Safety",
        "area": "Butner, NC (Granville County)",
        "where": ("The public parking area and lobby of "
                  "Butner Public Safety, 415 Central "
                  "Avenue, Butner, NC 27509"),
        "details": ("Open 24 hours a day, 7 days a week, "
                    "under 24-hour video surveillance, for "
                    "online-sale meetups and child custody "
                    "exchanges. An officer will stand by "
                    "during the exchange if you ask ahead "
                    "for safety only -- call 919-575-6561 "
                    "ext. 0. The department does not take "
                    "part in the deal itself. No weapons "
                    "inside the building."),
        "phone": "919-575-3032",
        "url": "https://www.butnernc.gov/244/Safe-Exchange-Zone",
        "source": "Town of Butner (butnernc.gov)",
    },
    {
        "agency": "Town of Cary Police Department — Swap Spot",
        "area": "Cary, NC (Wake County)",
        "where": ("Designated public parking spaces behind "
                  "the Cary Police Department on the Town "
                  "Hall Campus; the police lobby at 120 "
                  "Wilkinson Avenue may also be used "
                  "weekdays 8 a.m.–5 p.m."),
        "details": ("Available 24/7 for online-sale "
                    "exchanges and child custody exchanges. "
                    "The spaces are video-monitored 24/7 "
                    "but are NOT watched by police in "
                    "person, and no officer monitors or "
                    "takes part in an exchange. The town "
                    "says plainly there is no guarantee the "
                    "Swap Spot is safer than any other "
                    "public place. No guns on town "
                    "property."),
        "phone": "919-469-4000",
        "url": ("https://www.carync.gov/services-publications/"
                "police/crime-prevention-and-safety/swap-spot"),
        "source": "Town of Cary (carync.gov)",
    },
    {
        "agency": "Randolph County Sheriff's Office",
        "area": "Asheboro, NC (Randolph County)",
        "where": ("The parking lot of the Sheriff's "
                  "Office, in the signed Safe Exchange "
                  "Point spaces"),
        "details": ("Marked with signs and under video "
                    "surveillance, for custody exchanges "
                    "and meeting people for online "
                    "purchases or trades. The front desk "
                    "officer can help during office hours; "
                    "call 911 after hours."),
        "phone": "",
        "url": ("https://www.randolphcountync.gov/466/"
                "Safe-Exchange-Point"),
        "source": "Randolph County (randolphcountync.gov)",
    },
    {
        "agency": "Richmond City Sheriff's Office",
        "area": "Richmond, VA",
        "where": ("Two designated, well-lit parking "
                  "spaces in front of the Richmond City "
                  "Justice Center, 1701 Fairfield Way, "
                  "Richmond, VA 23223"),
        "details": ("Recorded by video 24 hours a day, "
                    "for in-person transactions with "
                    "strangers and for custody or "
                    "visitation exchanges between parents "
                    "and legal guardians. Best time is "
                    "Monday–Friday, 6 a.m.–6 p.m. "
                    "(Sheriff's Office business hours). "
                    "Deputies do not take part in or "
                    "witness the transaction. Not a "
                    "drop-off: a child may not be left "
                    "there for a later pickup."),
        "phone": "(804) 646-4464",
        "url": "https://rva.gov/sheriff/safe-zone",
        "source": "City of Richmond (rva.gov)",
    },
    {
        "agency": "Chesterfield County Sheriff's Office",
        "area": "Chesterfield, VA",
        "where": ("Three designated parking spaces at "
                  "the main courthouse, 9500 Courthouse "
                  "Road, Chesterfield, VA 23832"),
        "details": ("Under 24-hour surveillance, for "
                    "child custody exchanges, face-to-face "
                    "online sales, and any meeting where "
                    "you want recorded video nearby. The "
                    "Sheriff's Office does not take part "
                    "in the exchange."),
        "phone": "804-748-1261",
        "url": "https://www.chesterfield.gov/834/Court-Operations",
        "source": "Chesterfield County (chesterfield.gov)",
    },
    {
        "agency": "Prince William County Police Department",
        "area": "Prince William County, VA",
        "where": ("Signed Exchange Zone spaces in the "
                  "front parking lots of all three "
                  "district stations: Central District "
                  "(Woodbridge / Mid-County), Western "
                  "District (Manassas), and Eastern "
                  "District (Woodbridge). Station lobbies "
                  "may also be used."),
        "details": ("For online-sale exchanges and "
                    "dropping off or picking up children "
                    "from the other parent; parking up to "
                    "15 minutes. Lots and lobbies have "
                    "video surveillance, but the cameras "
                    "are NOT actively monitored at all "
                    "times, and an officer will not stand "
                    "by. Daytime hours are recommended. "
                    "Non-emergency line: (703) 792-6500."),
        "phone": "(703) 792-6500",
        "url": "https://www.pwcva.gov/exchangezones",
        "source": "Prince William County (pwcva.gov)",
    },
]


def counts():
    return {"exchange_zones": len(EXCHANGE_ZONES)}
