"""
brain_of_the_doctor.py
----------------------
STEP 2 of the app: the AI analysis.

It looks at the skin photo and the patient's words, compares the features that
separate look-alike conditions, and returns a structured result.

Two modes:
  - FIRST ANALYSIS: photo + description. The AI may ask follow-up questions.
  - UPDATE: the patient answered those questions. The AI must use the answers,
    say what they changed, and must not repeat the same assessment or the same questions.

Output is guidance only. A photo cannot confirm a diagnosis.
"""

import base64            # turns image bytes into text
import json              # reads the JSON the AI returns
import os                # reads settings from the environment
import re                # finds the JSON block inside the AI's reply
from io import BytesIO   # in-memory file for the resized image

from dotenv import load_dotenv   # loads the .env file
from groq import Groq            # Groq API client
from PIL import Image            # image resizing and conversion

load_dotenv()   # makes GROQ_API_KEY and GROQ_MODEL available

MAX_QUESTIONS = 3   # never ask more than three follow-up questions
MAX_CONDITIONS = 3  # show at most three possibilities


# Reference features for common look-alikes. The AI uses this as a checklist.
FEATURE_GUIDE = """
Common look-alikes and the features that separate them:
- Corn: hard, cone-shaped thickening on pressure points (tops or sides of toes, soles).
  Smooth surface with a central core. Tender when pressed. Skin lines run around it. No black dots.
- Plantar or common wart: rough, grainy surface. Small black pinpoint dots. Skin lines are
  broken across it. Can be painful with side-to-side pressure. Can spread.
- Callus: broad, flat, yellowish thickening on friction areas. Poorly defined edges. No core.
- Seborrheic keratosis: waxy, "stuck-on" look, brown or black, sharp edges.
- Mole (nevus): even color, round or oval, smooth. Any change needs prompt review.
- Eczema: red, dry, itchy, poorly defined patches, often in creases or where a product touched.
- Fungal infection (tinea): ring shape with a scaly raised edge that spreads outward.
- Psoriasis: thick silvery scale on well-defined red plaques (elbows, knees, scalp).

Urgent signs (set urgent_warning to true): a mole or spot that is changing, bleeding,
not healing; rapidly spreading redness; fever; severe pain; pus; signs of infection.
"""

SYSTEM_PROMPT = (
    "You are a careful skin health information assistant. You do not diagnose. "
    "You describe what is visible, compare it with the reference guide, and rank possibilities. "
    "Keep every answer short, clear, and easy to read. Never name a medicine, cream, or dose. "
    "If the image is not a skin photo or is unclear, say so in image_quality and do not guess.\n\n"
    + FEATURE_GUIDE
)

# Output rules for a FIRST analysis.
FIRST_FORMAT = """
Reply with ONLY one JSON object, using exactly these keys:
{
  "image_quality": "good" or "poor" or "not_skin",
  "visible_features": ["up to 3 short phrases"],
  "possible_conditions": [
    {"name": "condition", "likelihood": "low" or "medium" or "high",
     "supporting_signs": ["up to 2 short phrases"],
     "against_signs": ["up to 2 short phrases"]}
  ],
  "follow_up_questions": ["up to 3 short questions"],
  "urgent_warning": true or false,
  "spoken_summary": "one or two plain sentences, no symbols",
  "next_step": "one short sentence",
  "answer_update": ""
}
Rules:
- Use at most 3 possible conditions, most likely first.
- Ask follow-up questions only if the answers would change the ranking.
- Every item must be short (under 12 words). No repetition between sections.
"""

# Output rules for an UPDATE after the patient answered.
UPDATE_FORMAT = """
Reply with ONLY one JSON object, using exactly these keys (same keys as before):
{
  "image_quality": "good" or "poor" or "not_skin",
  "visible_features": [],
  "possible_conditions": [ same format, re-ranked using the answers ],
  "follow_up_questions": [],
  "urgent_warning": true or false,
  "spoken_summary": "one or two plain sentences that include what the answers changed",
  "next_step": "one short sentence",
  "answer_update": "one or two sentences: what the patient's answers changed, and why"
}
Rules:
- Base the new ranking on the patient's answers. Do not simply repeat the first assessment.
- If an answer rules a condition out, move it down or remove it, and say why in answer_update.
- Do not ask any more questions. Set follow_up_questions to [].
- Keep every item short (under 12 words).
"""


