"""
report.py
---------
Builds a professional, printable report for the patient.

Output: one self-contained HTML file (styles and photo included).
The patient can open it in any browser and choose File > Print > Save as PDF.

No database is used. The report is written to a temporary file for download,
and the app keeps nothing after the file is delivered.
"""

import base64                 # turns the photo bytes into text so it can be embedded
import html                   # escapes text so user input cannot break or inject HTML
import tempfile               # creates a temporary file for the download
import uuid                   # creates a unique report reference number
from datetime import datetime # reads the current date and time
from io import BytesIO        # in-memory file for the resized photo

from PIL import Image         # resizes the photo for the report

# Simple, clean styles for the report page (a print-friendly look).
REPORT_CSS = """
body { font-family: "Segoe UI", Arial, sans-serif; color: #1f2937; margin: 0; background: #ffffff; }
.wrap { max-width: 820px; margin: 0 auto; padding: 32px; }
.header { display: flex; justify-content: space-between; align-items: center;
          border-bottom: 3px solid #0f9f7e; padding-bottom: 14px; }
.brand { font-size: 26px; font-weight: 700; color: #0f9f7e; }
.meta { font-size: 13px; color: #6b7280; text-align: right; }
h2 { font-size: 17px; color: #111827; margin: 26px 0 8px; border-left: 4px solid #0f9f7e; padding-left: 10px; }
.box { background: #f3f4f6; border-radius: 10px; padding: 14px 16px; line-height: 1.5; }
.urgent { background: #fee2e2; color: #991b1b; border-radius: 10px; padding: 14px 16px; font-weight: 600; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid #e5e7eb; vertical-align: top; }
th { background: #ecfdf5; color: #065f46; }
.pill { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.high { background: #fde68a; color: #92400e; }
.medium { background: #dbeafe; color: #1e40af; }
.low { background: #e5e7eb; color: #374151; }
.photo { max-width: 100%; border-radius: 10px; border: 1px solid #e5e7eb; }
.disclaimer { margin-top: 30px; font-size: 12px; color: #6b7280; border-top: 1px solid #e5e7eb; padding-top: 12px; }
@media print { .wrap { padding: 0; } }
"""


def photo_as_data_uri(filepath):
    """Return the photo as an embedded image string (so the HTML file needs no other files)."""
    image = Image.open(filepath).convert("RGB")
    image.thumbnail((700, 700))                  # keep the report file small
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"


def _esc(value):
    """Escape any text before putting it into the HTML."""
    return html.escape(str(value))


def build_report_html(patient_text, followup_answers, result, display_text, photo_filepath=None):
    """
    Create the report as an HTML string.

    Arguments:
      patient_text      : what the patient said (transcript)
      followup_answers  : answers to follow-up questions (may be None)
      result            : the structured dictionary from the brain (may be None)
      display_text      : the plain guidance text (used if result is None)
      photo_filepath    : the uploaded photo (optional)
    """
    created = datetime.now().strftime("%d %b %Y, %H:%M")
    reference = uuid.uuid4().hex[:8].upper()     # a short reference, not stored anywhere

    sections = []

    # Urgent banner first, if the AI flagged it.
    if result and result.get("urgent_warning"):
        sections.append('<div class="urgent">Urgent: some signs need prompt review. '
                        'Please contact a doctor or clinic soon.</div>')

    # Patient's own description.
    sections.append(f'<h2>Patient description</h2><div class="box">{_esc(patient_text)}</div>')
    if followup_answers:
        sections.append(f'<h2>Answers to follow-up questions</h2><div class="box">{_esc(followup_answers)}</div>')

    # Photo, if provided.
    if photo_filepath:
        sections.append(f'<h2>Photo provided</h2><img class="photo" src="{photo_as_data_uri(photo_filepath)}" alt="Skin photo">')

    if result:
        # What changed after the patient answered the questions (only present after an update).
        if result.get("answer_update"):
            sections.append(f"<h2>What changed after your answers</h2><div class='box'>{_esc(result['answer_update'])}</div>")

        # What the AI can see.
        if result.get("visible_features"):
            items = "".join(f"<li>{_esc(f)}</li>" for f in result["visible_features"])
            sections.append(f"<h2>What was observed</h2><ul>{items}</ul>")

        # Possible conditions in a table, with colored likelihood badges.
        if result.get("possible_conditions"):
            rows = []
            for c in result["possible_conditions"]:
                level = _esc(c.get("likelihood", "low")).lower()
                support = "<br>".join(_esc(s) for s in c.get("supporting_signs", [])) or "-"
                against = "<br>".join(_esc(s) for s in c.get("against_signs", [])) or "-"
                rows.append(
                    f"<tr><td><b>{_esc(c.get('name', ''))}</b></td>"
                    f"<td><span class='pill {level}'>{level.title()}</span></td>"
                    f"<td>{support}</td><td>{against}</td></tr>"
                )
            sections.append(
                "<h2>Possible conditions (not a confirmed diagnosis)</h2>"
                "<table><tr><th>Condition</th><th>Likelihood</th><th>Signs for</th><th>Signs against</th></tr>"
                + "".join(rows) + "</table>"
            )

        # Questions the AI asked (if any are still open).
        if result.get("follow_up_questions"):
            items = "".join(f"<li>{_esc(q)}</li>" for q in result["follow_up_questions"])
            sections.append(f"<h2>Open questions</h2><ul>{items}</ul>")

        # Recommended next step.
        sections.append(f"<h2>Recommended next step</h2><div class='box'>{_esc(result.get('next_step', ''))}</div>")
    else:
        # The AI did not return structured data, so show its plain reply.
        sections.append(f"<h2>Guidance</h2><div class='box'>{_esc(display_text)}</div>")

    body = "\n".join(sections)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AskDerma Report {reference}</title>
<style>{REPORT_CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="brand">AskDerma</div>
    <div class="meta">Skin concern report<br>Date: {created}<br>Reference: {reference}</div>
  </div>
  {body}
  <div class="disclaimer">
    This report is general information generated by an AI assistant. It is not a diagnosis
    and does not replace an examination by a licensed doctor or dermatologist. Seek urgent
    care for severe pain, fever, spreading redness, bleeding, or a changing mole.
  </div>
</div>
</body>
</html>"""


def save_report(report_html):
    """Write the report to a temporary .html file and return its path for the download box."""
    file = tempfile.NamedTemporaryFile(delete=False, suffix=".html", prefix="AskDerma_report_", mode="w", encoding="utf-8")
    file.write(report_html)
    file.close()
    return file.name
