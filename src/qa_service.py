import logging
import requests
from typing import Optional
from src.gemini_service import GeminiService

logger = logging.getLogger(__name__)

# Local knowledge fallback database
KNOWLEDGE_BASE = {
    "capital of france": "The capital of France is Paris.",
    "capital of japan": "The capital of Japan is Tokyo.",
    "capital of india": "The capital of India is New Delhi.",
    "capital of usa": "The capital of the United States is Washington, D.C.",
    "who is albert einstein": "Albert Einstein was a theoretical physicist known for developing the theory of relativity.",
    "what is python": "Python is a high-level, interpreted programming language widely used for web development, AI, data analysis, and automation.",
    "speed of light": "The speed of light in a vacuum is approximately 299,792,458 meters per second.",
    "distance to moon": "The average distance from the Earth to the Moon is about 384,400 kilometers.",
}

class QAService:
    """Answers general knowledge questions using Gemini API, Wikipedia/DuckDuckGo API, or local knowledge base."""

    def __init__(self, gemini_service: Optional[GeminiService] = None):
        self.gemini_service = gemini_service or GeminiService()

    def answer_question(self, query: str) -> str:
        """Finds an answer for a general knowledge question."""
        cleaned_query = query.strip().lower()
        if not cleaned_query:
            return "What question would you like me to answer?"

        # 1. Try Gemini API
        if self.gemini_service and self.gemini_service.enabled:
            gemini_ans = self.gemini_service.ask_general_qa(query)
            if gemini_ans:
                return gemini_ans

        # 2. Try Local Knowledge Base
        for k, v in KNOWLEDGE_BASE.items():
            if k in cleaned_query:
                return v

        # 3. Try DuckDuckGo Instant Answer API
        try:
            url = f"https://api.duckduckgo.com/?q={requests.utils.quote(query)}&format=json&no_html=1&skip_disambig=1"
            res = requests.get(url, timeout=4)
            if res.status_code == 200:
                data = res.json()
                abstract = data.get("AbstractText", "").strip()
                if abstract:
                    return abstract
                answer = data.get("Answer", "").strip()
                if answer:
                    return answer
        except Exception as err:
            logger.debug(f"DuckDuckGo API query failed: {err}")

        # 4. Fallback Wikipedia search snippet
        try:
            wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(query)}"
            res = requests.get(wiki_url, timeout=4)
            if res.status_code == 200:
                data = res.json()
                extract = data.get("extract", "").strip()
                if extract:
                    # Truncate to first 2 sentences for voice suitability
                    sentences = extract.split(". ")
                    return ". ".join(sentences[:2]) + "."
        except Exception as err:
            logger.debug(f"Wikipedia API query failed: {err}")

        return f"I don't have a specific answer for '{query}' in my offline database. You can try searching the web!"
