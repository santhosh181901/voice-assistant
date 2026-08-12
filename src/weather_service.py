import logging
import requests
from typing import Dict, Any
from src.config import Config

logger = logging.getLogger(__name__)

class WeatherService:
    """Fetches live weather reports from OpenWeatherMap or provides simulated weather responses."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.OPENWEATHER_API_KEY

    def get_weather(self, city: str = "New York") -> str:
        """Fetches current weather for a city and formats a spoken message."""
        city = city.strip() if city else "New York"

        if Config.MOCK_WEATHER or not self.api_key:
            return self._get_mock_weather(city)

        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}&units=metric"
        try:
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                data: Dict[str, Any] = res.json()
                temp = round(data["main"]["temp"])
                description = data["weather"][0]["description"]
                humidity = data["main"]["humidity"]
                city_name = data.get("name", city)
                return f"In {city_name}, it is currently {temp} degrees Celsius with {description}. Humidity is at {humidity}%."
            elif res.status_code == 404:
                return f"Sorry, I couldn't find weather data for {city}."
            else:
                logger.warning(f"Weather API returned status code {res.status_code}")
                return self._get_mock_weather(city)
        except Exception as err:
            logger.error(f"Weather request error: {err}")
            return self._get_mock_weather(city)

    def _get_mock_weather(self, city: str) -> str:
        """Fallback mock weather when offline or no API key provided."""
        return f"[Demo Mode] Weather in {city.capitalize()}: 22°C (72°F) with partly cloudy skies and a light breeze."
