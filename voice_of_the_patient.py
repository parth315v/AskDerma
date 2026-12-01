"""
voice_of_the_patient.py
-----------------------
STEP 2 of the app: "hearing". Converts the patient's recorded speech into text.

The browser (Gradio) records or uploads the audio and gives this module a file path.
We send the file to Groq's Whisper speech-to-text model and get the words back.
"""

import os                       # reads API key and model name from the environment

from dotenv import load_dotenv  # loads the .env file
from groq import Groq           # official Groq client

# Load the .env file once, so GROQ_API_KEY and WHISPER_MODEL are available.
load_dotenv()


def transcribe_patient_voice(audio_filepath):
    """
    Turn an audio file into text.

    Argument:
      audio_filepath : path to the audio file (e.g. .wav, .mp3, .webm)

    Returns: the transcript as a plain string.
    """
    # 1. Create the Groq connection with the key from .env.
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    # 2. Open the audio file in "rb" mode: read, binary (audio is raw bytes, not text).
    #    "with" closes the file automatically when the block ends.
    with open(audio_filepath, "rb") as audio_file:
        # 3. Send the audio to Whisper. WHISPER_MODEL can override the default model.
        result = client.audio.transcriptions.create(
            file=audio_file,
            model=os.environ.get("WHISPER_MODEL", "whisper-large-v3"),
        )

    # 4. The transcript text is stored in the .text attribute of the result.
    return result.text
