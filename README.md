# Home Health Care Log

An AI-assisted end-of-shift logging tool for home health aides. An aide writes observations in plain language, and the app drafts a structured note, flags possible concerns and writes a family-friendly summary.

> **Demo project:** Use made-up data only. It has not been reviewed for real patient information, and notes are sent to an outside AI service (Groq). Review all AI output before relying on or sharing it.

## Features

- **Patient caseload:** Add and manage multiple patients.
- **Shift logging:** A free-text note with optional fields for mood, nutrition, mobility, pain level and medications.
- **AI drafting:** A clinical-style note and a family summary for every entry.
- **Concern flags:** Highlights possible medication refusal, fall risk or sudden behavior changes.
- **Weekly summary:** A plain-language overview for family members.
- **Patient history:** A full log of entries for each patient.

## Tech Stack

- Python and Flask backend
- SQLite database, created automatically
- Single-page HTML and JavaScript frontend with no build step
- Groq API for the AI features

## Setup

```bash
git clone https://github.com/winniehappi1/home-health-log
cd home-health-log

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GROQ_API_KEY=your_key_here
```

Then start the app:

```bash
mkdir data
python app.py
```

Open http://localhost:5000.

## Project Structure

```
home-health-log/
├── app.py              # Flask server and API routes
├── db.py               # SQLite schema and queries
├── llm.py              # All Groq/LLM calls
├── frontend/
│   └── index.html      # Single-page UI
├── data/
│   └── health_log.db   # Created on first run
├── requirements.txt
└── .gitignore
```

## API Routes

| Method | Route | Description |
|---|---|---|
| GET | `/api/patients` | List all patients |
| POST | `/api/patients` | Add a patient |
| GET | `/api/patients/:id/entries` | Get a patient's entries |
| POST | `/api/patients/:id/entries` | Create an entry and run the AI processing |
| GET | `/api/patients/:id/summary` | Generate a weekly family summary |

## Design Decisions

- **SQLite:** No database server to set up.
- **Separate AI layer:** All model calls are in `llm.py`, so providers are easy to change and test.
- **Single HTML file:** No npm or build step.
- **AI at write time:** Reading history stays fast.
- **Flags stored as JSON:** Easy to query or build alerts on later.

## Why This Project

End-of-shift documentation takes time, and missed details can affect patient safety. This project explores whether AI can make notes clearer and concerns easier to spot.

## About Me

I'm **Winnie Happi**, a data professional with an MS in Data Science from UT Austin. I enjoy applying analytics and AI to real-world problems. Connect with me on LinkedIn.

<a href="https://www.linkedin.com/in/winnie-happi-799b96352/"><img src="https://img.icons8.com/color/48/000000/linkedin.png" alt="LinkedIn" width="30"></a>
