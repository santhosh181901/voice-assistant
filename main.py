#!/usr/bin/env python3
"""
Main Entry Point for Advanced Voice Assistant
--------------------------------------------
Usage:
    python main.py             # Auto-detect mode (voice if mic present, else text mode)
    python main.py --voice     # Force voice microphone & TTS mode
    python main.py --text      # Force text CLI mode
    python main.py --web       # Launch Web Dashboard Server (http://127.0.0.1:8000)
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Auto-re-execute using .venv if current python environment is missing required dependencies
venv_python = Path(__file__).resolve().parent / ".venv" / "bin" / "python"
if venv_python.exists() and sys.executable != str(venv_python):
    try:
        import speech_recognition
        import sounddevice
    except ImportError:
        os.execv(str(venv_python), [str(venv_python)] + sys.argv)

from src.assistant import VoiceAssistant
from src.server import run_server

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Advanced Python Voice Assistant")
    parser.add_argument("--voice", action="store_true", help="Run in voice microphone & TTS mode")
    parser.add_argument("--text", action="store_true", help="Run in text CLI mode")
    parser.add_argument("--web", action="store_true", help="Launch Web Dashboard REST API server")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Web server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Web server port (default: 8000)")

    args = parser.parse_args()

    if args.web:
        run_server(host=args.host, port=args.port)
        return

    text_mode = args.text
    if not args.voice and not args.text:
        # Check if voice dependencies / mic are ready
        try:
            import speech_recognition as sr
            import pyttsx3
            # Check mic count
            mics = sr.Microphone.list_microphone_names()
            if not mics:
                text_mode = True
        except Exception:
            text_mode = True

    try:
        assistant = VoiceAssistant(text_mode=text_mode)
        assistant.run()
    except KeyboardInterrupt:
        print("\nExiting Voice Assistant. Goodbye!")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Fatal error running Voice Assistant: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
