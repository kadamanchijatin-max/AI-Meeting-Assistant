import os
import whisper
import openai
from datetime import datetime
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

# -------------------------------------------------------
# AI Meeting Assistant
# Records audio, transcribes using Whisper, summarizes
# using OpenAI + LangChain, saves notes locally
# Supports: Google Meet, Zoom
# -------------------------------------------------------

# --- Configuration ---
openai.api_key = os.getenv("OPENAI_API_KEY")
NOTES_DIR = "meeting_notes"
os.makedirs(NOTES_DIR, exist_ok=True)

# --- Step 1: Transcribe Audio using Whisper ---
def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribes meeting audio using OpenAI Whisper (local model).
    Supports .mp3, .mp4, .wav, .m4a formats (from Zoom/Google Meet recordings).
    """
    print(f"Transcribing audio: {audio_file_path}")
    model = whisper.load_model("base")
    result = model.transcribe(audio_file_path)
    transcript = result["text"]
    print(f"Transcription complete. ({len(transcript.split())} words)")
    return transcript

# --- Step 2: Summarize Transcript using LangChain + OpenAI ---
def summarize_transcript(transcript: str) -> dict:
    """
    Uses LangChain + GPT to extract:
    - Meeting summary
    - Key decisions made
    - Action items with owners
    - Follow-up questions
    """
    print("Summarizing transcript...")
    llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0.3)

    system_prompt = """You are an expert meeting assistant. 
    Given a meeting transcript, extract the following in a structured format:
    1. SUMMARY: A concise 3-5 sentence summary of the meeting
    2. KEY DECISIONS: Bullet points of decisions made
    3. ACTION ITEMS: Each action item with the responsible person and deadline if mentioned
    4. FOLLOW-UP QUESTIONS: Any unresolved questions that need follow-up
    
    Format your response clearly with these exact headers."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Here is the meeting transcript:\n\n{transcript}")
    ]

    response = llm(messages)
    raw_output = response.content

    # Parse sections
    sections = {
        "summary": "",
        "key_decisions": "",
        "action_items": "",
        "follow_up": ""
    }

    current_section = None
    for line in raw_output.split("\n"):
        if "SUMMARY" in line.upper():
            current_section = "summary"
        elif "KEY DECISIONS" in line.upper():
            current_section = "key_decisions"
        elif "ACTION ITEMS" in line.upper():
            current_section = "action_items"
        elif "FOLLOW-UP" in line.upper():
            current_section = "follow_up"
        elif current_section:
            sections[current_section] += line + "\n"

    return sections

# --- Step 3: Save Notes Locally ---
def save_meeting_notes(transcript: str, summary: dict, meeting_name: str = "meeting"):
    """
    Saves the full transcript and structured summary as a .txt file locally.
    Filename format: YYYY-MM-DD_meeting-name.txt
    """
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"{timestamp}_{meeting_name.replace(' ', '-')}.txt"
    filepath = os.path.join(NOTES_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"MEETING NOTES — {meeting_name.upper()}\n")
        f.write(f"Date: {datetime.now().strftime('%B %d, %Y at %H:%M')}\n")
        f.write("=" * 60 + "\n\n")

        f.write("📋 SUMMARY\n")
        f.write("-" * 40 + "\n")
        f.write(summary["summary"].strip() + "\n\n")

        f.write("✅ KEY DECISIONS\n")
        f.write("-" * 40 + "\n")
        f.write(summary["key_decisions"].strip() + "\n\n")

        f.write("📌 ACTION ITEMS\n")
        f.write("-" * 40 + "\n")
        f.write(summary["action_items"].strip() + "\n\n")

        f.write("❓ FOLLOW-UP QUESTIONS\n")
        f.write("-" * 40 + "\n")
        f.write(summary["follow_up"].strip() + "\n\n")

        f.write("=" * 60 + "\n")
        f.write("📝 FULL TRANSCRIPT\n")
        f.write("-" * 40 + "\n")
        f.write(transcript.strip() + "\n")

    print(f"Meeting notes saved: {filepath}")
    return filepath

# --- Main ---
def process_meeting(audio_path: str, meeting_name: str = "meeting"):
    """
    Full pipeline:
    1. Transcribe audio (from Zoom/Google Meet recording)
    2. Summarize with GPT
    3. Save notes locally
    """
    print(f"\n🎙️ AI Meeting Assistant — Processing: {meeting_name}")
    print("=" * 50)

    transcript = transcribe_audio(audio_path)
    summary = summarize_transcript(transcript)
    notes_path = save_meeting_notes(transcript, summary, meeting_name)

    print(f"\n✅ Done! Notes saved to: {notes_path}")
    return notes_path

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python assistant.py <audio_file_path> [meeting_name]")
        print("Example: python assistant.py recordings/standup.mp4 'Daily Standup'")
        sys.exit(1)

    audio_file = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "meeting"
    process_meeting(audio_file, name)
