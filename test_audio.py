
from utils.audio_processor import download_youtube_audio

url = input("Enter YouTube URL: ")

print("\nDownloading audio...")

try:
    audio_path = download_youtube_audio(url)

    print("\nAudio downloaded successfully!")
    print("Saved at:", audio_path)

except Exception as e:
    print("\nError:", e)
