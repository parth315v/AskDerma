"""
main.py
-------
AskDerma: the web app. Run this file to start the website.

What happens when the user clicks "Analyze":
  1. Get the patient's words (voice transcript, typed text, or both).
  2. Analyze the photo and words (brain_of_the_doctor.py).
     If the patient answered earlier questions, the analysis is UPDATED using those answers.
  3. Turn the short summary into audio (voice_of_the_doctor.py).
  4. Build a professional HTML report (report.py) for the download button.
  5. Show everything on the page.

The page remembers the questions asked in the last run (gr.State). This is kept only
in the browser session, so no database is needed.

Run locally:  uv run python main.py     then open http://127.0.0.1:7860
Hosted:       the same file runs on Hugging Face Spaces (see README).
"""

from pathlib import Path        # file paths as objects

import traceback                # prints full error details to the terminal

import gradio as gr             # builds the web page and handles clicks

from brain_of_the_doctor import brain_of_the_doctor     # the AI analysis
from report import build_report_html, save_report       # the downloadable report
from voice_of_the_doctor import convert_text_to_doctor_audio   # text -> MP3
from voice_of_the_patient import transcribe_patient_voice      # speech -> text

from ui_style import CSS        # colors and layout (kept in its own file)

APP_TITLE = "AskDerma"


def process_inputs(audio_filepath, typed_text, image_filepath, video_filepath,
                   followup_answers, previous_questions):
    """Wrapper: runs the analysis and turns any unexpected error into a readable message."""
    try:
        return _run_analysis(audio_filepath, typed_text, image_filepath, video_filepath,
                             followup_answers, previous_questions)
    except gr.Error:
        raise   # our own friendly messages pass through unchanged
    except Exception as error:
        traceback.print_exc()   # full details in the terminal for debugging
        raise gr.Error(f"Analysis failed ({type(error).__name__}): {error}. See the terminal for details.")


def _run_analysis(audio_filepath, typed_text, image_filepath, video_filepath,
                  followup_answers, previous_questions):
    """
    Runs when the user clicks "Analyze". Gradio passes the values from the page.

    Arguments:
      audio_filepath     : voice recording or uploaded file (or None)
      typed_text         : concern typed by the patient (or "")
      image_filepath     : skin photo (or None)
      video_filepath     : video (or None). Accepted, not analyzed.
      followup_answers   : answers typed after a previous run (or "")
      previous_questions : list of questions the AI asked in the previous run

    Returns five values, in the order of the five outputs:
      (transcript, guidance text, audio path, report download, questions to remember)
    """
    # Check 1: the concern must be described by voice, by typing, or both.
    typed = typed_text.strip() if typed_text else ""
    if not audio_filepath and not typed:
        raise gr.Error("Please describe your concern by voice or by typing it.")

    # Check 2: a skin photo is required.
    if not image_filepath:
        raise gr.Error("Please upload a skin photo. A video alone cannot be analyzed.")

    # Step 1: the patient's words.
    if audio_filepath:
        patient_text = transcribe_patient_voice(audio_filepath)
        if typed:
            patient_text = f"{patient_text} {typed}"
    else:
        patient_text = typed

    # Step 2: analysis. Pass the answers and the earlier questions when they exist.
    answers = followup_answers.strip() if followup_answers else None
    guidance = brain_of_the_doctor(
        patient_text=patient_text,
        image_filepath=image_filepath,
        video_filepath=video_filepath,
        followup_answers=answers,
        previous_questions=previous_questions or [],
    )

    # Step 3: spoken summary.
    audio_path = convert_text_to_doctor_audio(guidance["spoken_text"])

    # Step 4: the report file. The download button is switched on with the new file.
    report_path = save_report(build_report_html(
        patient_text=patient_text,
        followup_answers=answers,
        result=guidance["result"],
        display_text=guidance["display_text"],
        photo_filepath=image_filepath,
    ))

    return (
        patient_text,
        guidance["display_text"],
        str(Path(audio_path)),
        gr.update(value=report_path, interactive=True),   # enable the download button
        guidance["questions"],                              # remember these for the next run
    )


