from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify, send_from_directory
import db
import llm

app = Flask(__name__, static_folder="frontend")
db.init_db()


@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")


# ── Patients ──────────────────────────────────────────────────────────────────

@app.route("/api/patients", methods=["GET"])
def list_patients():
    return jsonify(db.get_patients())


@app.route("/api/patients", methods=["POST"])
def create_patient():
    data = request.get_json()
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    patient = db.add_patient(
        name=name,
        dob=data.get("dob"),
        sex=data.get("sex"),
        notes=data.get("notes"),
        custom_chores=data.get("custom_chores") or []
    )
    return jsonify(patient), 201


@app.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    if not patient:
        return jsonify({"error": "not found"}), 404
    return jsonify(patient)


@app.route("/api/patients/<int:patient_id>/chores", methods=["PUT"])
def update_chores(patient_id):
    data = request.get_json()
    chores = data.get("custom_chores") or []
    patient = db.update_patient_chores(patient_id, chores)
    return jsonify(patient)


# ── Entries ───────────────────────────────────────────────────────────────────

@app.route("/api/patients/<int:patient_id>/entries", methods=["GET"])
def list_entries(patient_id):
    return jsonify(db.get_entries(patient_id))


@app.route("/api/patients/<int:patient_id>/entries", methods=["POST"])
def create_entry(patient_id):
    patient = db.get_patient(patient_id)
    if not patient:
        return jsonify({"error": "patient not found"}), 404

    data = request.get_json()
    free_text       = (data.get("free_text") or "").strip() or None
    mood            = data.get("mood") or None
    nutrition       = data.get("nutrition") or None
    mobility        = data.get("mobility") or None
    pain_level      = data.get("pain_level")
    medications_taken = data.get("medications_taken")
    hygiene         = data.get("hygiene") or []
    chores_completed = data.get("chores_completed") or []
    shift_date      = data.get("shift_date") or __import__('datetime').date.today().isoformat()

    if not free_text and not any([mood, nutrition, mobility, pain_level, hygiene, chores_completed]):
        return jsonify({"error": "at least a note or one field is required"}), 400

    structured_note = family_summary = None
    flags = []
    try:
        result = llm.process_entry(
            free_text=free_text, mood=mood, nutrition=nutrition,
            mobility=mobility, pain_level=pain_level,
            medications_taken=medications_taken,
            hygiene=hygiene, chores_completed=chores_completed
        )
        structured_note = result["structured_note"]
        family_summary  = result["family_summary"]
        flags           = result["flags"]
    except Exception as e:
        app.logger.warning(f"LLM failed: {e}")

    entry = db.add_entry(
        patient_id=patient_id, shift_date=shift_date,
        free_text=free_text, mood=mood, nutrition=nutrition,
        mobility=mobility, pain_level=pain_level,
        medications_taken=medications_taken,
        hygiene=hygiene, chores_completed=chores_completed,
        structured_note=structured_note,
        family_summary=family_summary, flags=flags
    )
    return jsonify(entry), 201


# ── Summary ───────────────────────────────────────────────────────────────────

@app.route("/api/patients/<int:patient_id>/summary", methods=["GET"])
def patient_summary(patient_id):
    patient = db.get_patient(patient_id)
    if not patient:
        return jsonify({"error": "not found"}), 404
    entries = db.get_recent_entries_for_summary(patient_id)
    try:
        summary = llm.generate_patient_summary(patient["name"], entries)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    return jsonify({"patient": patient["name"], "summary": summary, "entry_count": len(entries)})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
