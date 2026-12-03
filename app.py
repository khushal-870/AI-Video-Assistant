
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

import os

load_dotenv()

import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# Load Streamlit Cloud secrets if available
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

    if "GROQ_MODEL" in st.secrets:
        os.environ["GROQ_MODEL"] = st.secrets["GROQ_MODEL"]

    if "SARVAM_API_KEY" in st.secrets:
        os.environ["SARVAM_API_KEY"] = st.secrets["SARVAM_API_KEY"]

    if "SARVAM_STT_MODEL" in st.secrets:
        os.environ["SARVAM_STT_MODEL"] = st.secrets["SARVAM_STT_MODEL"]

    if "WHISPER_MODEL" in st.secrets:
        os.environ["WHISPER_MODEL"] = st.secrets["WHISPER_MODEL"]

    # NEW: YouTube cookies (optional) for the yt-dlp fallback
    if "YT_COOKIES" in st.secrets:
        os.environ["YT_COOKIES"] = st.secrets["YT_COOKIES"]

except Exception:
    pass

# Import project modules after loading environment variables

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_all_details
from core.rag_engine import build_rag_chain, ask_question

# NEW: YouTube captions (avoids the 403 download block)
import re
from youtube_transcript_api import YouTubeTranscriptApi


def get_yt_transcript(url):
    """Try to fetch YouTube captions directly. Returns None if unavailable."""
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})", url)
    if not m:
        return None
    try:
        fetched = YouTubeTranscriptApi().fetch(m.group(1), languages=["en", "hi"])
        return " ".join(s.text for s in fetched)
    except Exception:
        return None


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

:root {
    --bg: #0a0a0f;
    --surface: #111118;
    --surface2: #1a1a25;
    --border: #2a2a3a;
    --accent: #7c3aed;
    --cyan: #06b6d4;
    --text: #e8e8f0;
    --muted: #9090aa;
}

.stApp {
    background-color: var(--bg);
    color: var(--text);
}

html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace;
}

h1, h2, h3, h4 {
    font-family: 'Syne', sans-serif;
    color: var(--text);
}

