# Advanced Python Voice Assistant (Gemini Powered)

An intelligent, extensible Python voice assistant that listens to spoken commands, parses natural language intent using **Gemini AI** and **NLTK**, and responds with spoken text, web actions, weather updates, email dispatch, background timed reminders, and customizable triggers.

---

## 🌟 Feature Checklist

### Beginner Tier
- [x] **Microphone Voice Input**: Captures audio via `speech_recognition` library.
- [x] **Predefined Greeting**: Responds to "Hello" and greetings with friendly audio/text response.
- [x] **Time & Date**: Spoken report of current time and date.
- [x] **Web Search**: Opens web browser to Google search queries specified by voice.
- [x] **Graceful Error Handling**: Prompts user to repeat when speech is unintelligible or timing out.
- [x] **Text-to-Speech (TTS)**: Spoken audio feedback using `pyttsx3` and browser Web Speech API.

### Advanced Tier
- [x] **Natural Language Understanding (NLU)**: Intent classification and parameter extraction powered by **Gemini API** (`gemini-2.5-flash`) with **NLTK** tokenization & regex fallback.
- [x] **Voice Email Dispatch (`smtplib`)**: Compose and send emails via voice command with MIME support and safe mock logging mode.
- [x] **Background Timed Reminders**: Parse natural language durations ("remind me in 10 seconds", "in 5 minutes") and trigger audible alerts + notifications.
- [x] **Live Weather Updates**: OpenWeatherMap API integration for real-time temperature, condition, and humidity reports (with offline fallback).
- [x] **General Knowledge QA**: Conversational answer engine using Gemini AI, Wikipedia API, and DuckDuckGo Instant Answers.
- [x] **Custom Commands Config**: Add custom voice triggers and actions via `custom_commands.json` or live voice/web prompts.
- [x] **Interactive Web Dashboard**: Glassmorphism UI with real-time mic visualizer, live activity log, weather widget, reminder manager, and custom command editor.
- [x] **Privacy Documentation**: Comprehensive breakdown of data processing, microphone retention, and cloud API safety.

---

## 🛠️ Technology Stack

- **Python 3.10+**
- **Speech Recognition**: `speech_recognition` (PyAudio)
- **Text-to-Speech**: `pyttsx3`
- **AI / NLU Engine**: `google-genai` (Gemini API) & `nltk`
- **Weather & Web APIs**: `requests`, `webbrowser`, OpenWeatherMap, Wikipedia, DuckDuckGo
- **Email**: `smtplib`, `email.mime`
- **Web Dashboard**: Vanilla HTML5, CSS3 (Glassmorphism), JavaScript (Web Speech API), Python `http.server` REST API

---

## 🚀 Quick Start & Setup

### 1. Clone & Setup Virtual Environment

```bash
cd /path/to/voice
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` to set your API keys:

```env
# Gemini API Key (for smart NLU & QA)
GEMINI_API_KEY=your_gemini_api_key_here

# OpenWeatherMap API Key (for live weather)
OPENWEATHER_API_KEY=your_openweather_api_key_here

# Email / SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
DEFAULT_SENDER_EMAIL=your_email@gmail.com

# Mock Email Mode (set to 'true' for safe testing without sending real emails)
MOCK_EMAIL=true
```

---

## 💻 Execution Modes

### 1. Interactive Web Dashboard (Recommended)

Launch the visual web interface with real-time audio wave visualizer:

```bash
python main.py --web
```
Open **http://127.0.0.1:8000** in your browser.

### 2. Voice Microphone Mode

Run directly in terminal with microphone input and `pyttsx3` text-to-speech output:

```bash
python main.py --voice
```

### 3. Text CLI Fallback Mode

Run in text input mode (useful for quiet environments or testing):

```bash
python main.py --text
```

---

## ⚙️ Custom Commands (`custom_commands.json`)

Define custom triggers and actions in `custom_commands.json`:

```json
[
  {
    "trigger": "open github",
    "action": "open_url",
    "target": "https://github.com",
    "response": "Opening GitHub for you."
  },
  {
    "trigger": "tell me a joke",
    "action": "speak",
    "target": null,
    "response": "Why do programmers prefer dark mode? Because light attracts bugs!"
  }
]
```

---

## 🔒 Privacy Considerations

When using this Voice Assistant, here is how your data is handled:

1. **Microphone Audio**:
   - Audio is recorded **only** when active listening is triggered.
   - Microphone audio is converted to raw PCM in memory and processed locally using the `speech_recognition` library.
   - No audio files are saved or stored permanently on disk.

2. **Speech Recognition Transcripts**:
   - Audio snippets captured during voice recognition are sent to Google's public Speech Recognition endpoint (`recognize_google`) or browser Web Speech API for transcription.
   - Transcripts are processed transiently to resolve intents and execute commands.

3. **Gemini API & Cloud Processing**:
   - If `GEMINI_API_KEY` is provided, text transcripts are sent over HTTPS to Google Gemini API servers (`gemini-2.5-flash`) solely for intent classification and answering general knowledge questions.
   - If no Gemini API key is configured, all intent classification runs **100% locally** using NLTK and regular expressions.

4. **Email Credentials Security**:
   - SMTP credentials in `.env` are stored locally on your machine and never transmitted to external services except directly to your configured SMTP server.
   - `MOCK_EMAIL=true` is enabled by default to prevent accidental dispatches during demoing.

---

## 🧪 Testing

Run unit tests with pytest:

```bash
pytest tests/
```
