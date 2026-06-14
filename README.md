# Home Health Care Log

An AI-assisted end-of-shift logging tool for home health aides. Aides log patient observations in plain language — the app structures the note, flags urgent concerns, and generates a plain-language summary safe to share with family.

## What it does

- **Multiple patients** — add and manage a caseload of patients
- **End-of-shift logging** — free-text note + optional structured fields (mood, nutrition, mobility, pain level, medications)
- **AI processing** — automatically generates a clean clinical-style note and a family-friendly summary from every entry
- **Urgent flagging** — AI detects and surfaces concerns like medication refusal, fall risk, or sudden behavior changes
- **Family summary** — plain-language weekly summary a non-medical family member can understand
- **Patient history** — full log of all entries per patient

## Stack

- Python + Flask backend
- SQLite (auto-created, zero setup)
- Single-page HTML/JS frontend — no build step, works on any device
- Groq API (LLaMA 3 70B) for all AI features

## Setup

```bash
git clone https://github.com/winniehappi1/home-health-log
cd home-health-log

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Create a .env file:
echo "GROQ_API_KEY=your_key_here" > .env

mkdir data
python app.py
```

Open [http://localhost:5000](http://localhost:5000).

## Project structure

```
home-health-log/
├── app.py           # Flask server and API routes
├── db.py            # SQLite schema and queries
├── llm.py           # All Groq/LLM calls
├── frontend/
│   └── index.html   # Single-page UI
├── data/
│   └── health_log.db  # Auto-created on first run
├── requirements.txt
└── .gitignore
```

## API routes

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/patients` | List all patients |
| POST | `/api/patients` | Add a patient |
| GET | `/api/patients/:id/entries` | Get all entries for a patient |
| POST | `/api/patients/:id/entries` | Create entry, runs AI automatically |
| GET | `/api/patients/:id/summary` | Generate family-friendly weekly summary |

## Design decisions

- SQLite keeps the app self-contained — no database server needed, easy to hand off or deploy
- All LLM logic is isolated in `llm.py` — easy to swap providers or test independently
- Single HTML file frontend — no npm, no build step, works on a tablet or phone a caregiver might use
- AI runs at write time so reading history is always fast
- Flags are extracted by the LLM and stored as a JSON array — easy to query or alert on later

## Why this matters

Home health aides spend significant time on end-of-shift documentation. Errors or omissions in these notes can affect patient safety. This tool reduces documentation burden while improving note quality and surfacing concerns that might otherwise go unrecorded.