[data-testid="stSidebar"] {
    background-color: var(--surface);
    border-right: 1px solid var(--border);
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 800;
    background: linear-gradient(135deg, #ffffff, #9f67ff, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    color: var(--muted);
    font-size: 0.8rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.85rem;
    font-weight: 700;
    color: #9f67ff;
    margin-bottom: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #5b21b6);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
}

.stButton > button:hover {
    border: 1px solid #9f67ff;
    color: white;
}

div[data-testid="stProgress"] > div > div > div {
    background-color: #7c3aed;
}

hr {
    border-color: var(--border);
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="hero-title" style="font-size:1.7rem">🎬 AI Video</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-sub">Meeting Intelligence</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("### Input Source")

    source = st.text_input(
    "YouTube URL",
    placeholder="Paste YouTube URL..."
    )

    uploaded_file = st.file_uploader(
        "Or upload an audio/video file",
        type=["mp3", "wav", "mp4", "m4a", "webm"]
    )

    language = st.selectbox(
        "Select Language",
        ["english", "hinglish"]
    )

    run_btn = st.button(
        "⚡ Analyse Meeting",
        use_container_width=True
    )

    st.markdown("---")

    st.markdown("### Project Modules")

    st.markdown("""
    - 🔊 Audio Processing
    - 📝 Speech Transcription
    - 🏷️ Title Generation
    - 📋 Meeting Summarisation
    - 🔍 Information Extraction
    - 🧠 RAG Chatbot
    """)


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<div class="hero-title">AI Video Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-sub">Transcribe · Summarise · Extract · Chat</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# --------------------------------------------------
# RUN PIPELINE
# --------------------------------------------------

if run_btn:

    if not source.strip() and uploaded_file is None:

        st.error("Please enter a YouTube URL or upload a file.")

    else:

        st.session_state.result = None
        st.session_state.chat_history = []

        progress = st.progress(0)
        status = st.empty()

        try:

            # STEP 1 + 2: GET TRANSCRIPT
            # (YouTube captions first, then original download + transcription)

            status.info("🔊 Getting transcript...")

            import os

            transcript = None

            if uploaded_file is None and source.strip():

                transcript = get_yt_transcript(source.strip())

            if not transcript:

                status.info("🔊 Processing audio...")

                if uploaded_file is not None:

                    os.makedirs("downloads", exist_ok=True)

                    upload_path = os.path.join(
                        "downloads",
                        os.path.basename(uploaded_file.name)
                    )

                    with open(upload_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    source_to_process = upload_path

                else:

                    source_to_process = source.strip()

                chunks = process_input(source_to_process)

                progress.progress(15)

                status.info("📝 Transcribing audio...")

                transcript = transcribe_all(chunks, language)

            if not transcript or not transcript.strip():
                raise ValueError(
                    "Transcription is empty. Please check your audio file."
                )

            progress.progress(30)


            # STEP 3: TITLE GENERATION

            status.info("🏷️ Generating meeting title...")

            title = generate_title(transcript)

            progress.progress(45)


            # STEP 4: SUMMARISATION

            status.info("📋 Generating meeting summary...")

            meeting_summary = summarize(transcript)

            progress.progress(65)


            # STEP 5: INFORMATION EXTRACTION

            status.info(
                "🔍 Extracting action items, decisions and questions..."
            )

            extraction_result = extract_all_details(transcript)

            progress.progress(80)


            # STEP 6: RAG CHATBOT

            status.info("🧠 Building RAG chatbot...")

            rag_chain = build_rag_chain(transcript)

            progress.progress(100)


            # SAVE RESULTS

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": meeting_summary,
                "extraction_result": extraction_result,
                "rag_chain": rag_chain
            }

            status.success("✅ Analysis completed successfully!")

            st.rerun()


        except Exception as e:

            status.error(f"❌ Something went wrong: {str(e)}")


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if st.session_state.result:

    result = st.session_state.result

    st.markdown("---")


    # MEETING TITLE

    st.markdown("### 📌 Meeting Title")

    with st.container(border=True):
        st.subheader(result["title"])


    # SUMMARY AND TRANSCRIPT

    col1, col2 = st.columns([3, 2], gap="medium")

    with col1:

        st.markdown("### 📋 Meeting Summary")

        with st.container(border=True):
            st.markdown(result["summary"])


    with col2:

        st.markdown("### 📝 Transcript")

        with st.expander("View Full Transcript"):
            st.text(result["transcript"])


    # INFORMATION EXTRACTION

    st.markdown("---")

    st.markdown("### 🔍 Meeting Intelligence")

    with st.container(border=True):

        st.markdown(
            "**Action Items | Key Decisions | Open Questions**"
        )

        st.markdown(result["extraction_result"])


    # --------------------------------------------------
    # RAG CHATBOT
    # --------------------------------------------------

    st.markdown("---")

    st.markdown("## 💬 Chat with Your Meeting")

    st.caption(
        "Ask questions about the video or meeting transcript."
    )


    # DISPLAY CHAT HISTORY

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


    # CHAT INPUT

    user_question = st.chat_input(
        "Ask something about your meeting..."
    )


    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)


        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    answer = ask_question(
                        result["rag_chain"],
                        user_question
                    )

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:

                    st.error(f"Chat error: {str(e)}")


    # CLEAR CHAT

    if st.session_state.chat_history:

        if st.button("🗑️ Clear Chat"):

            st.session_state.chat_history = []

            st.rerun()


# --------------------------------------------------
# EMPTY STATE
# --------------------------------------------------

else:

    st.markdown("---")

    st.markdown("")

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:5rem 1rem;
            background:#111118;
            border:1px solid #2a2a3a;
            border-radius:15px;
        ">
            <div style="font-size:4rem">🎬</div>
            <h2>Ready to Analyse</h2>
            <p style="color:#9090aa">
                Enter a YouTube URL or local file path in the sidebar
                and click Analyse Meeting to get started.
            </p>
            <p style="color:#9f67ff">
                Transcription · Summarisation · Extraction · RAG Chat
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )