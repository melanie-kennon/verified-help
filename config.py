# Verified Help — settings
# Change the brand name here and it changes everywhere in the app.
BRAND_NAME = "Verified Help"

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
