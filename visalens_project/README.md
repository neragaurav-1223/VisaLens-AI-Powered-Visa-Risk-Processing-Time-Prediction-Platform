# VisaLens
### AI-Powered Visa Risk Profiling, Processing-Delay Forecasting & Destination Suitability Recommendation Platform

A college mini-project. Users fill in a 5-step visa application form, and the
platform returns:

1. **Visa Risk Score** — a rule-based scoring engine analyses financial
   strength, travel/compliance history, documentation clarity and
   destination/purpose fit.
2. **Processing Delay Forecast** — an estimated min–max processing time
   window based on destination, visa type, travel season and application
   completeness.
3. **Destination Suitability Recommendations** — alternative countries/visa
   types ranked by fit to the applicant's profile.
4. **AI-generated narrative & recommendations** — the numeric score/flags are
   turned into a short, readable explanation and tailored action items using
   the free **Groq API** (optional — the app works fully without it too).

---

## Project Structure

```
visalens/
├── backend/                 Flask REST API
│   ├── app.py                Routes + app entry point
│   ├── db.py                 SQLite data layer
│   ├── auth.py                JWT auth helpers
│   ├── scoring.py             Rule-based risk/delay/suitability engine
│   ├── groq_client.py          Groq API wrapper (+fallback text)
│   ├── countries_data.py       Static reference dataset
│   ├── requirements.txt
│   └── .env.example
└── frontend/                 Static HTML/Tailwind frontend (your original UI)
    ├── index.html, login.html, home.html
    ├── form.html, form_section_b/c/d/e.html   (5-step application form)
    ├── analysis_result.html, delay_estimates.html, documents.html
    ├── saved_applications.html, explorer.html
    └── assets/js/app.js       Shared API client + form-draft handling
```

The Flask backend also serves the frontend directly, so you only need to run
**one** server for the whole app.

---

## 1. Setup

### Requirements
- Python 3.9+

### Install
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

### (Optional but recommended) Add a free Groq API key
1. Create a free account at https://console.groq.com
2. Generate an API key at https://console.groq.com/keys
3. Open `backend/.env` and paste it in:
   ```
   GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
   ```

If you skip this step, the app still works end-to-end — it just uses simple
template-based text instead of AI-generated narrative/recommendations.

---

## 2. Run

```bash
cd backend
python app.py
```

Then open **http://localhost:5000** in your browser.

---

## 3. Using the App

1. Open the site → **Enter Platform** → **Sign Up** (create an account; this
   is a real account stored in `backend/visalens.db`, a SQLite file created
   automatically on first run).
2. **Start Your Assessment** → fill in the 5-step form (personal details,
   travel plan, financial profile, travel history, documents).
3. On the final step, click **Generate Visa Analysis Report** — this sends
   your data to the backend, which:
   - computes the risk score & category breakdown,
   - estimates the processing delay window,
   - ranks alternative destinations,
   - (optionally) asks Groq to write a narrative + recommendations,
   - builds a tailored document checklist.
4. You'll land on **Analysis Report**, and can jump to **Delay Estimate** and
   **Documents** (checklist items are editable and saved automatically).
5. **Saved Applications** lists everything you've submitted; **Explorer**
   lets you browse/search the destination reference dataset independently.

---

## 4. Notes for the Viva / Report

- **Why rule-based scoring instead of asking the AI for a number?** A
  transparent, point-based system (see `backend/scoring.py`) is explainable
  and reproducible — you can walk through exactly why a score is what it is.
  The LLM is only used to phrase the *explanation*, not to decide the score.
- **Data storage:** SQLite (`backend/visalens.db`), zero configuration.
- **Auth:** simple email/password with hashed passwords (Werkzeug) and JWT
  tokens (7-day expiry) stored in the browser's `localStorage`.
- **Reference dataset:** `backend/countries_data.py` contains illustrative
  sample data for ~16 country/visa-type combinations (avg processing days,
  approval rate, minimum funds, etc.) — clearly not official government
  statistics, useful for demoing the recommendation logic.

---

## 5. Troubleshooting

- **Port already in use:** change `PORT` in `backend/.env`.
- **"Invalid or missing auth token":** log out (clear browser storage) and
  log in again — your session token may have expired.
- **Groq errors in the analysis:** check `backend/.env` has a valid
  `GROQ_API_KEY`; if it's wrong/expired the app automatically falls back to
  template-based text, so the demo never breaks.
