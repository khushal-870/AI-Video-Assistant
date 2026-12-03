
import yt_dlp
from pydub import AudioSegment
import os

DOWNLOAD_DIR = "downloads"

# Audio settings for Whisper
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_MINUTES = 10

os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def _get_cookie_file():
    """Return a cookies.txt path if available (secret YT_COOKIES or local file)."""
    cookies_text = os.getenv("YT_COOKIES")
    if cookies_text:
        path = os.path.join(DOWNLOAD_DIR, "yt_cookies.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(cookies_text)
        return path
    if os.path.isfile("cookies.txt"):
        return "cookies.txt"
    return None


def download_youtube_audio(url: str) -> str:

    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,

        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],

        "postprocessor_args": [
            "-ac", "1",
            "-ar", "16000"
        ],

        "noplaylist": True,

        # Add these two lines here
        "extractor_retries": 3,
        "retries": 3,

        # NEW: helps avoid HTTP 403 on cloud servers
        "http_headers": {"User-Agent": "Mozilla/5.0"},
    }

    # NEW: use YouTube cookies if provided
    cookie_file = _get_cookie_file()
    if cookie_file:
        ydl_opts["cookiefile"] = cookie_file

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

        # Get the final filename after FFmpeg conversion
        filename = ydl.prepare_filename(info)
        wav_path = os.path.splitext(filename)[0] + ".wav"

    if not os.path.exists(wav_path):
        raise FileNotFoundError(
            f"Downloaded WAV file not found: {wav_path}"
        )

    return wav_path


def convert_to_wav(input_path: str) -> str:
    """Convert an audio/video file into 16 kHz mono WAV."""

    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"File not found: {input_path}")

    output_path = os.path.splitext(input_path)[0] + "_converted.wav"

    audio = AudioSegment.from_file(input_path)

    audio = audio.set_channels(CHANNELS)
    audio = audio.set_frame_rate(SAMPLE_RATE)

    audio.export(output_path, format="wav")

    return output_path


def chunk_audio(
    wav_path: str,
    chunk_minutes: int = CHUNK_MINUTES
) -> list:
    """Split WAV audio into smaller chunks."""

    if not os.path.isfile(wav_path):
        raise FileNotFoundError(f"Audio file not found: {wav_path}")

    if chunk_minutes <= 0:
        raise ValueError("chunk_minutes must be greater than zero.")

    audio = AudioSegment.from_wav(wav_path)

    chunk_ms = chunk_minutes * 60 * 1000

    chunks = []

    base_name = os.path.splitext(wav_path)[0]

    for i, start in enumerate(range(0, len(audio), chunk_ms)):

        chunk = audio[start:start + chunk_ms]

        chunk_path = f"{base_name}_chunk_{i}.wav"

        chunk.export(chunk_path, format="wav")

        chunks.append(chunk_path)

    return chunks


def process_input(source: str) -> list:
    """Process YouTube URL or local audio/video file."""

    if not source or not source.strip():
        raise ValueError("Please provide a valid URL or file path.")

    if source.startswith(("http://", "https://")):

        print("Detected YouTube URL. Downloading audio...")

        wav_path = download_youtube_audio(source)

    else:

        print("Detected local file. Converting to WAV...")

        wav_path = convert_to_wav(source)

    print("Chunking audio...")

    chunks = chunk_audio(wav_path)

    print(f"Audio ready — {len(chunks)} chunk(s) created.")

    return chunks