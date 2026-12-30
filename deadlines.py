"""What's due: the deadline calendar for professionals.

Checked Dec 19, 2026.  Two kinds of items, kept apart on
purpose:

  DATED -- real calendar dates, each verified on the
  official source named with it.
  RHYTHMS -- things that come due on the person's own
  schedule (a renewal date on their notice), described as
  rhythms.  A rhythm is never dressed up as a universal
  due date: there is no single day everyone's Medicaid
  renews or everyone's SNAP recertifies.
"""

CHECKED = "2026-12-19"

DATED = [
    {
        "sort": "2026-12-31", "when": "December 31, 2026",
        "title": "First raised SSI payment arrives",
        "detail": ("The January 2027 SSI payment is paid "
                   "early, on December 31, and it carries "
                   "the 3.6% cost-of-living raise (at most "
                   "$1,029 for one person, $1,544 for a "
                   "couple). Social Security payments show "
                   "the same raise in January 2027. Nothing "
                   "to file — the raise is automatic."),
        "source": ("Social Security Administration notice, "
                   "91 FR 67380"),
    },
    {
        "sort": "2027-01-01", "when": "January 1, 2027",
        "title": "Medicaid changes start (NC and VA)",
        "detail": ("6-month renewals and shorter "
                   "back-coverage begin for Medicaid "
                   "expansion adults in NC and VA: "
                   "renewals scheduled on or after this "
                   "date move to every 6 months, and "
                   "applications from this date get shorter "
                   "back-coverage (1 month for expansion "
                   "adults, 2 months for others). The "
                   "Medicaid work rule also starts this "
                   "date in North Carolina; Virginia "
                   "delayed its work rule to March 1, "
                   "2027 — see that date. See the two "
                   "Medicaid guides under Forms & step "
                   "by step."),
        "source": "CMS SMD 26-001; NC DHHS; Virginia DMAS",
    },
    {
        "sort": "2027-01-15", "when": "January 15, 2027",
        "title": "HealthCare.gov open enrollment ends (North Carolina)",
        "detail": ("Last day to enroll in or change a 2027 "
                   "Marketplace plan on HealthCare.gov, "
                   "which North Carolina uses. Plans picked "
                   "from December 16 to January 15 start "
                   "February 1, 2027. After this date, "
                   "enrolling takes a life event (a Special "
                   "Enrollment Period)."),
        "source": "CMS, 2027 open enrollment dates",
    },
    {
        "sort": "2027-01-29", "when": "January 29, 2027",
        "title": "Virginia Marketplace open enrollment ends",
        "detail": ("Last day to enroll for 2027 coverage "
                   "through Virginia's Insurance "
                   "Marketplace. Virginia Premium Savings "
                   "(see Claim-it money) is first-come, "
                   "first-served, so enrolling before the "
                   "last day matters."),
        "source": ("Virginia SCC / Virginia's Insurance "
                   "Marketplace"),
    },
    {
        "sort": "2027-02-15", "when": "Mid-February 2027",
        "title": "Earliest EITC / child-credit refunds",
        "detail": ("By law, refunds that claim the Earned "
                   "Income Tax Credit or the Additional "
                   "Child Tax Credit cannot be released "
                   "until mid-February, however early the "
                   "2026 return is filed. Tell clients not "
                   "to count on that money sooner."),
        "source": "IRS Publication 4298 (Rev. 9-2026)",
    },
    {
        "sort": "2027-03-01", "when": "March 1, 2027",
        "title": "Medicaid work rule starts (Virginia)",
        "detail": ("Virginia delayed its new Medicaid "
                   "work rule from January 1 to this date, "
                   "with approval from CMS. From this date, "
                   "Virginia starts checking whether "
                   "Medicaid expansion adults meet the work "
                   "rule or fit an exemption. Through "
                   "June 30, 2027, nobody who meets the "
                   "other rules loses coverage for the work "
                   "rule alone; that protection ends "
                   "July 1. Confirm with the local DSS or "
                   "CommonHelp."),
        "source": ("Virginia Department of Social "
                   "Services, December 21, 2026"),
    },
    {
        "sort": "2027-03-19", "when": "March 19, 2027",
        "title": "Federal funding date — a watch, not a cutoff",
        "detail": ("The stopgap law signed December 12, "
                   "2026 funds SNAP, WIC, LIHEAP, housing "
                   "vouchers, and TANF through this date. "
                   "Programs do not end automatically that "
                   "day; Congress must act before it. See "
                   "the Funding watch page."),
        "source": "H.R.1520; White House signing statement",
    },
    {
        "sort": "2027-04-15", "when": "April 15, 2027",
        "title": "2026 tax returns due",
        "detail": ("The return that carries the 2026 Child "
                   "Tax Credit, Earned Income Credit, and "
                   "the tips and overtime deductions (see "
                   "Claim-it money) is due this day."),
        "source": "IRS, tax year 2026 filing dates",
    },
    {
        "sort": "2027-06-30", "when": "June 30, 2027",
        "title": "Medicaid work-rule grace period ends (NC and VA)",
        "detail": ("Through this date, nobody in NC or VA "
                   "loses Medicaid for the work rule alone. "
                   "The grace period never covered renewals "
                   "— a missed renewal can end coverage in "
                   "any month. After this date the work "
                   "rule is fully enforced."),
        "source": "NC DHHS; Virginia DMAS",
    },
    {
        "sort": "2028-01-01", "when": "Early 2028",
        "title": "Saver's Match claimed for the first time",
        "detail": ("The match on money saved during 2027 "
                   "is claimed on Form 8880-A with the 2027 "
                   "tax return, filed in early 2028. The "
                   "step to take in 2027 is the saving "
                   "itself."),
        "source": "IRS news release IR-2026-148",
    },
]

RHYTHMS = [
    {
        "title": "Medicaid renewals — every 6 months, on the person's own date",
        "detail": ("From 2027, expansion adults renew "
                   "every 6 months from their own renewal "
                   "date — there is no single due day for "
                   "everyone. The date and deadline are on "
                   "the person's renewal notice. Children, "
                   "pregnant people, older adults, and "
                   "disability groups still renew yearly. "
                   "See the Medicaid renewals guide."),
    },
    {
        "title": "SNAP recertification — the date on the household's notice",
        "detail": ("Every SNAP household recertifies on "
                   "its own schedule; the notice from DSS "
                   "carries the date and what to send. "
                   "Missing it can close the case, and a "
                   "late recertification can mean a gap in "
                   "benefits — when in doubt, ask the DSS "
                   "office that holds the case, early."),
    },
    {
        "title": "Trump Accounts election — any time",
        "detail": ("There is no deadline to elect the "
                   "$1,000 for a child born 2025–2028: "
                   "Form 4547 can be filed at any time. "
                   "It still has to be filed — the money "
                   "is not automatic."),
    },
    {
        "title": "The standing one: keep the address current",
        "detail": ("Most lost coverage starts with a "
                   "letter that never arrived. Any time "
                   "someone moves or changes phones, tell "
                   "DSS and every program they use — "
                   "directly, not through a clinic or a "
                   "health plan."),
    },
]


def counts():
    return {"dated": len(DATED), "rhythms": len(RHYTHMS)}
