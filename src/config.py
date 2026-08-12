import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file
dotenv_path = BASE_DIR / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path)

class Config:
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()

    # SMTP Email Configuration
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    DEFAULT_SENDER_EMAIL = os.getenv("DEFAULT_SENDER_EMAIL", os.getenv("SMTP_USERNAME", ""))
    MOCK_EMAIL = os.getenv("MOCK_EMAIL", "true").lower() in ("true", "1", "yes")

    # Weather settings
    MOCK_WEATHER = os.getenv("MOCK_WEATHER", "false").lower() in ("true", "1", "yes")

    # Path to custom commands JSON
    CUSTOM_COMMANDS_FILE = BASE_DIR / "custom_commands.json"

    # Speech Synthesis settings
    TTS_SPEECH_RATE = int(os.getenv("TTS_SPEECH_RATE", "175"))
    TTS_VOLUME = float(os.getenv("TTS_VOLUME", "1.0"))

    # Server settings
    WEB_HOST = os.getenv("WEB_HOST", "127.0.0.1")
    WEB_PORT = int(os.getenv("WEB_PORT", "8000"))
