import pytest
from src.nlu_engine import NLUEngine
from src.reminder_service import ReminderService
from src.weather_service import WeatherService
from src.email_service import EmailService
from src.custom_commands import CustomCommandsManager
from src.assistant import VoiceAssistant

def test_nlu_intent_parsing_fallback():
    nlu = NLUEngine(gemini_service=None)
    
    res_greeting = nlu.parse_intent("hello there")
    assert res_greeting["intent"] == "GREETING"
    
    res_time = nlu.parse_intent("what time is it right now")
    assert res_time["intent"] == "TIME_DATE"

    res_weather = nlu.parse_intent("what is the weather in London")
    assert res_weather["intent"] == "WEATHER"
    assert res_weather["parameters"].get("city") == "London"

    res_search = nlu.parse_intent("search for python tutorials")
    assert res_search["intent"] == "WEB_SEARCH"

    res_exit = nlu.parse_intent("goodbye stop assistant")
    assert res_exit["intent"] == "EXIT"

def test_reminder_duration_parser():
    reminder = ReminderService()
    
    assert reminder.parse_duration_seconds("10 seconds") == 10
    assert reminder.parse_duration_seconds("2 minutes") == 120
    assert reminder.parse_duration_seconds("1 hour") == 3600

def test_weather_mock_service():
    weather = WeatherService()
    report = weather.get_weather("Paris")
    assert "Paris" in report
    assert "Celsius" in report or "72°F" in report

def test_email_mock_service():
    email = EmailService()
    email.mock_mode = True
    success, msg = email.send_email("test@example.com", "Test Subject", "Hello body")
    assert success is True
    assert "test@example.com" in msg

def test_custom_commands():
    cmd_mgr = CustomCommandsManager()
    msg = cmd_mgr.add_command("test trigger", "speak", None, "Custom test response.")
    assert "test trigger" in msg
    
    found = cmd_mgr.find_matching_command("please run test trigger now")
    assert found is not None
    assert found["response"] == "Custom test response."

def test_assistant_handle_command():
    assistant = VoiceAssistant(text_mode=True)
    
    res_hello = assistant.handle_command("hello")
    assert res_hello["intent"] == "GREETING"
    assert "Hello" in res_hello["response"]

    res_time = assistant.handle_command("tell me the time")
    assert res_time["intent"] == "TIME_DATE"
    assert "time is" in res_time["response"]
