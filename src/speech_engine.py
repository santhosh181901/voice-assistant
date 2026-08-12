import io
import sys
import logging
from typing import Optional

try:
    import speech_recognition as sr
    HAS_SR = True
except ImportError:
    HAS_SR = False

try:
    import soundfile as sf
    HAS_SF = True
except ImportError:
    HAS_SF = False

# Apple Silicon (macOS arm64) fix: use native soundfile library for FLAC conversion instead of legacy x86 flac-mac executable
if HAS_SR and HAS_SF:
    def soundfile_get_flac_data(self, convert_rate=None, convert_width=None):
        wav_bytes = self.get_wav_data(convert_rate, convert_width)
        data, samplerate = sf.read(io.BytesIO(wav_bytes))
        flac_buffer = io.BytesIO()
        sf.write(flac_buffer, data, samplerate, format='FLAC')
        return flac_buffer.getvalue()
    sr.AudioData.get_flac_data = soundfile_get_flac_data

try:
    import sounddevice as sd
    import numpy as np
    HAS_SD = True
except ImportError:
    HAS_SD = False

try:
    import pyttsx3
    HAS_TTS = True
except Exception as e:
    HAS_TTS = False

from src.config import Config

logger = logging.getLogger(__name__)

class SpeechEngine:
    """Handles Speech-to-Text and Text-to-Speech operations."""

    def __init__(self, text_mode: bool = False):
        self.text_mode = text_mode
        self.tts_engine = None
        self.recognizer = None
        self.microphone = None
        self.use_sounddevice = False

        if not text_mode and HAS_TTS:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty("rate", Config.TTS_SPEECH_RATE)
                self.tts_engine.setProperty("volume", Config.TTS_VOLUME)
            except Exception as err:
                logger.warning(f"Could not initialize pyttsx3: {err}. Falling back to visual text output.")
                self.tts_engine = None

        if not text_mode and HAS_SR:
            self.recognizer = sr.Recognizer()
            try:
                self.microphone = sr.Microphone()
            except Exception as err:
                if HAS_SD:
                    self.use_sounddevice = True
                    logger.info("PyAudio unavailable; using sounddevice for microphone input.")
                else:
                    logger.warning(f"Microphone initialization failed: {err}. Speech recognition will fallback to text prompt.")
                    self.recognizer = None
                    self.microphone = None

    def speak(self, text: str, print_output: bool = True) -> None:
        """Outputs text visually and optionally via text-to-speech engine."""
        if print_output:
            print(f"Assistant: {text}")

        if not self.text_mode and self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as err:
                logger.debug(f"TTS execution error: {err}")

    def listen(self, timeout: int = 5, phrase_time_limit: int = 8) -> Optional[str]:
        """Captures audio from microphone and returns transcribed lowercased text.
        Falls back to text input prompt if mic is unavailable or in text_mode."""
        if self.text_mode or not self.recognizer or (not self.microphone and not self.use_sounddevice):
            try:
                user_input = input("\nYou: ").strip()
                return user_input.lower() if user_input else None
            except (KeyboardInterrupt, EOFError):
                return "exit"

        audio = None
        if self.use_sounddevice:
            print("\nListening... Speak into microphone!")
            try:
                sample_rate = 16000
                recording = sd.rec(int(phrase_time_limit * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
                sd.wait()
                audio = sr.AudioData(recording.tobytes(), sample_rate, 2)
            except Exception as err:
                self.speak("An error occurred while listening to the microphone.")
                logger.error(f"sounddevice recording error: {err}")
                return None
        else:
            with self.microphone as source:
                print("\nListening...")
                try:
                    audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                except sr.WaitTimeoutError:
                    self.speak("I didn't hear anything. Could you please repeat that?")
                    return None
                except Exception as err:
                    self.speak("An error occurred while listening to the microphone.")
                    logger.error(f"Mic error: {err}")
                    return None

        try:
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            self.speak("Sorry, I didn't catch that. Could you please repeat?")
            return None
        except sr.RequestError as e:
            self.speak("I'm having trouble reaching the speech recognition service.")
            logger.error(f"Speech API RequestError: {e}")
            return None

