# MailMind AI — Design

## Intent / Why
Zero-budget prototype of an AI notification assistant: classify incoming messages,
score priority, detect spam/phishing, summarize, and decide how (or whether) to
notify the user. Must demonstrate the full pipeline end-to-end, not just a static UI.

## Goals
- Full pipeline works locally, offline, with no paid service, API key, or subscription.
- Three separate classification dimensions (not one combined label):
  - **Category**: Critical / Urgent / Important / Normal / Promotions / Spam / Suspicious-leaning category context
  - **Urgency**: Critical / Urgent / Normal (time-sensitivity, independent axis)
  - **Security risk**: Safe / Suspicious / Phishing-likely (independent axis)
  - A message can be Important *and* Urgent *and* Suspicious simultaneously.
- Priority score 0–100, confidence, human-readable explanation, recommended notification behavior.
- Notification Decision Engine is the central, most visible component: it must be possible to see, for each message, what features/scores drove the decision (immediate / normal / history-only / digest / suppressed / security-warning) — exposed in the UI, not just the DB.
- Extractive summarization (subject, key info, deadlines/dates, required actions) — no paid/hosted LLM required. Optional Ollama hook for local LLM summarization, feature-detected, app fully functional without it.
- Modular message ingestion: a common `IngestedMessage` interface/adapter pattern so Gmail/Outlook/Android-notification adapters can be added later without touching the classification/priority/notification engine.
- Training pipeline accepts a pluggable CSV/dataset loader: ships with a bundled synthetic dataset, but the same loader interface should work with a real public dataset (e.g. Enron/SpamAssassin-shaped CSV) dropped in later. Training script reports precision/recall/F1 per class and a confusion matrix.
- Working simulation: backend generates/replays messages on an interval, each one runs through the real pipeline, frontend polls and updates notification center, history, analytics live.
- README with exact install/run steps for Windows (this machine) and general POSIX.

## Non-goals / Anti-goals
- No real Gmail/Outlook/Android OAuth integration now — only the adapter seam for it.
- No attempt at production security hardening, auth, multi-user accounts.
- No actual cloud deployment step performed (local run is the deliverable).
- No overengineering: no message queue, no microservices, no k8s — single FastAPI process + SQLite + React SPA.

## Architecture
```
IngestionAdapter (manual / sample / simulated / [future: gmail, outlook, android])
        -> IngestedMessage (normalized schema)
        -> Processing Engine
             - feature extraction (TF-IDF vector + hand-crafted rule features)
             - Category classifier (sklearn LogisticRegression, multiclass)
             - Urgency classifier (separate head/model or rule+ML hybrid, 3-class)
             - Security-risk classifier (separate head/model, rule-heavy: phishing keyword/url heuristics + ML)
        -> Priority Engine (combines the three dimensions + rules -> 0-100 score + explanation)
        -> Notification Decision Engine (rules table keyed on category+urgency+risk -> action: immediate/normal/history/digest/suppressed/security_warning)
        -> SQLite (messages, classifications, notifications tables)
        -> FastAPI endpoints -> React dashboard (Dashboard, Notification Center, History, Analysis detail, Analytics, Settings, dark/light)
```

## Approaches considered
1. **Single combined label classifier** (original spec) — simplest, but can't express "Important + Urgent + Suspicious" simultaneously. Rejected per user adjustment.
2. **Three independent sklearn pipelines (category / urgency / risk), each TF-IDF + LogisticRegression, plus a rule layer that can override/boost** — chosen. Keeps each dimension simple, interpretable, independently evaluable (own confusion matrix), and lets rules dominate for security risk where keyword/URL heuristics are more reliable than a tiny synthetic dataset.
3. **One multi-output/multi-label model** — more "ML-correct" but harder to explain per-dimension with a small synthetic dataset, and overkill for a prototype. Rejected (overengineering for this scope).

## How-it's-made decisions (mine, stated for the record)
- Backend: Python 3, FastAPI, Uvicorn, scikit-learn, SQLite via stdlib `sqlite3` (no ORM needed at this scale).
- Frontend: React + TypeScript + Vite + Tailwind + lucide-react, polling `/api/*` every few seconds for simulation updates.
- Dataset loader interface: `load_dataset(path) -> List[(text, category, urgency, risk)]`; bundled synthetic CSV ships in `backend/data/sample_training_data.csv`; a real dataset is just a same-shaped CSV swapped in via config/CLI flag.
- Ingestion adapters live in `backend/app/ingestion/` as classes implementing `fetch() -> list[IngestedMessage]`; only `manual`, `sample`, and `simulated` adapters are implemented now; `gmail.py`/`outlook.py`/`android.py` stubs document the seam.
- Notification rules are a small explicit table (category × urgency × risk -> action), not a black box, so the "central" decision engine is inspectable and testable.

## What's left to the builder
- Exact rule thresholds/keyword lists for phishing/spam heuristics.
- Exact Tailwind visual styling within "polished modern SaaS dashboard" direction.
- Exact synthetic dataset content/size (should be enough rows per class for meaningful train/test split and a non-degenerate confusion matrix).
