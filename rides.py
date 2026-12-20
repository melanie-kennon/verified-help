"""Getting there: verified ride-booking numbers.

Checked Dec 19, 2026 on the official state Medicaid pages
named in each block.  Only published booking numbers are
listed.  Where official state pages disagree with each
other (one plan's number), the block says to use the
number on the member's card instead of printing a number
that might be wrong.  Nothing here invents a route, a
schedule, or eligibility: Medicaid rides are for Medicaid
members going to Medicaid-covered care, and each plan or
office confirms the ride.
"""

CHECKED = "2026-12-19"

BLOCKS = {
    "NC": {
        "title": "North Carolina — Medicaid rides (NEMT)",
        "lines": [
            "AmeriHealth Caritas: 833-498-2262",
            "Carolina Complete Health: 855-397-3601",
            "Healthy Blue: 855-397-3602",
            "UnitedHealthcare Community Plan: 800-349-1855",
            "Alliance Health (Tailored Plan): 855-759-9600",
            "Partners Health Management (Tailored Plan): "
            "855-397-3611",
            "Trillium Health Resources (Tailored Plan): "
            "877-685-2415",
            "Vaya Health (Tailored Plan): the number on "
            "the member's plan card — state pages list "
            "more than one number for Vaya, so the card "
            "wins.",
            "NC Medicaid Direct or EBCI Tribal Option: "
            "call your local Department of Social "
            "Services (DSS).",
            "Book ahead: at least 2 days before the "
            "appointment with a health plan, at least 4 "
            "days with DSS for Medicaid Direct. Urgent "
            "pickups — leaving the hospital, going to "
            "the pharmacy — need no advance notice.",
            "Not sure which plan? NC Medicaid Enrollment "
            "Broker: 1-833-870-5500. A ride problem? NC "
            "Medicaid Ombudsman: 1-877-201-3750.",
        ],
        "source": ("NC Medicaid, Non-Emergency Medical "
                   "Transportation page"),
        "url": "https://medicaid.ncdhhs.gov/nemt",
    },
    "VA": {
        "title": "Virginia — Medicaid rides (NEMT)",
        "lines": [
            "Fee-for-service Medicaid: call the state "
            "transportation line at 866-386-8331 "
            "(6 a.m. to 8 p.m.). Book routine rides "
            "five business days ahead; urgent trips can "
            "need less notice.",
            "In a managed care plan (Cardinal Care)? "
            "Call your plan for rides — the reservation "
            "number is on the member's card and on the "
            "DMAS member page. The DMAS Managed Care "
            "Helpline can help find it: 1-800-643-2273.",
            "DMAS Member Helpline: 1-804-786-6145.",
        ],
        "source": ("Virginia DMAS, member transportation "
                   "page"),
        "url": "https://dmas.virginia.gov/for-members",
    },
}

# States this directory covers in depth, in display order.
STATES = ("NC", "VA")
