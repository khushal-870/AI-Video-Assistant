
from dotenv import load_dotenv

load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_all_details
from core.rag_engine import build_rag_chain, ask_question


def run_pipeline(source: str, language: str = "english") -> dict:

    print("\nStarting AI Video Assistant...")
    print("\n[1/7] Processing audio...")

    chunks = process_input(source)

    print(f"Audio processed successfully! Total chunks: {len(chunks)}")

    print("\n[2/7] Transcribing audio...")

    transcript = transcribe_all(chunks, language)

    if not transcript.strip():
        raise ValueError("Transcription is empty. Cannot continue.")

    print("\nTranscription completed!")
    print(f"\nRaw transcription (first 300 characters):\n{transcript[:300]}")

    print("\n[3/7] Generating meeting title...")

    title = generate_title(transcript)

    print("\n[4/7] Generating meeting summary...")

    summary = summarize(transcript)

    print("\n[5/7] Extracting action items, decisions and questions...")

    extraction_result = extract_all_details(transcript)

    print("\n[6/7] Building RAG chatbot...")

    rag_chain = build_rag_chain(transcript)

    print("\nAI Meeting Assistant pipeline completed successfully!")

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "extraction_result": extraction_result,
        "rag_chain": rag_chain,
    }


if __name__ == "__main__":

    try:

        source = input("\nEnter YouTube URL or local file path: ").strip().strip('"')

        language = input(
            "Video is in which Language (english/hinglish): "
        ).strip().lower() or "english"

        if language not in ["english", "hinglish"]:
            raise ValueError("Please select english or hinglish.")

        result = run_pipeline(source, language)

        print("\n" + "=" * 60)

        print(f"MEETING TITLE:\n{result['title']}")

        print(f"\nMEETING SUMMARY:\n{result['summary']}")

        print(f"\nACTION ITEMS, KEY DECISIONS & OPEN QUESTIONS:\n")
        print(result["extraction_result"])

        print("=" * 60)

        # Chat with meeting using RAG

        print("\nChat with your meeting (type 'exit' to quit)\n")

        rag_chain = result["rag_chain"]

        while True:

            question = input("You: ").strip()

            if question.lower() in ["exit", "quit", "q"]:
                print("\nGoodbye!")
                break

            if not question:
                continue

            answer = ask_question(rag_chain, question)

            print(f"\nAssistant: {answer}\n")

    except Exception as e:
        print(f"\nError occurred: {e}")
