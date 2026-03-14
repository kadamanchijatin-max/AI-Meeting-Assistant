 AI Meeting Assistant — Automated Transcription & Summarization

An AI-powered meeting assistant that automatically processes Google Meet and Zoom recordings, transcribes conversations using OpenAI Whisper, and generates structured meeting notes using GPT and LangChain. Notes are saved locally as `.txt` files.

 Features
- **Automatic transcription** of Zoom and Google Meet recordings using Whisper
- **Structured summarization** via OpenAI GPT — summary, key decisions, action items, follow-up questions
- **n8n workflow automation** — polls for new recordings and runs the full pipeline automatically
- **Local storage** — saves timestamped meeting notes as `.txt` files

 Tools & Technologies
- Python 3
- OpenAI Whisper (Speech-to-Text)
- OpenAI API (GPT-3.5-turbo)
- LangChain
- n8n (workflow automation)

 Project Structure
```
ai-meeting-assistant/
│
├── assistant.py           # Core Python pipeline (transcribe → summarize → save)
├── n8n_workflow.json      # n8n automation workflow (import into n8n)
├── requirements.txt       # Python dependencies
├── meeting_notes/         # Output folder for saved notes (auto-created)
└── README.md
```

 How It Works

### Python Pipeline (`assistant.py`)
1. **Transcription** — Loads meeting audio (.mp3/.mp4/.wav/.m4a) and transcribes using Whisper `base` model
2. **Summarization** — Sends transcript to GPT-3.5-turbo via LangChain to extract summary, decisions, action items, and follow-up questions
3. **Saving** — Writes structured notes to `meeting_notes/YYYY-MM-DD_meeting-name.txt`

### n8n Workflow (`n8n_workflow.json`)
- Triggers every 5 minutes via Schedule Trigger
- Detects whether recording is from Zoom (via Zoom API) or Google Meet (via Google Drive API)
- Calls local Whisper endpoint for transcription
- Calls OpenAI API for summarization
- Saves output as a local `.txt` file

 How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your OpenAI API key
```bash
export OPENAI_API_KEY=your_api_key_here
```

### 3. Run on a recording
```bash
python assistant.py recordings/standup.mp4 "Daily Standup"
```

### 4. Import n8n workflow
- Open your n8n instance
- Go to **Workflows → Import**
- Upload `n8n_workflow.json`
- Add your Zoom OAuth2 and Google Drive OAuth2 credentials
- Activate the workflow

 Sample Output
```
MEETING NOTES — DAILY STANDUP
Date: March 14, 2026 at 10:30
============================================================

 SUMMARY
Quick daily sync. Team discussed sprint progress and blockers.

 KEY DECISIONS
- Feature X will be delayed by 2 days
- Code review process to be standardized

 ACTION ITEMS
- Jatin: Fix login bug by March 16
- Team: Review PR #42 before EOD

 FOLLOW-UP QUESTIONS
- Is the staging environment ready for testing?
============================================================
 FULL TRANSCRIPT
...
```