def encode_image(filepath):
    """Resize the photo and return it as base64 text, ready to send to the API."""
    image = Image.open(filepath)
    image.thumbnail((1024, 1024))
    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def parse_model_reply(reply_text):
    """Find the first {...} block in the reply and read it as JSON. Returns None if that fails."""
    match = re.search(r"\{.*\}", reply_text, flags=re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _text_list(value, limit):
    """Return a clean list of short strings. Anything unexpected becomes an empty list."""
    if not isinstance(value, list):
        return []
    items = [str(item).strip() for item in value if item is not None and str(item).strip()]
    return items[:limit]


def _text(value):
    """Return a clean string. None or unexpected types become an empty string."""
    return "" if value is None else str(value).strip()


def clean_result(result):
    """
    Make every field the right type before the rest of the code uses it.
    The model sometimes returns null, a plain string where a list is expected,
    or extra items. This keeps one bad field from crashing the whole analysis.
    """
    conditions = []
    raw_conditions = result.get("possible_conditions")
    if isinstance(raw_conditions, list):
        for item in raw_conditions[:MAX_CONDITIONS]:
            if not isinstance(item, dict):
                continue
            conditions.append({
                "name": _text(item.get("name")) or "Unnamed condition",
                "likelihood": _text(item.get("likelihood")).lower() or "unknown",
                "supporting_signs": _text_list(item.get("supporting_signs"), 2),
                "against_signs": _text_list(item.get("against_signs"), 2),
            })

    return {
        "image_quality": _text(result.get("image_quality")).lower() or "good",
        "visible_features": _text_list(result.get("visible_features"), 3),
        "possible_conditions": conditions,
        "follow_up_questions": _text_list(result.get("follow_up_questions"), MAX_QUESTIONS),
        "urgent_warning": result.get("urgent_warning") is True,
        "spoken_summary": _text(result.get("spoken_summary")),
        "next_step": _text(result.get("next_step")) or "Book an appointment with a dermatologist to confirm.",
        "answer_update": _text(result.get("answer_update")),
    }


def build_display_text(result):
    """
    Create the clean, easy-to-read text for the Guidance box.
    Each section has one heading, short lines, and a blank line between sections.
    """
    lines = []

    if result.get("urgent_warning"):
        lines += ["URGENT: please see a doctor soon.", ""]

    if result.get("image_quality") not in (None, "good"):
        lines += ["The photo could not be fully checked. Retake a close, well-lit photo for a better answer.", ""]

    if result.get("answer_update"):
        lines += ["What changed after your answers", f"  {result['answer_update']}", ""]

    if result.get("spoken_summary"):
        lines += ["Summary", f"  {result['spoken_summary']}", ""]

    conditions = result.get("possible_conditions", [])[:MAX_CONDITIONS]
    if conditions:
        lines.append("Possible conditions (not a confirmed diagnosis)")
        for number, item in enumerate(conditions, start=1):
            lines.append(f"  {number}. {item.get('name', 'Unknown')}  [{item.get('likelihood', 'unknown')} likelihood]")
            for sign in item.get("supporting_signs", [])[:2]:
                lines.append(f"       + {sign}")
            for sign in item.get("against_signs", [])[:2]:
                lines.append(f"       - {sign}")
        lines.append("")

    questions = result.get("follow_up_questions", [])[:MAX_QUESTIONS]
    if questions:
        lines.append("Questions for you")
        lines += [f"  {number}. {q}" for number, q in enumerate(questions, start=1)]
        lines += ["  Type your answers in the box above, then click Analyze.", ""]

    if result.get("next_step"):
        lines += ["Next step", f"  {result['next_step']}"]

    return "\n".join(lines).strip()


def brain_of_the_doctor(patient_text, image_filepath=None, video_filepath=None,
                        followup_answers=None, previous_questions=None):
    """
    Analyze the photo and words. If the patient answered earlier questions, update the assessment.

    Arguments:
      patient_text       : what the patient said (voice transcript and/or typed text)
      image_filepath     : path to the skin photo (required)
      video_filepath     : accepted for compatibility, not analyzed
      followup_answers   : the patient's answers (optional)
      previous_questions : the questions the AI asked before (optional, used with answers)

    Returns a dictionary:
      display_text : clean text for the screen
      spoken_text  : short text for the voice step
      questions    : open questions for the patient (empty after an update)
      result       : the structured dictionary (used by the report)
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Missing GROQ_API_KEY in .env")
    if not image_filepath:
        raise ValueError("Please upload a skin photo. A video alone cannot be analyzed.")

    model = os.environ.get("GROQ_MODEL", "qwen/qwen3.8-27b")
    updating = bool(followup_answers)

    if updating:
        # Put the earlier questions and the answers at the front, so they are not missed.
        questions_text = "\n".join(f"- {q}" for q in (previous_questions or [])) or "(none recorded)"
        user_text = (
            f"Patient description: {patient_text}\n\n"
            f"You previously asked these questions:\n{questions_text}\n\n"
            f"The patient answered:\n{followup_answers}\n\n"
            "Update the assessment using these answers. Do not repeat the earlier assessment.\n\n"
            + UPDATE_FORMAT
        )
    else:
        user_text = f"Patient description: {patient_text}\n\n" + FIRST_FORMAT

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        temperature=0.2,
        max_completion_tokens=1000,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_text},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{encode_image(image_filepath)}"}},
                ],
            },
        ],
    )
    reply = response.choices[0].message.content
    result = parse_model_reply(reply)

    # If the reply is not usable JSON, show the plain text instead of failing.
    if result is None:
        return {
            "display_text": reply.strip(),
            "spoken_text": "Here is the guidance for your skin concern. Please read the text on screen.",
            "questions": [],
            "result": None,
        }

    # Clean every field so one bad value cannot break the analysis.
    result = clean_result(result)
    if updating:
        result["follow_up_questions"] = []   # no new questions after the patient has answered

    spoken = result["spoken_summary"]
    if result["follow_up_questions"]:
        spoken += " Please answer the questions on your screen so I can narrow this down."

    return {
        "display_text": build_display_text(result),
        "spoken_text": spoken,
        "questions": result["follow_up_questions"],
        "result": result,
    }
