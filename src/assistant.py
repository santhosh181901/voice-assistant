import datetime
import webbrowser
import sys
import logging
from typing import Dict, Any, Optional

from src.speech_engine import SpeechEngine
from src.gemini_service import GeminiService
from src.nlu_engine import NLUEngine
from src.weather_service import WeatherService
from src.email_service import EmailService
from src.reminder_service import ReminderService
from src.qa_service import QAService
from src.custom_commands import CustomCommandsManager

logger = logging.getLogger(__name__)

class VoiceAssistant:
    """Main Voice Assistant orchestrator connecting speech audio, NLU, and feature modules."""

    def __init__(self, text_mode: bool = False):
        self.text_mode = text_mode
        self.speech_engine = SpeechEngine(text_mode=text_mode)
        self.gemini_service = GeminiService()
        self.nlu_engine = NLUEngine(gemini_service=self.gemini_service)
        self.weather_service = WeatherService()
        self.email_service = EmailService()
        self.reminder_service = ReminderService(callback_func=self.speak)
        self.qa_service = QAService(gemini_service=self.gemini_service)
        self.custom_commands = CustomCommandsManager()

    def speak(self, text: str) -> None:
        """Sends spoken response via SpeechEngine."""
        self.speech_engine.speak(text)

    def handle_command(self, user_input: str) -> Dict[str, Any]:
        """Processes user input, resolves intent, executes action, and returns response metadata."""
        if not user_input or not user_input.strip():
            return {"status": "empty", "response": "", "intent": "NONE"}

        user_input_clean = user_input.strip()

        # Check for Custom Commands first
        custom_cmd = self.custom_commands.find_matching_command(user_input_clean)
        if custom_cmd:
            response_text = self.custom_commands.execute_command(custom_cmd)
            self.speak(response_text)
            return {
                "status": "success",
                "intent": "CUSTOM_COMMAND",
                "response": response_text,
                "command": custom_cmd
            }

        # Parse Intent via NLU Engine
        nlu_result = self.nlu_engine.parse_intent(user_input_clean)
        intent = nlu_result.get("intent", "UNKNOWN")
        params = nlu_result.get("parameters", {})

        response_text = ""

        if intent == "GREETING":
            response_text = "Hello! It's great to hear from you. How can I help you today?"
            self.speak(response_text)

        elif intent == "TIME_DATE":
            now = datetime.datetime.now()
            current_time = now.strftime("%I:%M %p")
            current_date = now.strftime("%A, %B %d, %Y")
            response_text = f"The current time is {current_time}, and today's date is {current_date}."
            self.speak(response_text)

        elif intent == "WEATHER":
            city = params.get("city", "New York")
            response_text = self.weather_service.get_weather(city)
            self.speak(response_text)

        elif intent == "SEND_EMAIL":
            recipient = params.get("recipient", "")
            if not recipient:
                self.speak("Who would you like to send an email to?")
                recipient_input = self.speech_engine.listen()
                if recipient_input:
                    recipient = recipient_input.strip()

            if recipient:
                self.speak("What is the subject of your email?")
                subject = self.speech_engine.listen() or "Voice Note"
                self.speak("What should the message body say?")
                body = self.speech_engine.listen() or "Sent via Voice Assistant"

                success, status_msg = self.email_service.send_email(recipient, subject, body)
                response_text = status_msg
                self.speak(response_text)
            else:
                response_text = "Email cancelled. No recipient specified."
                self.speak(response_text)

        elif intent == "SET_REMINDER":
            task = params.get("task", "Reminder")
            duration_text = params.get("duration_text", user_input_clean)
            seconds = self.reminder_service.parse_duration_seconds(duration_text)

            if not seconds:
                seconds = 10  # default 10 seconds fallback

            response_text = self.reminder_service.set_reminder(task, seconds)
            self.speak(response_text)

        elif intent == "WEB_SEARCH":
            query = params.get("query", "")
            if not query:
                self.speak("What would you like me to search for?")
                query = self.speech_engine.listen() or ""

            if query:
                response_text = f"Searching the web for {query}."
                self.speak(response_text)
                url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
                webbrowser.open(url)
            else:
                response_text = "Search cancelled."

        elif intent == "GENERAL_QA":
            query = params.get("query", user_input_clean)
            response_text = self.qa_service.answer_question(query)
            self.speak(response_text)

        elif intent == "EXIT":
            response_text = "Goodbye! Have a great day."
            self.speak(response_text)
            return {"status": "exit", "intent": "EXIT", "response": response_text}

        else:
            # Fallback to QA or Web Search prompt
            response_text = self.qa_service.answer_question(user_input_clean)
            self.speak(response_text)

        return {
            "status": "success",
            "intent": intent,
            "response": response_text,
            "parameters": params
        }

    def run(self) -> None:
        """Starts the interactive CLI voice or text loop."""
        mode_str = "Text CLI mode" if self.text_mode else "Voice mode"
        self.speak(f"Voice Assistant initialized in {mode_str}. Ask me anything or say 'exit' to quit.")

        running = True
        while running:
            user_input = self.speech_engine.listen()
            if user_input is None:
                continue

            result = self.handle_command(user_input)
            if result.get("status") == "exit":
                running = False
