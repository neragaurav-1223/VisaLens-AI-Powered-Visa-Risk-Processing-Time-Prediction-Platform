"""
Static reference dataset used for:
 - the Destination Explorer page
 - processing delay estimates
 - destination-suitability recommendations

This is illustrative sample data for a college mini-project, not official
government statistics.
"""

COUNTRIES = [
    {
        "country": "United Kingdom", "visa_type": "Skilled Worker",
        "avg_processing_days": 21, "peak_season_extra_days": 14,
        "approval_rate": 82, "min_bank_balance_usd": 2500, "min_monthly_income_usd": 2200,
        "popular_for": ["work", "study"], "region": "Europe",
        "notes": "Requires a Certificate of Sponsorship from a licensed employer.",
    },
    {
        "country": "United Kingdom", "visa_type": "Student",
        "avg_processing_days": 20, "peak_season_extra_days": 20,
        "approval_rate": 88, "min_bank_balance_usd": 12000, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "Europe",
        "notes": "Needs CAS letter and 28-day maintained bank balance.",
    },
    {
        "country": "United States", "visa_type": "O1A",
        "avg_processing_days": 60, "peak_season_extra_days": 30,
        "approval_rate": 68, "min_bank_balance_usd": 5000, "min_monthly_income_usd": 3000,
        "popular_for": ["work"], "region": "North America",
        "notes": "Extraordinary ability visa; strong petition evidence required.",
    },
    {
        "country": "United States", "visa_type": "F1 Student",
        "avg_processing_days": 45, "peak_season_extra_days": 25,
        "approval_rate": 72, "min_bank_balance_usd": 20000, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "North America",
        "notes": "I-20 and SEVIS fee required before interview.",
    },
    {
        "country": "Canada", "visa_type": "Express Entry (PR)",
        "avg_processing_days": 180, "peak_season_extra_days": 30,
        "approval_rate": 75, "min_bank_balance_usd": 13000, "min_monthly_income_usd": 0,
        "popular_for": ["work", "migration"], "region": "North America",
        "notes": "Points-based system (CRS); proof of funds mandatory.",
    },
    {
        "country": "Canada", "visa_type": "Study Permit",
        "avg_processing_days": 56, "peak_season_extra_days": 21,
        "approval_rate": 70, "min_bank_balance_usd": 10000, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "North America",
        "notes": "GIC or equivalent proof of funds strongly recommended.",
    },
    {
        "country": "Australia", "visa_type": "Skilled Independent (189)",
        "avg_processing_days": 240, "peak_season_extra_days": 40,
        "approval_rate": 65, "min_bank_balance_usd": 9000, "min_monthly_income_usd": 0,
        "popular_for": ["work", "migration"], "region": "Oceania",
        "notes": "Requires a positive skills assessment and EOI invitation.",
    },
    {
        "country": "Australia", "visa_type": "Student (500)",
        "avg_processing_days": 30, "peak_season_extra_days": 15,
        "approval_rate": 80, "min_bank_balance_usd": 15000, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "Oceania",
        "notes": "Genuine Temporary Entrant (GTE) statement is closely reviewed.",
    },
    {
        "country": "Germany", "visa_type": "Job Seeker",
        "avg_processing_days": 35, "peak_season_extra_days": 15,
        "approval_rate": 78, "min_bank_balance_usd": 5300, "min_monthly_income_usd": 0,
        "popular_for": ["work"], "region": "Europe",
        "notes": "Blocked account (Sperrkonto) proof of funds required.",
    },
    {
        "country": "Germany", "visa_type": "Student",
        "avg_processing_days": 25, "peak_season_extra_days": 10,
        "approval_rate": 85, "min_bank_balance_usd": 11400, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "Europe",
        "notes": "Blocked account of ~11,400 EUR equivalent per year required.",
    },
    {
        "country": "Spain", "visa_type": "Digital Nomad",
        "avg_processing_days": 30, "peak_season_extra_days": 10,
        "approval_rate": 84, "min_bank_balance_usd": 3000, "min_monthly_income_usd": 2600,
        "popular_for": ["remote-work"], "region": "Europe",
        "notes": "Remote employment contract with a non-Spanish company needed.",
    },
    {
        "country": "UAE", "visa_type": "Employment",
        "avg_processing_days": 14, "peak_season_extra_days": 5,
        "approval_rate": 90, "min_bank_balance_usd": 1500, "min_monthly_income_usd": 1200,
        "popular_for": ["work"], "region": "Middle East",
        "notes": "Employer-sponsored; medical test and Emirates ID required.",
    },
    {
        "country": "Singapore", "visa_type": "Employment Pass",
        "avg_processing_days": 18, "peak_season_extra_days": 7,
        "approval_rate": 76, "min_bank_balance_usd": 3000, "min_monthly_income_usd": 3900,
        "popular_for": ["work"], "region": "Asia",
        "notes": "Points-based COMPASS framework; salary threshold applies.",
    },
    {
        "country": "New Zealand", "visa_type": "Skilled Migrant",
        "avg_processing_days": 150, "peak_season_extra_days": 30,
        "approval_rate": 70, "min_bank_balance_usd": 4200, "min_monthly_income_usd": 0,
        "popular_for": ["work", "migration"], "region": "Oceania",
        "notes": "Points-based; job offer significantly boosts ranking.",
    },
    {
        "country": "Ireland", "visa_type": "Study",
        "avg_processing_days": 28, "peak_season_extra_days": 12,
        "approval_rate": 83, "min_bank_balance_usd": 10500, "min_monthly_income_usd": 0,
        "popular_for": ["study"], "region": "Europe",
        "notes": "Evidence of tuition payment and health insurance required.",
    },
    {
        "country": "Portugal", "visa_type": "D7 Passive Income",
        "avg_processing_days": 60, "peak_season_extra_days": 20,
        "approval_rate": 79, "min_bank_balance_usd": 9800, "min_monthly_income_usd": 870,
        "popular_for": ["migration", "remote-work"], "region": "Europe",
        "notes": "Requires proof of stable passive/remote income.",
    },
    {
        "country": "Malaysia", "visa_type": "Tourist",
        "avg_processing_days": 5, "peak_season_extra_days": 3,
        "approval_rate": 92, "min_bank_balance_usd": 1000, "min_monthly_income_usd": 0,
        "popular_for": ["tourism"], "region": "Asia",
        "notes": "Many nationalities get visa-on-arrival or e-Visa; low documentation burden.",
    },
    {
        "country": "Malaysia", "visa_type": "Employment Pass",
        "avg_processing_days": 35, "peak_season_extra_days": 10,
        "approval_rate": 74, "min_bank_balance_usd": 3000, "min_monthly_income_usd": 1200,
        "popular_for": ["work"], "region": "Asia",
        "notes": "Requires an approved local employer and minimum salary threshold.",
    },
    {
        "country": "Thailand", "visa_type": "Tourist",
        "avg_processing_days": 7, "peak_season_extra_days": 5,
        "approval_rate": 90, "min_bank_balance_usd": 700, "min_monthly_income_usd": 0,
        "popular_for": ["tourism"], "region": "Asia",
        "notes": "e-Visa/visa-on-arrival available for many nationalities.",
    },
    {
        "country": "Thailand", "visa_type": "Non-Immigrant B (Work)",
        "avg_processing_days": 30, "peak_season_extra_days": 10,
        "approval_rate": 71, "min_bank_balance_usd": 2500, "min_monthly_income_usd": 1000,
        "popular_for": ["work"], "region": "Asia",
        "notes": "Requires a Thai work permit application alongside the visa.",
    },
]

# Aliases so common short-hand country names typed/selected on the frontend
# (e.g. "UK", "USA") still resolve to the canonical dataset entries above.
COUNTRY_ALIASES = {
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "united kingdom": "United Kingdom",
    "great britain": "United Kingdom",
    "britain": "United Kingdom",
    "usa": "United States",
    "u.s.a.": "United States",
    "us": "United States",
    "u.s.": "United States",
    "united states": "United States",
    "united states of america": "United States",
    "uae": "UAE",
    "u.a.e.": "UAE",
    "united arab emirates": "UAE",
}


def find_country_visa(destination_country, visa_type):
    if not destination_country:
        return None
    raw = destination_country.strip().lower()
    # Normalise common abbreviations ("UK", "USA", ...) to the canonical
    # country name used in the dataset above.
    canonical = COUNTRY_ALIASES.get(raw)
    dc = canonical.lower() if canonical else raw
    vt = (visa_type or "").strip().lower()
    # Exact match first
    for c in COUNTRIES:
        if c["country"].lower() == dc and (not vt or c["visa_type"].lower() == vt):
            return c
    # Fallback: match country only
    for c in COUNTRIES:
        if c["country"].lower() == dc:
            return c
    return None


def all_countries():
    return COUNTRIES
