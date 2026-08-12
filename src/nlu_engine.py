import re
import logging
from typing import Dict, Any, Optional
from src.gemini_service import GeminiService

logger = logging.getLogger(__name__)

# Basic fallback tokenizer
def simple_tokenize(text: str):
    return re.findall(r'\b\w+\b', text.lower())

class NLUEngine:
    """Natural Language Understanding engine combining Gemini API with NLTK & regex fallback."""

    def __init__(self, gemini_service: Optional[GeminiService] = None):
        self.gemini_service = gemini_service or GeminiService()

    def parse_intent(self, text: str) -> Dict[str, Any]:
        """Parses natural language text into intent and parameters."""
        cleaned_text = text.strip()
        if not cleaned_text:
            return {"intent": "UNKNOWN", "parameters": {}, "confidence": 0.0}

        # 1. Try Gemini API for smart intent parsing
        if self.gemini_service and self.gemini_service.enabled:
            gemini_parsed = self.gemini_service.parse_intent(cleaned_text)
            if gemini_parsed and gemini_parsed.get("intent") in (
                "GREETING", "TIME_DATE", "WEB_SEARCH", "WEATHER",
                "SEND_EMAIL", "SET_REMINDER", "GENERAL_QA", "CUSTOM_COMMAND", "EXIT"
            ):
                return gemini_parsed

        # 2. Rule-Based & Regex NLP Fallback
        lower_text = cleaned_text.lower()
        tokens = simple_tokenize(lower_text)

        # EXIT intent
        if any(w in lower_text for w in ["exit", "quit", "goodbye", "stop assistant", "shut down", "bye"]):
            return {"intent": "EXIT", "parameters": {}, "confidence": 0.99}

        # GREETING intent
        if any(w in lower_text for w in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]):
            return {"intent": "GREETING", "parameters": {}, "confidence": 0.95}

        # TIME_DATE intent
        if any(w in lower_text for w in ["time", "date", "clock", "today's date", "what day"]):
            return {"intent": "TIME_DATE", "parameters": {}, "confidence": 0.95}

        # WEATHER intent
        weather_match = re.search(r"(?:weather|temperature|forecast|rain)\s+(?:in|for|at)?\s*([a-zA-Z\s]+)?", lower_text)
        if "weather" in lower_text or "temperature" in lower_text or "forecast" in lower_text:
            city = "New York"
            if weather_match and weather_match.group(1):
                raw_city = weather_match.group(1).strip()
                raw_city = re.sub(r"\b(today|tomorrow|now|like|is|it)\b", "", raw_city).strip()
                if raw_city:
                    city = raw_city.title()
            return {"intent": "WEATHER", "parameters": {"city": city}, "confidence": 0.90}

        # SEND_EMAIL intent
        if "email" in lower_text or "mail" in lower_text or "send a message to" in lower_text:
            email_match = re.search(r"(\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b)", text)
            recipient = email_match.group(1) if email_match else ""
            return {
                "intent": "SEND_EMAIL",
                "parameters": {"recipient": recipient, "subject": "Voice Note", "body": text},
                "confidence": 0.90
            }

        # SET_REMINDER intent
        if "remind" in lower_text or "timer" in lower_text or "alarm" in lower_text:
            task = text
            remind_match = re.search(r"remind me (?:to|that)?\s*(.*?)(?:in|\b\d|\b$)", lower_text)
            if remind_match and remind_match.group(1):
                task = remind_match.group(1).strip()

            return {
                "intent": "SET_REMINDER",
                "parameters": {"task": task, "duration_text": text},
                "confidence": 0.90
            }

        # WEB_SEARCH intent
        for trigger in ["search for", "search", "look up", "google"]:
            if trigger in lower_text:
                query = lower_text.split(trigger, 1)[1].strip()
                return {"intent": "WEB_SEARCH", "parameters": {"query": query}, "confidence": 0.95}

        # GENERAL_QA intent
        if any(lower_text.startswith(kw) for kw in ["who ", "what ", "where ", "why ", "how ", "tell me about"]):
            return {"intent": "GENERAL_QA", "parameters": {"query": text}, "confidence": 0.85}

        return {"intent": "UNKNOWN", "parameters": {"raw_text": text}, "confidence": 0.50}
