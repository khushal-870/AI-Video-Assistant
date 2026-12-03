
import os
from dotenv import load_dotenv

# Load API keys from .env
load_dotenv()

from core.transcriber import transcribe_all

print("===== AI Meeting Assistant: Transcription Test =====")

# Enter the WAV audio file path
audio_path = input("\nEnter WAV file path: ").strip().strip('"')

if not os.path.isfile(audio_path):
    print("Error: Audio file not found!")
    exit()

# Select transcription engine
language = input(
    "\nChoose language (english / hinglish): "
).strip().lower()

if language not in ["english", "hinglish"]:
    print("Invalid choice. Please enter english or hinglish.")
    exit()

try:
    print("\nStarting transcription...")

    transcript = transcribe_all(
        chunks=[audio_path],
        language=language
    )

    print("\n===== TRANSCRIPTION RESULT =====\n")
    print(transcript)

    # Save transcript to a text file
    with open("transcription.txt", "w", encoding="utf-8") as f:
        f.write(transcript)

    print("\nTranscript saved successfully in transcription.txt")

except Exception as e:
    print("\nTranscription failed!")
    print("Error:", e)
