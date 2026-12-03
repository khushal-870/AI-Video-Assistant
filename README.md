# 🎬 AI Video Assistant – Meeting Intelligence

An AI-powered Video and Meeting Assistant that transforms YouTube videos and audio recordings into meaningful insights. It automatically transcribes conversations, generates meeting summaries, extracts important information, and allows users to interact with their meeting transcripts through an AI-powered chatbot.

## 🚀 Live Demo

**Try the application here:**

🔗 [AI Video Assistant – Live Application](https://ai-video-assistant-ulgy2vuiemnyls6tcv6zc7.streamlit.app/)

## ✨ Features

- **Audio & Video Processing:** Process YouTube videos and local audio/video files.
- **Speech-to-Text Transcription:** Convert audio into text using OpenAI Whisper and Sarvam AI.
- **Language Support:** Supports English and Hinglish transcription workflows.
- **AI Meeting Summarization:** Generate concise and structured meeting summaries.
- **Automatic Title Generation:** Generate professional titles based on meeting content.
- **Action Item Extraction:** Identify tasks, owners, and deadlines from conversations.
- **Key Decision Extraction:** Automatically identify important meeting decisions.
- **Open Questions Extraction:** Find unresolved questions and follow-up points.
- **RAG-Based Chatbot:** Ask questions about meeting transcripts and receive context-based answers.
- **Interactive Web Interface:** Easy-to-use interface built with Streamlit.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| OpenAI Whisper | Speech-to-text transcription |
| Sarvam AI | Hinglish speech processing |
| Groq API | Large Language Model inference |
| LangChain | LLM orchestration and RAG pipeline |
| ChromaDB | Vector database |
| Hugging Face Embeddings | Text embeddings |
| FFmpeg | Audio and video processing |
| yt-dlp | YouTube audio downloading |

## 🏗️ Project Structure

```text
AI-Video-Assistant/
│
├── core/
│   ├── extractor.py
│   ├── rag_engine.py
│   ├── summarizer.py
│   ├── transcriber.py
│   └── vector_store.py
│
├── utils/
│   └── audio_processor.py
│
├── downloads/
│
├── app.py
├── main.py
├── requirements.txt
├── packages.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/khushal-870/AI-Video-Assistant.git
```

### 2. Navigate to the Project Directory

```bash
cd AI-Video-Assistant
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment (Windows)

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Install FFmpeg

Install FFmpeg separately and ensure it is available in your system PATH.

For Windows, you can use:

```powershell
winget install --id Gyan.FFmpeg.Shared -e
```

### 7. Configure API Keys

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b

SARVAM_API_KEY=your_sarvam_api_key
SARVAM_STT_MODEL=saaras:v4

WHISPER_MODEL=base
```

Replace the placeholder values with your actual API keys.

**Important:** Never upload your `.env` file or API keys to GitHub.

### 8. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧠 How It Works

1. The user provides a YouTube URL or an audio/video input.
2. The audio processor downloads or prepares the audio and splits it into manageable chunks.
3. The transcription module converts speech into text using Whisper or Sarvam AI.
4. The summarization module generates a meeting title and structured summary using Groq-powered LLMs.
5. The extraction module identifies action items, key decisions, and open questions.
6. The transcript is converted into embeddings and stored in ChromaDB.
7. The RAG chatbot retrieves relevant transcript context and answers user questions.

## 🔐 Environment Variables

The application requires API credentials for its external AI services:

- `GROQ_API_KEY`
- `SARVAM_API_KEY`

Additional model configuration variables can be found in the `.env` example above.

## 🌐 Deployment

The application is deployed using **Streamlit Community Cloud**.

🔗 **Live Application:** https://ai-video-assistant-ulgy2vuiemnyls6tcv6zc7.streamlit.app/

## 👨‍💻 Author

**Khushal Bhatia**

B.Tech Computer Science Engineering Student

Interested in Artificial Intelligence, Machine Learning, Generative AI, and Data Science.

---

⭐ If you find this project useful, consider giving the repository a star!
