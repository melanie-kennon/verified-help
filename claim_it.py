"""Claim-it money: money people miss because nobody told
them -- checked Dec 19, 2026 on official sources only.

Each item was verified on the official page named in its
source line: what it is, who should check it, the exact
steps, and the dates.  Nothing here promises anyone money:
each program or credit decides under its own rules, and
several items are claimed on a tax return, where the IRS
decides.  Amounts are the official figures for the year
named in the item.
"""

CHECKED = "2026-12-19"

ITEMS = [
    {
        "id": "trump-accounts",
        "title": "Trump Accounts — the $1,000 for children born 2025–2028",
        "who": ("A parent or guardian of a U.S.-citizen child "
                "born January 1, 2025 through December 31, "
                "2028, who has a Social Security number."),
        "what": ("A Trump Account is a new kind of savings "
                 "account (a type of IRA) for a child. The "
                 "federal government will put in a one-time "
                 "$1,000 pilot contribution for an eligible "
                 "child — but it is NOT automatic. An "
                 "authorized adult has to elect it, even if "
                 "an account was already opened for the "
                 "child."),
        "steps": [
            "Make the election on IRS Form 4547. It can be "
            "filed at any time: online at trumpaccounts.gov, "
            "through an IRS Individual Online Account, or "
            "with a filed tax return.",
            "The $1,000 is deposited no earlier than July 4, "
            "2026, after the account is open and the "
            "election is confirmed.",
            "Family and others may add up to $5,000 a year "
            "of their own money. The $1,000 does not count "
            "toward that limit.",
        ],
        "url": "https://trumpaccounts.gov",
        "source": ("IRS, Instructions for Form 4547 "
                   "(Rev. December 2025), checked Dec 19, 2026"),
    },
    {
        "id": "savers-match",
        "title": "Saver's Match — up to $1,000 a year for saving, starting 2027",
        "who": ("Workers with low or moderate income who can "
                "put even a little money into an IRA or a "
                "workplace retirement plan during 2027."),
        "what": ("Starting with savings made for 2027, the "
                 "federal government matches 50% of the "
                 "first $2,000 a person saves in a year — "
                 "up to $1,000 — paid into the person's "
                 "retirement account. It replaces the "
                 "Saver's Credit (the old credit stays only "
                 "for ABLE account contributions). Unlike "
                 "the old credit, the match is paid even "
                 "if the person owes no tax."),
        "steps": [
            "Save during 2027. Money saved for 2026 does "
            "not count — the match does not apply to 2026 "
            "contributions.",
            "Claim it on the new Form 8880-A when filing "
            "the 2027 tax return in 2028.",
            "The match percentage goes down as income "
            "rises; the IRS page lists the 2027 income "
            "bands by filing status.",
        ],
        "url": ("https://www.irs.gov/newsroom/"
                "irs-reminder-savers-match-begins-in-2027"),
        "source": ("IRS news release IR-2026-148, Dec. 3, "
                   "2026, checked Dec 19, 2026"),
    },
    {
        "id": "va-premium-savings",
        "title": "Virginia Premium Savings — cheaper Marketplace coverage for 2027",
        "who": ("Virginians buying 2027 health coverage "
                "through Virginia's Insurance Marketplace "
                "with household income between 138% and "
                "250% of the federal poverty level — "
                "$22,025 to $39,900 for one person, $45,540 "
                "to $82,500 for a family of four."),
        "what": ("A new Virginia program that lowers the "
                 "monthly premium on top of the federal "
                 "premium tax credit — by as much as 70%, "
                 "about $65 to $90 per person per month on "
                 "average. It applies to qualified health "
                 "plans (not catastrophic plans or "
                 "stand-alone dental). North Carolina has "
                 "no program like this — NC readers use "
                 "HealthCare.gov and the federal credit "
                 "only."),
        "steps": [
            "Enroll for 2027 coverage through Virginia's "
            "Insurance Marketplace during open enrollment, "
            "November 1, 2026 to January 29, 2027. "
            "Eligibility is decided during enrollment and "
            "the savings are applied to the premium.",
            "The full federal premium tax credit must be "
            "used first; Virginia Premium Savings is added "
            "after it.",
            "Funding is limited and savings are awarded "
            "first-come, first-served — enrolling early "
            "matters. Questions: the Marketplace Consumer "
            "Assistance Center, 888-687-1501.",
        ],
        "url": ("https://www.marketplace.virginia.gov/"
                "Virginia-premium-savings-faq"),
        "source": ("Virginia's Insurance Marketplace FAQ and "
                   "Virginia SCC news release, checked "
                   "Dec 19, 2026"),
    },
    {
        "id": "cola-2027",
        "title": "Social Security and SSI go up 3.6% for 2027",
        "who": ("Anyone who gets Social Security or SSI — "
                "and the workers helping them budget."),
        "what": ("Benefits rise 3.6% for 2027, "
                 "automatically — there is nothing to file "
                 "and nothing to claim. The most federal "
                 "SSI pays rises to $1,029 a month for one "
                 "person and $1,544 for an eligible couple. "
                 "The first raised SSI payment arrives "
                 "December 31, 2026 (it is the January 2027 "
                 "payment, paid early); Social Security "
                 "payments show the raise in January 2027."),
        "steps": [
            "No action is needed for the raise itself.",
            "Little thing: a raise can change what other "
            "programs count as income. If the person also "
            "gets SNAP, Medicaid, or housing help, ask "
            "that program whether the new amount must be "
            "reported, and by when.",
        ],
        "url": "https://www.ssa.gov/oact/cola/index.html",
        "source": ("Social Security Administration notice, "
                   "91 FR 67380, Oct. 26, 2026, checked "
                   "Dec 19, 2026"),
    },
    {
        "id": "credits-2026-return",
        "title": "On the 2026 tax return: Child Tax Credit and Earned Income Credit",
        "who": ("Parents and workers filing a 2026 tax "
                "return in early 2027 — including people "
                "whose income is low. Both credits can be "
                "paid as a refund."),
        "what": ("For tax year 2026: the Child Tax Credit "
                 "is up to $2,200 for each child under 17, "
                 "with up to $1,700 per child refundable "
                 "through the Additional Child Tax Credit. "
                 "The Earned Income Tax Credit is up to "
                 "$8,231 with three or more children — and "
                 "up to $664 even with no children, a part "
                 "many workers miss."),
        "steps": [
            "File a 2026 return in early 2027 even if "
            "income was low — refundable credits are the "
            "main reason to file.",
            "Check both credits before filing: the IRS "
            "EITC Assistant and the Interactive Tax "
            "Assistant on irs.gov walk through who "
            "qualifies.",
            "Little thing: by law, refunds that claim the "
            "EITC or the Additional Child Tax Credit "
            "cannot be released until mid-February, "
            "however early the return is filed.",
        ],
        "url": "https://www.irs.gov/refundable",
        "source": ("IRS Publication 4298 (Rev. 9-2026) and "
                   "Revenue Procedure 2025-32, checked "
                   "Dec 19, 2026"),
    },
    {
        "id": "deductions-2026-return",
        "title": "On the 2026 tax return: tips, overtime, and child-care costs",
        "who": ("Tipped workers, people paid overtime, and "
                "parents who pay for child or dependent "
                "care so they can work."),
        "what": ("Three breaks on the 2026 return: "
                 "qualified tips can be deducted up to "
                 "$25,000 (the job must be one that "
                 "customarily received tips before 2025); "
                 "overtime can be deducted up to $12,500 "
                 "($25,000 on a joint return) — but only "
                 "the extra \u201chalf\u201d of time-and-a-half "
                 "that federal law requires; and the child "
                 "and dependent care credit now covers up "
                 "to 50% of care costs, on up to $3,000 of "
                 "costs for one person or $6,000 for two or "
                 "more."),
        "steps": [
            "The tips and overtime deductions are claimed "
            "on Schedule 1-A and can be taken on top of "
            "the standard deduction — no itemizing "
            "needed. Married couples must file jointly "
            "to claim them, and they phase out above "
            "$150,000 of income ($300,000 joint).",
            "For 2026, qualified tips and overtime are "
            "reported separately on the W-2 — check the "
            "form when it arrives in January 2027.",
            "Keep child-care receipts and the care "
            "provider's tax ID number; the credit needs "
            "both.",
        ],
        "url": ("https://www.irs.gov/pub/irs-access/"
                "p6133_accessible.pdf"),
        "source": ("IRS Publication 6133 (3-2026) and IRS "
                   "2026 filing guidance, checked "
                   "Dec 19, 2026"),
    },
]


def counts():
    return {"items": len(ITEMS)}
