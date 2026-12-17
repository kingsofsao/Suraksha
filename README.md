# Suraksha — Explainable Phishing and Spam Detection

A zero-budget, fully local email security MVP. Paste an email in, and Suraksha
classifies it (Safe / Suspicious / Phishing / Spam), scores its risk 0–100,
detects urgency independently of risk, explains every decision in plain
English, and decides how it should be surfaced (immediate security alert,
warning, priority, normal inbox, or spam folder).

This started as a foundational MVP and is now in **Phase 2A (Foundation
hardening)** of incremental improvement: manual email input works end to end;
Gmail OAuth integration, DistilBERT/SHAP, multi-user auth, and PWA support
remain documented future upgrades (see **Scope and what's deferred** below),
not missing features of the current phase.

## What's implemented

- **Email input:** paste sender/subject/body, or load 14 bundled sample emails, via the Dashboard's Email Security Scanner.
- **Classification:** TF-IDF + Logistic Regression baseline, trained on a bundled synthetic dataset, predicting two independent dimensions — `label` (Safe/Suspicious/Phishing/Spam) and `urgency` (Critical/Urgent/Normal) — so a legitimate email can be urgent and a phishing email can fake urgency without those signals being conflated.
- **Rule-based multi-layer threat detection:** phishing-language phrases, business-email-compromise/gift-card/wire-fraud language, raw-IP URLs, shortened URLs, suspicious/look-alike sender domains, brand-name-vs-sender-domain mismatch (impersonation), and promotional-language detection — combined with the ML prediction (rules can override a low-confidence ML call, and the override is recorded in the explanation).
- **Risk scoring:** 0–100 score with configurable thresholds (0–24 Low, 25–49 Moderate, 50–74 High, 75–100 Critical) — explicitly *not* a calibrated probability.
- **Explainable AI:** every analysed email stores its reasons, suspicious indicators, and a recommended action, visible on the Email Analysis Details page.
- **Notification decision engine:** an explicit, inspectable rule table (not a black box) deciding security_alert / warning / priority / normal / spam_folder for every message, with the exact reason recorded.
- **Dashboard & views:** Dashboard, All Emails (with sender/subject search + label/urgency filters), Phishing Detection, Spam Detection, Urgent Emails, Email Analysis Details, AI Analytics (including live model precision/recall/F1/confusion matrix), Settings (light/dark theme).
- **Live simulation:** generates a new synthetic email every few seconds and runs it through the real pipeline, visible in the UI without a manual refresh.
- **Feedback:** mark any analysed email's classification as wrong (Safe/Suspicious/Phishing/Spam) — recorded for future model retraining.
- **Evaluation, never fabricated:** `python -m app.ml.train` trains on an 80/20 held-out split and prints/saves real precision, recall, F1, and a confusion matrix per dimension.
- **Input validation and basic rate limiting:** the manual-submission endpoint rejects empty/oversized payloads (pydantic field constraints) and caps requests per client IP (30/minute, in-memory) to blunt naive abuse.
- **Modular architecture:** ingestion adapters (`manual`, `sample`, `simulated`) share one interface (`IngestionAdapter.fetch() -> list[IngestedMessage]`), so a future `GmailAdapter`/`OutlookAdapter` plugs in without touching classification, risk scoring, or notification logic.

## Scope and what's deferred (by design, incremental build)

- **Gmail OAuth / inbox sync** — not implemented. `backend/app/ingestion/gmail.py` documents the adapter seam and raises `NotImplementedError` with instructions.
- **Multi-user auth / per-user data isolation** — not implemented; this is a single-user local prototype. Needed before any shared or hosted deployment.
- **PostgreSQL + SQLAlchemy + Docker** — this build uses SQLite via the Python standard library instead, so the whole app runs with zero extra services (no Docker daemon, no Postgres install) while keeping the zero-budget goal. Swapping in SQLAlchemy+Postgres later only touches `backend/app/database.py`.
- **shadcn/ui** — the UI uses plain Tailwind-styled components instead, to keep the build fast; the component boundaries (`EmailCard`, `RiskBadge`, etc.) make a later shadcn/ui swap localized.
- **DistilBERT, SHAP, model comparison/versioning, adversarial testing** — advanced ML features from the long-term vision; the current TF-IDF+LogisticRegression baseline is real and evaluated, not a placeholder.
- **PWA / push notifications, attachment scanning, homograph/Unicode domain detection, reply-to mismatch detection** — not implemented; the data model has no attachment or reply-to fields yet, and these need either a real mail source (Gmail) or deliberate scope expansion.
- **Email summarisation / suggested response / deadline-extraction** — deferred; not required for the current core workflow (classify → score → explain → notify).
- **Rate limiting** is in-memory and per-process — fine for a single local instance, not for a multi-worker or load-balanced deployment.

## Zero-budget statement

Every dependency below is free and open-source. No paid APIs, no subscriptions,
no mandatory cloud services, no API keys required to run this app.

- Backend: Python, FastAPI, Uvicorn, scikit-learn, joblib, SQLite (stdlib).
- Frontend: React, TypeScript, Vite, Tailwind CSS, lucide-react, react-router-dom.

## Prerequisites

- Python 3.11+ (tested on 3.13)
- Node.js 18+ and npm (tested on Node 26 / npm 11)

## Installation and running (Windows / PowerShell)

### 1. Backend

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m app.ml.train          # trains the baseline models, prints real precision/recall/F1
uvicorn app.main:app --reload --port 8000
```

The API is now at `http://localhost:8000` (health check: `GET /api/health`).
Models are also auto-trained on first server startup if `backend/models/label_model.joblib` is missing, so this step is a convenience, not a requirement.

### 2. Frontend (in a second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### macOS/Linux

Same commands, with `source venv/bin/activate` instead of `venv\Scripts\activate`.

## Using the app

1. On the **Dashboard**, paste an email's sender/subject/body into the Email Security Scanner and click **Scan Email** — or click **Load Sample Emails** to populate the app with 14 pre-built examples (safe, urgent, promotional, spam, suspicious, and phishing).
2. Click **Start Simulation** to see new synthetic emails arrive and get classified automatically every 5 seconds.
3. Click any email card to open its **Email Analysis Details** page: classification, confidence, risk score, the exact reasons behind the decision, suspicious indicators, the recommended action, and the notification engine's decision.
4. Use **Phishing Detection**, **Spam Detection**, and **Urgent Emails** in the sidebar to see pre-filtered views; **All Emails** supports arbitrary label/urgency filters.
5. **AI Analytics** shows live threat distribution, urgency breakdown, notification-decision breakdown, and the actual held-out-test precision/recall/F1/confusion matrix for both ML models.
6. **Settings** toggles light/dark mode (applies app-wide and persists across reloads).

## Replacing the training dataset

The bundled `backend/data/sample_training_data.csv` is synthetic. To use a real
public dataset later (licensing permitting), produce a CSV with the same
`text,label,urgency` columns and run:

```powershell
python -m app.ml.train --dataset path\to\real_dataset.csv --output-dir backend\models
```

## Running the backend test suite

```powershell
cd backend
venv\Scripts\activate
python -m pytest -v
```

33 tests cover the dataset loader, rule-based heuristics (including BEC/gift-card and brand-mismatch detection), the combined classifier, risk scoring (including an exhaustive 0–100 range check), the notification decision table, the end-to-end pipeline, the simulation start/stop API, and input validation/rate limiting on the submission endpoint.

## Architecture

```
Manual input / Sample emails / Simulated generator   (Gmail/Outlook adapters: future)
          |  (common IngestedMessage interface)
          v
   Rule-based feature extraction  +  TF-IDF/LogisticRegression classifier
          v
   Risk scoring engine (0-100, configurable thresholds)
          v
   Notification decision engine (explicit rule table, inspectable)
          v
   SQLite persistence  --->  FastAPI routes  --->  React dashboard
```

## Project structure

```
backend/
  app/
    ingestion/     manual, sample, simulated adapters (+ gmail.py seam)
    ml/            dataset loader, rule heuristics, training, classifier
    engine/        risk scoring, notification decisions, pipeline orchestration
    routes/        FastAPI endpoints (emails, analytics, simulation)
  data/            bundled synthetic training data + sample emails
  tests/           pytest suite (33 tests)
frontend/
  src/
    api/           typed fetch client
    components/    Sidebar, EmailCard, RiskBadge, EmailInputForm, SimulationControls
    pages/         Dashboard, EmailList, EmailDetail, Analytics, Settings
    context/       theme (light/dark)
docs/superpowers/  design doc + implementation plan this build was derived from
```
