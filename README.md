---
title: AskDerma
emoji: 🩺
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 6.19.0
app_file: main.py
pinned: false
---

# AskDerma

**Describe a skin concern by voice or by typing, upload a photo, and get clear, explained
guidance, an audio summary, and a printable report.**

> AskDerma gives general information only. It is not a medical device and does not diagnose.
> See a licensed dermatologist for urgent or serious symptoms.

## Features

- **Voice or typed input:** record or upload your description (Groq Whisper speech-to-text), or type it. Use either one, or both.
- **Photo analysis:** a vision model describes what it sees and ranks possible conditions, with the signs for and against each one.
- **Follow-up questions:** the app asks up to three questions that would change the ranking. Type your answers and click Analyze again.
- **Audio summary:** the main points are read aloud (Deepgram text-to-speech).
- **Professional report:** a clean HTML report you can download and print to PDF. It includes the photo, the findings, a table of possible conditions, open questions, the next step, and a disclaimer. No database is used.

## How it works

```
Browser (Gradio page: main.py)
 1. voice_of_the_patient.py   voice -> text (Groq Whisper); typed text skips this step
 2. brain_of_the_doctor.py    photo + text -> structured guidance (Groq vision model)
 3. voice_of_the_doctor.py    summary -> MP3 (Deepgram)
 4. report.py                 guidance -> HTML report (download)
```

## Files

| File | Purpose |
|---|---|
| `main.py` | The web page and the `process_inputs` function that runs the steps in order |
| `ui_style.py` | Colors, layout, and the hero section styling |
| `brain_of_the_doctor.py` | The AI step: compares look-alike features and returns structured results |
| `voice_of_the_patient.py` | Speech to text |
| `voice_of_the_doctor.py` | Text to speech (MP3) |
| `report.py` | Builds the printable HTML report |
| `pyproject.toml` / `uv.lock` | Packages for your computer (managed by uv) |
| `requirements.txt` | Packages for the hosting site |
| `sample.env` | Template for your API keys |
| `.gitignore` | Keeps keys, the virtual environment, and generated files out of Git |

## Run it on your computer (Windows)

You need two free API keys: **Groq** (console.groq.com) and **Deepgram** (console.deepgram.com).

1. **Open the folder** in VS Code (File → Open Folder → the `AskDerma` folder that contains `main.py`).
2. **Install uv** (once):
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   Close and reopen VS Code.
3. **Install the packages:** `uv sync`
4. **Add your keys:** `Copy-Item sample.env .env`, then open `.env` and paste the two keys.
5. **Start the app:** `uv run python main.py`, then open http://127.0.0.1:7860 in Chrome or Edge and allow the microphone.

If `uv sync` says it can't find `pyproject.toml`, you're one folder too high. Open the inner `AskDerma` folder.

## Put the project on GitHub

1. Create an empty repository named `askderma` at github.com (no README, no .gitignore).
2. In the project folder, run:
   ```powershell
   git init
   git add .
   git status
   ```
   Check that `.env` is **not** in the list. If it appears, stop and check `.gitignore`.
   ```powershell
   git commit -m "Initial commit: AskDerma"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/askderma.git
   git push -u origin main
   ```
   Git will ask you to sign in. Use a GitHub personal access token as the password.

## Host it for free on Hugging Face Spaces

1. **Create an account** at huggingface.co.
2. **Create a Space:** click your profile → **New Space**. Name it `askderma`, choose **Gradio** as the SDK, choose **CPU basic (free)**, and make it public.
3. **Add your keys as secrets:** in the Space, go to **Settings → Variables and secrets → New secret**, and add:
   - `GROQ_API_KEY` = your Groq key
   - `DEEPGRAM_API_KEY` = your Deepgram key
4. **Upload the code:** in the Space, click **Files → Add file → Upload files**, and upload all project files **except `.env`**. Keep `README.md` at the top, because its header tells Spaces which file to run.
5. **Wait for the build** ("Building", then "Running"), then open the Space.
6. **Microphone:** if it's blocked inside the preview, click **Open in a new tab**.

Notes for the free tier:
- The app sleeps after a period of no use, so the first visit after a break can be slow.
- Your keys live only in the Space's secrets, never in the code.

## Known limits

- A photo cannot confirm a diagnosis. Corns and warts are often separated in clinic by close examination.
- Only the photo is analyzed. Videos are accepted but not analyzed yet.
- Accuracy depends on the model and the photo quality. Do not use the output for medical decisions.

##Live demo: https://askderma.onrender.com/
