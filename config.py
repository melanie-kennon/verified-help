# Verified Aid — settings
# Change the brand name here and it changes everywhere in the app.
BRAND_NAME = "Verified Aid"

# The categories a resource can belong to. The short value is what
# is stored in the database; the display name is what people see.
# These exact values are part of the shared contract with the
# seed-data and checker workstreams — do not rename them.
CATEGORIES = {
    "food": "Food",
    "clothing": "Clothing",
    "shelter": "Shelter / Housing",
    "domestic_violence": "Domestic Violence Support",
    "mental_health": "Mental Health",
    "addiction": "Addiction Services",
    "medical": "Medical Care",
    "utility_help": "Utility Help",
    "childcare": "Childcare",
    "education": "Education",
    "legal_aid": "Legal Aid",
    "transport": "Transport",
    "jobs": "Employment / Jobs",
    "financial_help": "Financial Help",
    "home_health": "Home Health",
    "other": "Other",
}

# Who a resource serves. Stored in the database as a
# comma-separated list of these codes, in the `audience` field.
# "everyone" means the resource serves anyone — it matches every
# audience filter. Only tag a group the organization really
# serves; when nothing specific is stated, use "everyone".
AUDIENCES = {
    "everyone": "Everyone",
    "children": "Children & Youth",
    "adults": "Adults",
    "seniors": "Seniors / Elderly",
    "women_children": "Women & Children",
    "families": "Families",
    "veterans": "Veterans",
    "disabled": "People with Disabilities",
    "immigrants": "Immigrants",
    "home_health_patients": "Home Health Patients",
}

# US state names, for the browse-by-state pages.
STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut",
    "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida",
    "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky",
    "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire",
    "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
    "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
    "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
    "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming",
}

# ---------------------------------------------------------------------------
# Paid access — Verified Aid is a paid product
# ---------------------------------------------------------------------------
# Only a professional account Melanie has approved AND marked paid
# can see the directory. There is no free access.
#
# Melanie's pricing, set Dec 10, 2026:
# - Individual: $15.00/month for one approved professional.
# - Organization: $12.00 per person/month when 2 or more people
#   will use Verified Aid. The total is based on the number of
#   people using it (for example, 10 people = $120/month).
# Major government agencies contact Melanie for custom pricing.
#
# Two separate Stripe Payment Links, verified live Dec 10, 2026:
# - STRIPE_INDIVIDUAL_PAYMENT_LINK: $15.00/month, quantity fixed
#   at 1.
# - STRIPE_ORGANIZATION_PAYMENT_LINK: $12.00 per person/month,
#   starts at 2 people, adjustable quantity (minimum 2, maximum
#   500), and asks for the organization name.
# If a link is ever emptied, the pages show the price and honestly
# say online subscription setup is being updated; they never show
# a fake or old checkout button.
#
# QR codes: each image in static/ was made from its matching link
# above and decode-verified to that exact URL. A QR is shown only
# when both its payment link and QR filename are set. Never reuse
# a QR made for a different price or payment link.
INDIVIDUAL_PRICE_LABEL = "$15.00/month for one person"
ORGANIZATION_PRICE_LABEL = (
    "$12.00 per person/month for organizations with 2 or more people")
STRIPE_INDIVIDUAL_PAYMENT_LINK = (
    "https://buy.stripe.com/00w14m0GL7qaa5ofEt4Ni02")
STRIPE_ORGANIZATION_PAYMENT_LINK = (
    "https://buy.stripe.com/fZucN42OT5i24L44ZP4Ni03")
STRIPE_INDIVIDUAL_QR_IMAGE = "qr-subscribe-individual.png"
STRIPE_ORGANIZATION_QR_IMAGE = "qr-subscribe-organization.png"
