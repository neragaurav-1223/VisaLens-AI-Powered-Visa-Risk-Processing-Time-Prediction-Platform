"""
Thin wrapper around the free Groq API (OpenAI-compatible chat completions).
Get a free key at https://console.groq.com/keys

If GROQ_API_KEY is not set, or the request fails for any reason (offline,
rate-limited, etc.), we fall back to simple template-based text so the
project always keeps working end-to-end.
"""
import os
import json
import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _fallback_narrative(context):
    score = context["risk_score"]
    label = context["status_label"]
    flags = context.get("flags", [])
    lines = [
        f"This application scored {score}/100 ({label}) based on financial strength, "
        f"travel history, documentation clarity and destination fit."
    ]
    if flags:
        lines.append("Key points to address:")
        for f in flags[:5]:
            lines.append(f"- {f}")
    else:
        lines.append("No major risk flags were detected in the profile provided.")
    return "\n".join(lines)


def _fallback_recommendations(context):
    recs = []
    for f in context.get("flags", []):
        recs.append("Address: " + f)
    if not recs:
        recs = [
            "Keep all financial and travel documents organised and up to date.",
            "Double check the visa application form for consistency with supporting documents.",
        ]
    return recs[:6]


def _call_groq(messages, api_key, model, max_tokens=700, expect_json=False):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.4,
    }
    if expect_json:
        body["response_format"] = {"type": "json_object"}

    resp = requests.post(GROQ_URL, headers=headers, json=body, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def generate_analysis_text(profile_data, scoring_result):
    """
    Returns dict: { narrative: str, recommendations: [str, ...] }
    Uses Groq if configured, otherwise deterministic fallback text.
    """
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

    context = {
        "risk_score": scoring_result["risk_score"],
        "success_probability": scoring_result["success_probability"],
        "status_label": scoring_result["status_label"],
        "category_scores": scoring_result["category_scores"],
        "flags": scoring_result["flags"],
        "destination_country": profile_data.get("destinationCountry"),
        "visa_type": profile_data.get("visaType"),
        "travel_purpose": profile_data.get("travelPurpose"),
    }

    if not api_key:
        return {
            "narrative": _fallback_narrative(context),
            "recommendations": _fallback_recommendations(context),
        }

    prompt = (
        "You are an assistant for a student mini-project called VisaLens that helps people "
        "understand their visa application risk. You are given a JSON object with a computed "
        "risk score (already calculated by rule-based logic - do NOT change the numbers) and "
        "flags identified. Write a short, encouraging but honest narrative (4-6 sentences) "
        "explaining the result in plain English, and a list of 3-6 concrete, specific "
        "recommendations tailored to the flags and destination/visa type given. "
        "Respond ONLY as JSON: {\"narrative\": \"...\", \"recommendations\": [\"...\"]}\n\n"
        f"DATA: {json.dumps(context)}"
    )

    try:
        content = _call_groq(
            messages=[{"role": "user", "content": prompt}],
            api_key=api_key,
            model=model,
            expect_json=True,
        )
        parsed = json.loads(content)
        narrative = parsed.get("narrative") or _fallback_narrative(context)
        recs = parsed.get("recommendations") or _fallback_recommendations(context)
        return {"narrative": narrative, "recommendations": recs}
    except Exception as e:
        fallback = {
            "narrative": _fallback_narrative(context),
            "recommendations": _fallback_recommendations(context),
        }
        fallback["ai_error"] = str(e)
        return fallback


def generate_destination_commentary(profile_data, suggestions):
    """Optional short AI blurb for the destination suitability list."""
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

    if not api_key:
        top = suggestions[0]["country"] if suggestions else "your chosen destination"
        return f"Based on your profile, {top} currently shows the strongest overall fit among the compared options."

    prompt = (
        "Given this ranked list of candidate visa destinations (already scored by rule-based "
        "logic, do not change the numbers) for a user, write ONE short paragraph (2-3 sentences) "
        "in plain English summarizing why the top option(s) fit best. "
        f"List: {json.dumps(suggestions)}"
    )
    try:
        content = _call_groq(
            messages=[{"role": "user", "content": prompt}],
            api_key=api_key,
            model=model,
            max_tokens=200,
        )
        return content.strip()
    except Exception:
        top = suggestions[0]["country"] if suggestions else "your chosen destination"
        return f"Based on your profile, {top} currently shows the strongest overall fit among the compared options."
