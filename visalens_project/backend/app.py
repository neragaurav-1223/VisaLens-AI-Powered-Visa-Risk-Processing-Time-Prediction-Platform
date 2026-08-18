import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

import db
from auth import create_token, login_required
from scoring import compute_risk_score, estimate_delay, suggest_destinations, build_document_checklist
from groq_client import generate_analysis_text, generate_destination_commentary
from countries_data import all_countries, COUNTRY_ALIASES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

app = Flask(__name__, static_folder=None)
CORS(app)

db.init_db()


# ----------------------------------------------------------------------
# Auth routes
# ----------------------------------------------------------------------

@app.post("/api/auth/register")
def register():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if db.get_user_by_email(email):
        return jsonify({"error": "An account with this email already exists"}), 409

    password_hash = generate_password_hash(password)
    user_id = db.create_user(name, email, password_hash)
    token = create_token(user_id, email)
    return jsonify({"token": token, "user": {"id": user_id, "name": name, "email": email}}), 201


@app.post("/api/auth/login")
def login():
    body = request.get_json(silent=True) or {}
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    user = db.get_user_by_email(email)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_token(user["id"], user["email"])
    return jsonify({
        "token": token,
        "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
    })


@app.get("/api/auth/me")
@login_required
def me():
    user = db.get_user_by_id(request.user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"id": user["id"], "name": user["name"], "email": user["email"]})


# ----------------------------------------------------------------------
# Application routes
# ----------------------------------------------------------------------

def _run_full_analysis(data):
    """Runs the rule-based scoring + delay + suggestions + AI narrative."""
    scoring_result = compute_risk_score(data)
    delay_result = estimate_delay(data)
    suggestions = suggest_destinations(data)
    ai_text = generate_analysis_text(data, scoring_result)
    destination_commentary = generate_destination_commentary(data, suggestions)
    documents_checklist = build_document_checklist(data)

    analysis = {
        "risk_score": scoring_result["risk_score"],
        "success_probability": scoring_result["success_probability"],
        "status_label": scoring_result["status_label"],
        "category_scores": scoring_result["category_scores"],
        "flags": scoring_result["flags"],
        "narrative": ai_text["narrative"],
        "recommendations": ai_text["recommendations"],
        "delay_estimate": delay_result,
        "destination_suggestions": suggestions,
        "destination_commentary": destination_commentary,
        "documents_checklist": documents_checklist,
    }
    return analysis


@app.post("/api/applications")
@login_required
def create_application():
    body = request.get_json(silent=True) or {}
    data = body.get("data") or {}
    run_analysis = body.get("analyze", True)

    payload = dict(data)
    payload["full_name"] = data.get("fullName")
    payload["destination_country"] = data.get("destinationCountry")
    payload["visa_type"] = data.get("visaType")

    if run_analysis:
        analysis = _run_full_analysis(data)
        payload["analysis"] = analysis
        payload["risk_score"] = analysis["risk_score"]
        payload["success_probability"] = analysis["success_probability"]
        payload["status"] = "analyzed"
    else:
        payload["status"] = "draft"

    app_id = db.create_application(request.user_id, payload)
    record = db.get_application(app_id, request.user_id)
    return jsonify(record), 201


@app.put("/api/applications/<int:app_id>")
@login_required
def update_application(app_id):
    existing = db.get_application(app_id, request.user_id)
    if not existing:
        return jsonify({"error": "Application not found"}), 404

    body = request.get_json(silent=True) or {}
    data = body.get("data") or {}
    run_analysis = body.get("analyze", False)

    merged = dict(existing["data"])
    merged.update(data)
    merged["full_name"] = merged.get("fullName")
    merged["destination_country"] = merged.get("destinationCountry")
    merged["visa_type"] = merged.get("visaType")

    if run_analysis:
        analysis = _run_full_analysis(merged)
        merged["analysis"] = analysis
        merged["risk_score"] = analysis["risk_score"]
        merged["success_probability"] = analysis["success_probability"]
        merged["status"] = "analyzed"
    else:
        merged["status"] = merged.get("status", "draft")

    db.update_application(app_id, request.user_id, merged)
    record = db.get_application(app_id, request.user_id)
    return jsonify(record)


@app.get("/api/applications")
@login_required
def list_applications():
    records = db.list_applications(request.user_id)
    return jsonify(records)


@app.get("/api/applications/<int:app_id>")
@login_required
def get_application(app_id):
    record = db.get_application(app_id, request.user_id)
    if not record:
        return jsonify({"error": "Application not found"}), 404
    return jsonify(record)


@app.delete("/api/applications/<int:app_id>")
@login_required
def delete_application(app_id):
    ok = db.delete_application(app_id, request.user_id)
    if not ok:
        return jsonify({"error": "Application not found"}), 404
    return jsonify({"deleted": True})


@app.put("/api/applications/<int:app_id>/documents")
@login_required
def update_documents(app_id):
    existing = db.get_application(app_id, request.user_id)
    if not existing:
        return jsonify({"error": "Application not found"}), 404

    body = request.get_json(silent=True) or {}
    checklist = body.get("documents_checklist")
    if checklist is None:
        return jsonify({"error": "documents_checklist is required"}), 400

    merged = dict(existing["data"])
    analysis = merged.get("analysis", {})
    analysis["documents_checklist"] = checklist
    merged["analysis"] = analysis

    db.update_application(app_id, request.user_id, merged)
    record = db.get_application(app_id, request.user_id)
    return jsonify(record)


# ----------------------------------------------------------------------
# Explorer (public reference data, no login required)
# ----------------------------------------------------------------------

@app.get("/api/explorer")
def explorer():
    query = (request.args.get("query") or "").strip().lower()
    purpose = (request.args.get("purpose") or "").strip().lower()
    region = (request.args.get("region") or "").strip().lower()

    results = all_countries()
    if query:
        # Recognise common abbreviations (UK/USA/UAE/...) the same way the
        # scoring engine does, so searching "UK" finds "United Kingdom".
        canonical = COUNTRY_ALIASES.get(query)
        results = [
            c for c in results
            if query in c["country"].lower() or query in c["visa_type"].lower()
            or (canonical and c["country"].lower() == canonical.lower())
        ]
    if purpose:
        results = [c for c in results if purpose in [p.lower() for p in c["popular_for"]]]
    if region:
        results = [c for c in results if c["region"].lower() == region]

    return jsonify(results)


# ----------------------------------------------------------------------
# Static frontend hosting
# ----------------------------------------------------------------------

@app.get("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:filename>")
def serve_frontend(filename):
    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.isfile(file_path):
        return send_from_directory(FRONTEND_DIR, filename)
    return send_from_directory(FRONTEND_DIR, "index.html")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
