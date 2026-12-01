"""
ui_style.py
-----------
Only the visual styling (colors, fonts, spacing) of the web page.

The app works without this file: main.py passes CSS to Gradio, and Gradio
applies these rules to the elements built in main.py. Editing the colors
here changes how the page looks, not how the app behaves.

CSS is the language that describes how things look on a web page.
Each block below is "selector { property: value; }":
  - the part before { } says WHICH elements to style (e.g. ".ais-card")
  - the part inside { } says HOW to style them (e.g. "padding: 20px;")
"""

CSS = """
/* Load the Inter font (text) and Material Symbols (icons) from Google Fonts. */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@100..900&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap');

/* :root holds the color "variables" used across the page (e.g. var(--ais-primary)). */
:root {
    --ais-bg: #f7f9fb;
    --ais-surface: #ffffff;
    --ais-surface-low: #f2f4f6;
    --ais-surface-container: #eceef0;
    --ais-border: #c6c6cd;
    --ais-border-strong: #76777d;
    --ais-text: #191c1e;
    --ais-muted: #45464d;
    --ais-primary: #0051d5;
    --ais-primary-soft: #dbe1ff;
    --ais-primary-active: #316bf3;
    --ais-danger: #ba1a1a;
    --ais-danger-soft: #ffdad6;
    --ais-radius: 16px;
    --body-background-fill: #f7f9fb;
    --body-text-color: #191c1e;
    --background-fill-primary: #ffffff;
    --background-fill-secondary: #f2f4f6;
    --block-background-fill: #ffffff;
    --block-border-color: #c6c6cd;
    --block-info-text-color: #45464d;
    --block-label-background-fill: #ffffff;
    --block-label-border-color: #c6c6cd;
    --block-label-text-color: #45464d;
    --input-background-fill: #ffffff;
    --input-background-fill-focus: #ffffff;
    --input-border-color: #c6c6cd;
    --input-border-color-focus: #316bf3;
    --input-placeholder-color: #76777d;
    --button-primary-background-fill: #316bf3;
    --button-primary-background-fill-hover: #0051d5;
    --button-primary-text-color: #fefcff;
    color-scheme: light;
}

/* Whole page background and font. */
.gradio-container {
    background: var(--ais-bg) !important;
    color: var(--ais-text) !important;
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif !important;
}

/* Force light mode everywhere, even if the computer is in dark mode. */
.gradio-container,
.gradio-container * {
    color-scheme: light !important;
}

/* The centered page container (max 1280px wide). */
.ais-shell {
    max-width: 1280px;
    margin: 0 auto;
    padding: 28px 40px 40px;
}

/* Top header bar with the title and privacy note. */
.ais-topbar {
    align-items: center;
    background: var(--ais-surface);
    border: 1px solid var(--ais-border);
    border-radius: 20px;
    display: flex;
    justify-content: space-between;
    margin-bottom: 32px;
    padding: 20px 24px;
}

.ais-brand h1 {
    color: var(--ais-text);
    font-size: 24px;
    font-weight: 650;
    letter-spacing: -0.01em;
    line-height: 32px;
    margin: 0;
}

/* Small grey subtitle and footer text. */
.ais-brand p,
.ais-footer,
.ais-note,
.ais-panel-copy {
    color: var(--ais-muted);
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.03em;
    line-height: 16px;
    margin: 4px 0 0;
}

.ais-security {
    align-items: center;
    color: var(--ais-muted);
    display: flex;
    font-size: 12px;
    font-weight: 600;
    gap: 10px;
}

.ais-security span:not(.ais-icon),
.ais-empty strong,
.ais-panel-copy {
    color: var(--ais-muted) !important;
}

.ais-empty strong {
    color: var(--ais-text) !important;
    display: block;
    font-size: 18px;
    font-weight: 650;
    line-height: 28px;
    margin-bottom: 6px;
}

/* Material icons (e.g. the shield icon) are written as plain text such as "security". */
.ais-icon {
    color: var(--ais-primary);
    font-family: 'Material Symbols Outlined';
    font-size: 22px;
    font-variation-settings: 'FILL' 0, 'wght' 450, 'GRAD' 0, 'opsz' 24;
    line-height: 1;
}

/* Two-column layout: inputs on the left (5 parts), results on the right (7 parts). */
.ais-grid {
    align-items: start;
    display: grid;
    gap: 24px;
    grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
}

.ais-section-title {
    align-items: center;
    display: flex;
    gap: 8px;
    margin: 0 0 14px;
}

.ais-section-title h2 {
    color: var(--ais-text);
    font-size: 24px;
    font-weight: 650;
    line-height: 32px;
    margin: 0;
}

/* White rounded "cards" that hold the inputs and outputs. */
.ais-card {
    background: var(--ais-surface);
    border: 1px solid var(--ais-border);
    border-radius: var(--ais-radius);
    box-shadow: 0 12px 34px rgba(19, 27, 46, 0.06);
    padding: 20px;
}

.ais-input-card {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.ais-field-label {
    color: var(--ais-muted);
    display: block;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.01em;
    margin-bottom: 12px;
}

/* Image and video boxes sit side by side. */
.ais-media-row {
    display: grid;
    gap: 16px;
    grid-template-columns: repeat(2, minmax(0, 1fr));
}

/* The big blue "Analyze Concern" button. */
.ais-submit-wrap .gr-button-primary {
    background: var(--ais-primary-active) !important;
    border: 0 !important;
    border-radius: 16px !important;
    box-shadow: 0 10px 24px rgba(0, 81, 213, 0.18) !important;
    color: #fefcff !important;
    font-size: 18px !important;
    font-weight: 650 !important;
    min-height: 64px !important;
}

.ais-submit-wrap .gr-button-primary:hover {
    background: var(--ais-primary) !important;
}

/* The light blue tip box under the inputs. */
.ais-note {
    align-items: flex-start;
    background: rgba(219, 225, 255, 0.55);
    border-radius: 12px;
    color: #003ea8 !important;
    display: flex;
    gap: 8px;
    padding: 14px 16px;
}

.ais-note span:not(.ais-icon) {
    color: #003ea8 !important;
    font-weight: 650 !important;
}

.ais-note .ais-icon {
    color: #0051d5 !important;
}

.ais-response-card {
    min-height: 590px;
}

/* The "Ready for Analysis" placeholder shown before the first result. */
.ais-empty {
    align-items: center;
    color: var(--ais-muted);
    display: flex;
    flex-direction: column;
    gap: 16px;
    justify-content: center;
    min-height: 170px;
    text-align: center;
}

.ais-empty .ais-icon {
    align-items: center;
    background: var(--ais-surface-low);
    border-radius: 999px;
    color: var(--ais-border-strong);
    display: inline-flex;
    font-size: 42px;
    height: 88px;
    justify-content: center;
    width: 88px;
}

/* Stack of the three result boxes (transcript, guidance, audio). */
.ais-output-stack {
    display: flex;
    flex-direction: column;
    gap: 18px;
}

.ais-output-stack .gradio-textbox textarea {
    background: var(--ais-surface-low) !important;
    border: 0 !important;
    color: var(--ais-text) !important;
    font-size: 16px !important;
    line-height: 24px !important;
}

/* The transcript is shown in italic grey. */
.ais-transcript textarea {
    color: var(--ais-muted) !important;
    font-style: italic;
}

.ais-audio {
    border-top: 1px solid var(--ais-border);
    padding-top: 18px;
}

/* Bottom footer bar. */
.ais-footer {
    align-items: center;
    background: var(--ais-surface-low);
    border: 1px solid var(--ais-border);
    border-radius: 16px;
    display: flex;
    justify-content: space-between;
    margin-top: 32px;
    padding: 16px 20px;
}

.ais-footer strong {
    color: var(--ais-text);
}

/* The rules below remove Gradio's default borders and backgrounds inside our cards,
   so the cards look clean. */
.ais-card .wrap,
.ais-card .block,
.ais-card .form,
.ais-card .gradio-container,
.ais-card .gradio-row {
    background: transparent !important;
    border: 0 !important;
    box-shadow: none !important;
}

.ais-card .gradio-audio,
.ais-card .gradio-image,
.ais-card .gradio-video,
.ais-card .gradio-textbox {
    background: transparent !important;
    border: 0 !important;
    color: var(--ais-text) !important;
}

.ais-card .gradio-audio > div,
.ais-card .gradio-image > div,
.ais-card .gradio-video > div,
.ais-card .gradio-textbox > div {
    background: var(--ais-surface-low) !important;
    border: 1px solid var(--ais-border) !important;
    border-radius: 12px !important;
    color: var(--ais-text) !important;
}

.ais-card .gradio-audio [class*="container"],
.ais-card .gradio-image [class*="container"],
.ais-card .gradio-video [class*="container"],
.ais-card .gradio-textbox [class*="container"],
.ais-card .gradio-audio [class*="wrap"],
.ais-card .gradio-image [class*="wrap"],
.ais-card .gradio-video [class*="wrap"],
.ais-card .gradio-textbox [class*="wrap"] {
    background: var(--ais-surface-low) !important;
    border-color: var(--ais-border) !important;
    color: var(--ais-text) !important;
}

.ais-card .gradio-audio button,
.ais-card .gradio-image button,
.ais-card .gradio-video button,
.ais-card .gradio-textbox button {
    color: var(--ais-primary) !important;
}

.ais-card [data-testid="block-label"],
.ais-card div[class*="block-label"],
.ais-card label[class*="container"] {
    background: var(--ais-surface) !important;
    border-color: var(--ais-border) !important;
    color: var(--ais-muted) !important;
}

.ais-card [data-testid="block-label"] *,
.ais-card div[class*="block-label"] *,
.ais-card label[class*="container"] * {
    color: var(--ais-muted) !important;
}

/* Field labels such as "YOUR SPEECH TRANSCRIPT" are small uppercase text. */
.ais-card label span,
.ais-output-stack label span {
    color: var(--ais-muted) !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
}

.ais-card input,
.ais-card textarea,
.ais-card select,
.ais-card .upload-container,
.ais-card .file-preview,
.ais-card .input-container,
.ais-card .dropzone,
.ais-card .empty,
.ais-card .icon-wrap,
.ais-card video,
.ais-card img {
    background: var(--ais-surface-low) !important;
    border-color: var(--ais-border) !important;
    color: var(--ais-text) !important;
    border-radius: 12px !important;
}

.ais-card input:disabled,
.ais-card textarea:disabled,
.ais-card [aria-disabled="true"],
.ais-card .disabled {
    background: var(--ais-surface-low) !important;
    color: var(--ais-text) !important;
    opacity: 1 !important;
    -webkit-text-fill-color: var(--ais-text) !important;
}

.ais-card .upload-container,
.ais-card .dropzone {
    min-height: 220px !important;
}

.ais-card .gradio-audio .upload-container,
.ais-card .gradio-audio .dropzone {
    min-height: 120px !important;
}

.ais-media-row .gradio-image,
.ais-media-row .gradio-video,
.ais-media-row .gradio-image > div,
.ais-media-row .gradio-video > div,
.ais-media-row .gradio-image [class*="container"],
.ais-media-row .gradio-video [class*="container"],
.ais-media-row .gradio-image [class*="wrap"],
.ais-media-row .gradio-video [class*="wrap"] {
    min-height: 280px !important;
    overflow: visible !important;
}

.ais-media-row .gradio-image .upload-container,
.ais-media-row .gradio-video .upload-container,
.ais-media-row .gradio-image .dropzone,
.ais-media-row .gradio-video .dropzone {
    height: 210px !important;
    min-height: 210px !important;
}

.ais-media-row .gradio-image button,
.ais-media-row .gradio-video button {
    min-height: 36px !important;
}

.ais-card .upload-container *,
.ais-card .file-preview *,
.ais-card .input-container *,
.ais-card .dropzone *,
.ais-card .empty * {
    color: var(--ais-text) !important;
}

.ais-card ::placeholder {
    color: var(--ais-border-strong) !important;
}

/* On narrow screens (phones, small windows), stack everything in one column. */
@media (max-width: 900px) {
    .ais-shell {
        padding: 20px;
    }

    .ais-topbar,
    .ais-footer {
        align-items: flex-start;
        flex-direction: column;
        gap: 14px;
    }

    .ais-grid,
    .ais-media-row {
        grid-template-columns: 1fr;
    }

    .ais-section-title h2 {
        font-size: 22px;
        line-height: 30px;
    }
}

/* ---------- AskDerma additions: hero, steps, feature cards, green-teal accent ---------- */
:root {
    --ais-primary-active: #0f9f7e;
    --ais-primary: #0b7a5f;
}

/* Big centered headline section at the top (like a product landing page). */
.ad-hero {
    text-align: center;
    padding: 36px 16px 28px;
}

.ad-hero-title {
    color: var(--ais-text);
    font-size: 40px;
    font-weight: 700;
    line-height: 1.15;
    margin: 0 0 12px;
}

.ad-hero-sub {
    color: var(--ais-muted);
    font-size: 16px;
    line-height: 1.5;
    margin: 0 auto 22px;
    max-width: 640px;
}

/* The three "how it works" steps in a row. */
.ad-steps {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    justify-content: center;
}

.ad-step {
    background: var(--ais-surface);
    border: 1px solid var(--ais-border);
    border-radius: 16px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 16px 18px;
    text-align: left;
    width: 200px;
}

.ad-step-num {
    align-items: center;
    background: #0f9f7e;
    border-radius: 999px;
    color: #ffffff;
    display: inline-flex;
    font-weight: 700;
    height: 28px;
    justify-content: center;
    width: 28px;
}

/* Feature cards under the main section. */
.ad-features {
    display: grid;
    gap: 16px;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    margin-top: 28px;
}

.ad-feature {
    background: var(--ais-surface);
    border: 1px solid var(--ais-border);
    border-radius: 16px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 18px;
}

.ad-feature b {
    color: var(--ais-text);
    font-size: 16px;
}

.ad-feature span {
    color: var(--ais-muted);
    font-size: 14px;
    line-height: 1.45;
}

@media (max-width: 900px) {
    .ad-hero-title {
        font-size: 30px;
    }

    .ad-features {
        grid-template-columns: 1fr;
    }
}

/* Fix: make the step cards readable. Gradio's default theme can make inherited text very light,
   so the colors are set explicitly here (with !important to win over the theme). */
.ad-step,
.ad-step b,
.ad-step span,
.ad-step-num {
    color: var(--ais-text) !important;
    opacity: 1 !important;
}

.ad-step span:not(.ad-step-num) {
    color: var(--ais-muted) !important;
    font-size: 14px !important;
    line-height: 1.45 !important;
}

.ad-step-num {
    color: #ffffff !important;
}

.ad-step b {
    font-size: 16px !important;
    font-weight: 700 !important;
}

/* Record button: white text so it shows on Gradio's dark button */
.ais-card .gradio-audio button,
.ais-card .gradio-audio button * {
    color: #ffffff !important;
}

/* Record and upload buttons inside the voice box: solid teal background with white text,
   so they are always visible (Gradio's default button colors can blend in). */
.ais-card .gradio-audio button {
    background: var(--ais-primary-active) !important;
    border: 0 !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    font-weight: 600 !important;
}

.ais-card .gradio-audio button svg {
    color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
}

/* Download button under the results: teal outline so it is easy to see. */
.ais-card button.secondary,
.ais-card .gradio-download-button,
.ais-card a.download-button {
    background: #ffffff !important;
    border: 2px solid var(--ais-primary-active) !important;
    border-radius: 12px !important;
    color: var(--ais-primary) !important;
    font-weight: 650 !important;
    min-height: 48px !important;
}
"""