# ---------------------------------------------------------------------------
# The page. gr.Blocks is the container. Parts are placed top to bottom,
# gr.Row puts parts side by side and gr.Column stacks them.
# ---------------------------------------------------------------------------
with gr.Blocks(title=APP_TITLE) as iface:

    # Memory for this browser session only: the questions from the last run.
    questions_state = gr.State([])

    with gr.Column(elem_classes="ais-shell"):

        gr.HTML(
            """
            <header class="ais-topbar">
                <div class="ais-brand">
                    <h1>AskDerma</h1>
                    <p>SPEAK, SNAP, AND GET CLEAR SKIN GUIDANCE</p>
                </div>
                <div class="ais-security">
                    <span class="ais-icon">security</span>
                    <span>Privacy-first: nothing is stored</span>
                </div>
            </header>
            """
        )

        gr.HTML(
            """
            <section class="ad-hero">
                <h2 class="ad-hero-title">Describe your skin concern. Get clear guidance in minutes.</h2>
                <p class="ad-hero-sub">Speak or type about the problem, upload a photo, and receive an
                explained assessment, an audio summary, and a printable report. Informational only.</p>
                <div class="ad-steps">
                    <div class="ad-step"><span class="ad-step-num">1</span><b>Speak</b><span>Describe what you notice</span></div>
                    <div class="ad-step"><span class="ad-step-num">2</span><b>Snap</b><span>Upload a clear, close photo</span></div>
                    <div class="ad-step"><span class="ad-step-num">3</span><b>Understand</b><span>Read, listen, and download the report</span></div>
                </div>
            </section>
            """
        )

        with gr.Row(elem_classes="ais-grid"):

            # ----- LEFT: inputs -----
            with gr.Column(scale=5):
                gr.HTML(
                    """
                    <div class="ais-section-title">
                        <span class="ais-icon">clinical_notes</span>
                        <h2>Patient Input</h2>
                    </div>
                    """
                )

                with gr.Column(elem_classes="ais-card ais-input-card"):
                    gr.HTML('<span class="ais-field-label">Describe your skin concern</span>')

                    audio_input = gr.Audio(
                        sources=["microphone", "upload"],
                        type="filepath",
                        label="Your voice",
                    )

                    typed_input = gr.Textbox(
                        label="Or type your concern",
                        placeholder="Example: a hard, painful bump on the top of my little toe for two months.",
                        lines=3,
                    )

                    with gr.Row(elem_classes="ais-media-row"):
                        image_input = gr.Image(type="filepath", label="Skin photo", height=280)
                        video_input = gr.Video(label="Skin video (optional, not analyzed yet)", height=280)

                    followup_input = gr.Textbox(
                        label="Answers to follow-up questions (optional)",
                        placeholder="Answer the questions shown in the guidance, then click Analyze again.",
                        lines=2,
                    )

                    with gr.Column(elem_classes="ais-submit-wrap"):
                        analyze_button = gr.Button("Analyze", variant="primary", size="lg")

                    gr.HTML(
                        """
                        <div class="ais-note">
                            <span class="ais-icon">info</span>
                            <span>Tip: use good light, keep the photo close and sharp, and show the affected area clearly.</span>
                        </div>
                        """
                    )

            # ----- RIGHT: results -----
            with gr.Column(scale=7):
                gr.HTML(
                    """
                    <div class="ais-section-title">
                        <span class="ais-icon">smart_toy</span>
                        <h2>Your Guidance</h2>
                    </div>
                    """
                )

                with gr.Column(elem_classes="ais-card ais-response-card"):
                    gr.HTML(
                        """
                        <div class="ais-empty">
                            <span class="ais-icon">pending_actions</span>
                            <div>
                                <strong>Ready for analysis</strong>
                                <p class="ais-panel-copy">Your transcript, possible conditions, audio summary, and report will appear here.</p>
                            </div>
                        </div>
                        """
                    )

                    with gr.Column(elem_classes="ais-output-stack"):
                        transcript_output = gr.Textbox(
                            label="Your speech transcript",
                            lines=3,
                            interactive=False,
                            elem_classes="ais-transcript",
                        )
                        response_output = gr.Textbox(
                            label="Guidance",
                            lines=12,
                            interactive=False,
                        )
                        audio_output = gr.Audio(
                            label="Audio summary",
                            type="filepath",
                            autoplay=True,
                            elem_classes="ais-audio",
                        )
                        # Download button. It becomes active after the first analysis.
                        report_button = gr.DownloadButton(
                            "Download report (HTML, open and print to PDF)",
                            variant="secondary",
                            interactive=False,
                        )

                gr.HTML(
                    """
                    <div class="ais-security" style="justify-content:center; margin-top:16px;">
                        <span class="ais-icon">verified</span>
                        <span>AskDerma gives general information, not a diagnosis</span>
                    </div>
                    """
                )

        gr.HTML(
            """
            <section class="ad-features">
                <div class="ad-feature"><b>Explains the signs</b><span>See what was observed and why each possibility fits or does not fit.</span></div>
                <div class="ad-feature"><b>Asks the right questions</b><span>Answer a few targeted questions and the guidance updates.</span></div>
                <div class="ad-feature"><b>Shareable report</b><span>Download a clean report to show a doctor or keep for your records.</span></div>
            </section>
            """
        )

        gr.HTML(
            """
            <footer class="ais-footer">
                <div><strong>AskDerma</strong><br/>Consult a licensed dermatologist for urgent or serious symptoms.</div>
                <div>Informational tool · Not a medical device · Not a diagnosis</div>
            </footer>
            """
        )

    # Connect the button to the function.
    # inputs  : values sent in, in the same order as process_inputs' parameters
    # outputs : values shown, in the same order as process_inputs' return values
    analyze_button.click(
        fn=process_inputs,
        inputs=[audio_input, typed_input, image_input, video_input, followup_input, questions_state],
        outputs=[transcript_output, response_output, audio_output, report_button, questions_state],
    )


if __name__ == "__main__":
    iface.launch(debug=True, css=CSS, theme=gr.themes.Base())
