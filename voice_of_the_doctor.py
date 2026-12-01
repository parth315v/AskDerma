"""
voice_of_the_doctor.py
----------------------
STEP 4 of the app: "speaking". Turns the doctor's written advice into an MP3 file.

Deepgram's text-to-speech service returns audio in small pieces (a stream).
We write those pieces to one MP3 file. The browser then plays that file.
"""

import os                       # reads API key and voice name from the environment
from pathlib import Path        # handles file paths safely on Windows, macOS, and Linux

from deepgram import DeepgramClient   # official Deepgram client
from dotenv import load_dotenv        # loads the .env file

# Load the .env file once, so DEEPGRAM_API_KEY and DEEPGRAM_TTS_MODEL are available.
load_dotenv()

# The folder that contains this file. Using it means the MP3 is always saved
# next to the project files, no matter which folder you start the app from.
BASE_DIR = Path(__file__).resolve().parent

# Default output location for the doctor's audio.
DEFAULT_OUTPUT = BASE_DIR / "doctor_response.mp3"


def convert_text_to_doctor_audio(text, output_filepath=DEFAULT_OUTPUT):
    """
    Convert text into an MP3 file.

    Arguments:
      text             : the advice to speak aloud
      output_filepath  : where to save the MP3 (defaults to doctor_response.mp3)

    Returns: the Path of the saved MP3 file.
    """
    # 1. Create the Deepgram connection using the key from .env.
    client = DeepgramClient(api_key=os.environ.get("DEEPGRAM_API_KEY"))

    # 2. Ask Deepgram to speak the text. encoding="mp3" requests an MP3 stream.
    audio = client.speak.v1.audio.generate(
        text=text,
        model=os.environ.get("DEEPGRAM_TTS_MODEL", "aura-2-thalia-en"),  # the voice to use
        encoding="mp3",
    )

    # 3. Make sure we have a Path object, then open the file for writing bytes ("wb").
    #    "wb" replaces any existing file with the same name.
    output_path = Path(output_filepath)
    with output_path.open("wb") as file:
        # 4. The audio arrives in pieces. Write each piece as it comes in.
        for chunk in audio:
            file.write(chunk)

    # 5. Give back the location so the caller can play the file.
    return output_path
