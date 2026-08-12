import json
import logging
from typing import Dict, Any, Optional
from src.config import Config

logger = logging.getLogger(__name__)

class GeminiService:
    """Service wrapper for Google Gemini API for NLU intent parsing and QA."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.GEMINI_API_KEY
        self.client = None
        self.enabled = False

        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
                self.enabled = True
                logger.info("Gemini SDK (google-genai) initialized successfully.")
            except ImportError:
                try:
                    import google.generativeai as genai_old
                    genai_old.configure(api_key=self.api_key)
                    self.client = genai_old.GenerativeModel('gemini-2.5-flash')
                    self.enabled = True
                    logger.info("Gemini legacy SDK (google-generativeai) initialized successfully.")
                except Exception as e:
                    logger.warning(f"Could not initialize Gemini SDK: {e}")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini client: {e}")

    def parse_intent(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Uses Gemini to parse user intent and extract slots into JSON."""
        if not self.enabled or not self.client:
            return None

        prompt = f"""You are an NLU intent classifier for a voice assistant.
Classify the following spoken input into one of these intents:
- GREETING
- TIME_DATE
- WEB_SEARCH (extract "query")
- WEATHER (extract "city")
- SEND_EMAIL (extract "recipient", "subject", "body")
- SET_REMINDER (extract "task", "seconds")
- GENERAL_QA (extract "query")
- CUSTOM_COMMAND (extract "command")
- EXIT
- UNKNOWN

Input: "{user_input}"

Respond ONLY with a valid JSON object in this format:
{{
  "intent": "<INTENT_NAME>",
  "parameters": {{ ... extracted fields ... }},
  "confidence": 0.95
}}
"""
        try:
            if hasattr(self.client, 'models'):
                # New google-genai SDK
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                text = response.text.strip()
            else:
                # Legacy SDK
                response = self.client.generate_content(prompt)
                text = response.text.strip()

            # Clean JSON formatting block if present
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]

            result = json.loads(text.strip())
            return result
        except Exception as err:
            logger.warning(f"Gemini NLU intent parsing failed: {err}")
            return None

    def ask_general_qa(self, query: str) -> Optional[str]:
        """Queries Gemini for general knowledge questions with concise spoken responses."""
        if not self.enabled or not self.client:
            return None

        prompt = f"Answer the following question concisely in 1-3 sentences suitable for a voice assistant to read aloud:\nQuestion: {query}"

        try:
            if hasattr(self.client, 'models'):
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                return response.text.strip()
            else:
                response = self.client.generate_content(prompt)
                return response.text.strip()
        except Exception as err:
            logger.warning(f"Gemini General QA failed: {err}")
            return None
