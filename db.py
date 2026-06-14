import sqlite3
import json
from datetime import datetime

DB_PATH = "data/health_log.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT,
            sex TEXT,
            notes TEXT,
            custom_chores TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            shift_date TEXT NOT NULL,
            free_text TEXT,
            mood TEXT,
            nutrition TEXT,
            mobility TEXT,
            pain_level INTEGER,
            medications_taken INTEGER,
            hygiene TEXT DEFAULT '[]',
            chores_completed TEXT DEFAULT '[]',
            structured_note TEXT,
            family_summary TEXT,
            flags TEXT DEFAULT '[]',
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );
    """)
    # Migrate existing DB if columns missing
    existing = [r[1] for r in conn.execute("PRAGMA table_info(patients)").fetchall()]
    if "sex" not in existing:
        conn.execute("ALTER TABLE patients ADD COLUMN sex TEXT")
    if "custom_chores" not in existing:
        conn.execute("ALTER TABLE patients ADD COLUMN custom_chores TEXT DEFAULT '[]'")
    existing_e = [r[1] for r in conn.execute("PRAGMA table_info(entries)").fetchall()]
    if "hygiene" not in existing_e:
        conn.execute("ALTER TABLE entries ADD COLUMN hygiene TEXT DEFAULT '[]'")
    if "chores_completed" not in existing_e:
        conn.execute("ALTER TABLE entries ADD COLUMN chores_completed TEXT DEFAULT '[]'")
    conn.commit()
    conn.close()


# ── Patients ──────────────────────────────────────────────────────────────────

def add_patient(name, dob=None, sex=None, notes=None, custom_chores=None):
    now = datetime.utcnow().isoformat()
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO patients (name, dob, sex, notes, custom_chores, created_at) VALUES (?,?,?,?,?,?)",
        (name, dob, sex, notes, json.dumps(custom_chores or []), now)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM patients WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return _patient_dict(row)


def get_patients():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM patients ORDER BY name ASC").fetchall()
    conn.close()
    return [_patient_dict(r) for r in rows]


def get_patient(patient_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    conn.close()
    return _patient_dict(row) if row else None


def update_patient_chores(patient_id, custom_chores):
    conn = get_conn()
    conn.execute("UPDATE patients SET custom_chores = ? WHERE id = ?",
                 (json.dumps(custom_chores), patient_id))
    conn.commit()
    row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    conn.close()
    return _patient_dict(row)


def _patient_dict(row):
    d = dict(row)
    if isinstance(d.get("custom_chores"), str):
        try:
            d["custom_chores"] = json.loads(d["custom_chores"])
        except Exception:
            d["custom_chores"] = []
    return d


# ── Entries ───────────────────────────────────────────────────────────────────

def add_entry(patient_id, shift_date, free_text=None, mood=None, nutrition=None,
              mobility=None, pain_level=None, medications_taken=None,
              hygiene=None, chores_completed=None,
              structured_note=None, family_summary=None, flags=None):
    now = datetime.utcnow().isoformat()
    conn = get_conn()
    cur = conn.execute("""
        INSERT INTO entries
            (patient_id, created_at, shift_date, free_text, mood, nutrition,
             mobility, pain_level, medications_taken, hygiene, chores_completed,
             structured_note, family_summary, flags)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        patient_id, now, shift_date, free_text, mood, nutrition, mobility,
        pain_level,
        1 if medications_taken else (0 if medications_taken is False else None),
        json.dumps(hygiene or []),
        json.dumps(chores_completed or []),
        structured_note, family_summary,
        json.dumps(flags or [])
    ))
    conn.commit()
    row = conn.execute("SELECT * FROM entries WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return _entry_dict(row)


def get_entries(patient_id, limit=30):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM entries WHERE patient_id = ? ORDER BY shift_date DESC, created_at DESC LIMIT ?",
        (patient_id, limit)
    ).fetchall()
    conn.close()
    return [_entry_dict(r) for r in rows]


def get_recent_entries_for_summary(patient_id, days=7):
    conn = get_conn()
    rows = conn.execute("""
        SELECT * FROM entries WHERE patient_id = ?
        ORDER BY shift_date DESC, created_at DESC LIMIT 14
    """, (patient_id,)).fetchall()
    conn.close()
    return [_entry_dict(r) for r in rows]


def _entry_dict(row):
    d = dict(row)
    for field in ("flags", "hygiene", "chores_completed"):
        if isinstance(d.get(field), str):
            try:
                d[field] = json.loads(d[field])
            except Exception:
                d[field] = []
    d["medications_taken"] = (
        bool(d["medications_taken"]) if d.get("medications_taken") is not None else None
    )
    return d
