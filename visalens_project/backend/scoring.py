"""
Rule-based scoring engine.

Why rule-based and not "just ask the AI for a number"?
For a college mini-project it is far easier to explain, defend and debug a
transparent point-based scoring system in a viva than a black-box LLM score.
The Groq LLM is instead used only to turn these numeric results into a
readable narrative + tailored recommendations (see groq_client.py).
"""
from countries_data import find_country_visa, all_countries


def _to_float(val, default=0.0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def _to_int(val, default=0):
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return default


def compute_risk_score(data):
    """Returns dict: risk_score, success_probability, category_scores, flags[]"""
    score = 70.0
    flags = []
    category_scores = {}

    # ---- Financial strength (max +/-20) ----
    fin_score = 0
    bank_balance = _to_float(data.get("bankBalance"))
    monthly_income = _to_float(data.get("monthlyIncome"))
    monthly_commitments = _to_float(data.get("monthlyCommitments"))
    country_visa = find_country_visa(data.get("destinationCountry"), data.get("visaType"))
    required_balance = country_visa["min_bank_balance_usd"] if country_visa else 5000
    required_income = country_visa["min_monthly_income_usd"] if country_visa else 1500

    if required_balance and bank_balance >= required_balance:
        fin_score += 8
    elif required_balance and bank_balance >= required_balance * 0.6:
        fin_score += 2
        flags.append("Bank balance is below the typical recommended threshold for this destination.")
    else:
        fin_score -= 8
        flags.append("Bank balance is significantly below the recommended threshold for this destination.")

    if required_income and monthly_income >= required_income:
        fin_score += 5
    elif monthly_income > 0:
        fin_score += 1

    if monthly_commitments and monthly_income and monthly_commitments > monthly_income * 0.6:
        fin_score -= 5
        flags.append("Monthly financial commitments are high relative to income.")

    if str(data.get("largeDeposits", "")).lower() in ("yes", "true"):
        fin_score -= 6
        flags.append("Recent large/unexplained deposits can raise scrutiny; keep supporting documents ready.")

    # Frontend sends descriptive labels like "Stable (> 2 Years)" / "Mid (1-2 Years)" /
    # "Probation / New Job" / "Insecure / Contractual" - match on keyword rather than
    # requiring an exact "stable"/"high"/"long-term" string.
    employment_stability = str(data.get("employmentStability", "")).lower()
    if employment_stability.startswith("stable") or "long-term" in employment_stability or "high" in employment_stability:
        fin_score += 4

    fin_score = max(-20, min(20, fin_score))
    category_scores["financial_strength"] = round(50 + fin_score * 1.5)
    score += fin_score

    # ---- Travel / compliance history (max +/-25) ----
    hist_score = 0
    refusals = _to_int(data.get("refusal_num"))
    intl_trips = _to_int(data.get("intlTrips"))
    # Frontend sends a descriptive dropdown ("None" / "Minor documentation" /
    # "Overstay" / "Visa condition violation" / "Other") rather than a plain
    # yes/no, plus a separate "Any Overstay History" Yes/No radio - fold both
    # into a single compliance-issue signal.
    compliance_issues = str(data.get("complianceIssues", "")).strip().lower()
    overstay_flag = str(data.get("overstay", "")).strip().lower()
    return_compliance = str(data.get("returnCompliance", "")).strip().lower()

    if refusals == 0:
        hist_score += 8
    else:
        penalty = min(20, refusals * 10)
        hist_score -= penalty
        flags.append(f"{refusals} prior visa refusal(s) on record - this is heavily weighted by consular officers.")

    if intl_trips >= 5:
        hist_score += 6
    elif intl_trips >= 1:
        hist_score += 3
    else:
        flags.append("No prior international travel history - limited track record can add scrutiny.")

    has_compliance_issue = compliance_issues not in ("", "none", "no") or overstay_flag in ("yes", "true")
    if has_compliance_issue:
        severe = any(k in compliance_issues for k in ("overstay", "violation")) or overstay_flag in ("yes", "true")
        hist_score -= 10 if severe else 5
        flags.append("Previous compliance issues (overstay/violation) noted - significant risk factor.")

    if return_compliance in ("always returned", "excellent", "good") or "mostly compliant" in return_compliance:
        hist_score += 6
    elif "non-compliance" in return_compliance or "poor" in return_compliance:
        hist_score -= 6
        flags.append("Past non-compliance with return/departure conditions is a significant risk factor.")

    hist_score = max(-25, min(25, hist_score))
    category_scores["travel_history"] = round(50 + hist_score * 1.4)
    score += hist_score

    # ---- Purpose / documentation clarity (max +/-15) ----
    doc_score = 0
    # The "Supporting Travel Proof Available" field is a checkbox on the
    # frontend, so it arrives here as a Python bool (True/False) which
    # stringifies to "true"/"false" - accept that alongside the original
    # "strong"/"complete"/"yes" strings.
    proof = str(data.get("proof", "")).strip().lower()
    remarks = str(data.get("documentRemarks", "")).strip()
    # Frontend sponsorType options include hyphenated/compound labels like
    # "Self-Funded" - match on substring instead of exact tuple membership.
    sponsor_type = str(data.get("sponsorType", "")).strip().lower()

    if proof in ("strong", "complete", "yes", "true"):
        doc_score += 8
    elif proof in ("partial", "some"):
        doc_score += 2
    else:
        doc_score -= 4
        flags.append("Supporting documentation for ties/purpose appears incomplete.")

    if remarks and len(remarks) > 15:
        doc_score += 2

    if "self" in sponsor_type:
        doc_score += 2
    elif "family" in sponsor_type or "employer" in sponsor_type:
        doc_score += 4

    doc_score = max(-15, min(15, doc_score))
    category_scores["documentation_clarity"] = round(50 + doc_score * 2)
    score += doc_score

    # ---- Destination / purpose fit (max +/-10) ----
    fit_score = 0
    typical_purpose = str(data.get("typicalPurpose", "")).lower()
    travel_purpose = str(data.get("travelPurpose", "")).lower()
    if typical_purpose and travel_purpose and typical_purpose == travel_purpose:
        fit_score += 5
    dest_strength = str(data.get("destinationStrength", "")).lower()
    if dest_strength in ("strong", "high"):
        fit_score += 5
    elif dest_strength in ("weak", "low"):
        fit_score -= 5
        flags.append("Ties to destination country purpose appear weak - strengthen justification.")

    fit_score = max(-10, min(10, fit_score))
    category_scores["purpose_fit"] = round(50 + fit_score * 3)
    score += fit_score

    score = max(1, min(99, round(score)))
    success_probability = max(1, min(98, round(score * 0.95 + 2)))

    if score >= 75:
        status_label = "READY"
    elif score >= 50:
        status_label = "ADVISORY"
    else:
        status_label = "HIGH RISK"

    return {
        "risk_score": score,
        "success_probability": success_probability,
        "status_label": status_label,
        "category_scores": category_scores,
        "flags": flags,
    }


def estimate_delay(data):
    country_visa = find_country_visa(data.get("destinationCountry"), data.get("visaType"))
    base_days = country_visa["avg_processing_days"] if country_visa else 45
    peak_extra = country_visa["peak_season_extra_days"] if country_visa else 15

    peak_months = {"june", "july", "august", "december", "january"}
    travel_month = str(data.get("travelMonth", "")).strip().lower()
    is_peak = travel_month in peak_months

    urgency = str(data.get("urgencyLevel", "")).lower()
    proof = str(data.get("proof", "")).strip().lower()

    extra = 0
    reasons = []
    if is_peak:
        extra += peak_extra
        reasons.append(f"{data.get('travelMonth', 'Selected month')} falls in a historically peak/high-volume travel season.")
    if proof not in ("strong", "complete", "yes", "true"):
        extra += 7
        reasons.append("Incomplete documentation typically adds review cycles.")
    if urgency in ("high", "urgent"):
        extra -= min(5, base_days // 6)
        reasons.append("Priority/urgent processing selected where available can shorten the timeline.")
    compliance_issues = str(data.get("complianceIssues", "")).strip().lower()
    overstay_flag = str(data.get("overstay", "")).strip().lower()
    if compliance_issues not in ("", "none", "no") or overstay_flag in ("yes", "true"):
        extra += 10
        reasons.append("Past compliance issues can trigger additional administrative checks.")

    min_days = max(5, int(base_days * 0.85))
    max_days = int(base_days + extra + base_days * 0.25)
    if max_days < min_days:
        max_days = min_days + 5

    return {
        "destination_country": data.get("destinationCountry"),
        "visa_type": data.get("visaType"),
        "base_avg_days": base_days,
        "estimated_min_days": min_days,
        "estimated_max_days": max_days,
        "is_peak_season": is_peak,
        "reasons": reasons,
    }


def suggest_destinations(data, top_n=4):
    candidates = all_countries()
    monthly_income = _to_float(data.get("monthlyIncome"))
    bank_balance = _to_float(data.get("bankBalance"))
    purpose = str(data.get("travelPurpose", "")).lower()

    scored = []
    for c in candidates:
        s = 0.0
        if purpose and any(p in purpose for p in c["popular_for"]):
            s += 30
        if bank_balance >= c["min_bank_balance_usd"]:
            s += 25
        elif c["min_bank_balance_usd"] and bank_balance >= c["min_bank_balance_usd"] * 0.6:
            s += 10
        if c["min_monthly_income_usd"] == 0 or monthly_income >= c["min_monthly_income_usd"]:
            s += 20
        s += c["approval_rate"] * 0.25
        s -= c["avg_processing_days"] * 0.03
        scored.append({
            "country": c["country"],
            "visa_type": c["visa_type"],
            "match_score": round(min(99, max(1, s))),
            "approval_rate": c["approval_rate"],
            "avg_processing_days": c["avg_processing_days"],
            "notes": c["notes"],
        })

    scored.sort(key=lambda x: x["match_score"], reverse=True)
    return scored[:top_n]


DOCUMENT_TEMPLATES = {
    "study": [
        "Valid passport (6+ months validity)", "Admission/offer letter", "Proof of tuition payment",
        "Bank statements (last 3-6 months)", "Financial sponsorship letter (if applicable)",
        "Academic transcripts & certificates", "English proficiency test scores",
        "Statement of purpose", "Passport-size photographs", "Visa application form",
    ],
    "work": [
        "Valid passport (6+ months validity)", "Employment offer/contract letter",
        "Certificate of Sponsorship (if applicable)", "Educational/professional certificates",
        "Bank statements (last 3-6 months)", "Resume/CV", "Reference letters from past employers",
        "Passport-size photographs", "Visa application form", "Medical examination report",
    ],
    "tourism": [
        "Valid passport (6+ months validity)", "Travel itinerary", "Hotel booking confirmation",
        "Bank statements (last 3-6 months)", "Employment/leave letter", "Travel insurance",
        "Passport-size photographs", "Visa application form", "Return ticket reservation",
    ],
    "migration": [
        "Valid passport (6+ months validity)", "Skills assessment result", "Language test scores",
        "Bank statements / proof of funds", "Police clearance certificate", "Medical examination report",
        "Educational certificates", "Work experience letters", "Visa application form",
    ],
    "remote-work": [
        "Valid passport (6+ months validity)", "Remote employment contract", "Client/company letters",
        "Bank statements (last 3-6 months)", "Proof of stable income", "Tax returns",
        "Passport-size photographs", "Visa application form", "Health insurance",
    ],
}


def build_document_checklist(data):
    purpose = str(data.get("travelPurpose", "")).lower().strip()
    key = purpose if purpose in DOCUMENT_TEMPLATES else "tourism"
    base_list = DOCUMENT_TEMPLATES[key]
    return [{"item": item, "status": "Pending"} for item in base_list]
