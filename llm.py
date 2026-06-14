import os
import json
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "llama3-70b-8192"


def process_entry(free_text, mood, nutrition, mobility, pain_level,
                  medications_taken, hygiene, chores_completed):
    fields = []
    if mood:               fields.append(f"Mood: {mood}")
    if nutrition:          fields.append(f"Nutrition/eating: {nutrition}")
    if mobility:           fields.append(f"Mobility: {mobility}")
    if pain_level is not None:
                           fields.append(f"Pain level: {pain_level}/10")
    if medications_taken is not None:
                           fields.append(f"Medications taken: {'Yes' if medications_taken else 'No — refused'}")
    if hygiene:            fields.append(f"Hygiene completed: {', '.join(hygiene)}")
    if chores_completed:   fields.append(f"Chores completed: {', '.join(chores_completed)}")

    fields_str = "\n".join(fields) if fields else "No fields provided."
    note_str = free_text.strip() if free_text else "No free-text note provided."

    prompt = f"""You are a clinical documentation assistant helping home health aides log patient care.

Aide's free-text note:
{note_str}

Structured fields:
{fields_str}

Respond ONLY with a JSON object, no explanation, no markdown fences:
{{
  "structured_note": "3-5 sentence clinical-style summary. Third person (Patient was...). Professional but simple.",
  "family_summary": "2-3 sentence warm plain-language summary for a family member. No jargon. Honest but reassuring.",
  "flags": ["Short urgent concern strings. E.g. 'Refused medications', 'Fall risk behavior', 'Reported chest pain'. Empty array if none."]
}}"""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=600,
        messages=[
            {"role": "system", "content": "You are a precise clinical documentation assistant. Respond with valid JSON only."},
            {"role": "user", "content": prompt}
        ]
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        result = json.loads(raw)
        return {
            "structured_note": result.get("structured_note", ""),
            "family_summary": result.get("family_summary", ""),
            "flags": result.get("flags", [])
        }
    except Exception:
        return {"structured_note": note_str, "family_summary": note_str, "flags": []}


def generate_patient_summary(patient_name, entries):
    if not entries:
        return "No recent entries to summarize."

    formatted = []
    for e in entries:
        parts = [f"Date: {e['shift_date']}"]
        if e.get("structured_note"):
            parts.append(e["structured_note"])
        elif e.get("free_text"):
            parts.append(e["free_text"])
        if e.get("flags"):
            parts.append(f"Concerns: {', '.join(e['flags'])}")
        formatted.append("\n".join(parts))

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=400,
        messages=[
            {"role": "system", "content": "You write clear, warm summaries for families of home health patients. No medical jargon. Honest but compassionate."},
            {"role": "user", "content": (
                f"Recent care log entries for {patient_name}:\n\n"
                + "\n\n---\n\n".join(formatted)
                + "\n\nWrite a 3-5 sentence summary for a family member. Mention patterns, flag anything they should know. Plain language only."
            )}
        ]
    )
    return response.choices[0].message.content.strip()
