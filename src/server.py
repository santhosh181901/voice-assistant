import json
import logging
import urllib.parse
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Dict, Any

from src.config import Config
from src.assistant import VoiceAssistant

logger = logging.getLogger(__name__)

# Web root directory
WEB_DIR = Path(__file__).resolve().parent.parent / "web"

# Global assistant instance for server session
assistant_instance: VoiceAssistant = None

def get_assistant() -> VoiceAssistant:
    global assistant_instance
    if assistant_instance is None:
        assistant_instance = VoiceAssistant(text_mode=True)
    return assistant_instance

class VoiceAssistantRequestHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Clean logging output
        logger.info("%s - - [%s] %s" % (self.address_string(), self.log_date_time_string(), format%args))

    def _send_json(self, data: Dict[str, Any], status: int = 200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path, content_type: str):
        if not file_path.exists():
            self.send_error(404, "File Not Found")
            return
        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        assistant = get_assistant()

        if path == "/":
            self._send_file(WEB_DIR / "index.html", "text/html; charset=utf-8")
        elif path == "/style.css":
            self._send_file(WEB_DIR / "style.css", "text/css")
        elif path == "/app.js":
            self._send_file(WEB_DIR / "app.js", "application/javascript")

        elif path == "/api/status":
            self._send_json({
                "status": "online",
                "gemini_enabled": assistant.gemini_service.enabled,
                "text_mode": assistant.text_mode,
                "active_reminders": assistant.reminder_service.get_active_reminders(),
                "custom_commands_count": len(assistant.custom_commands.commands)
            })

        elif path == "/api/weather":
            city = query.get("city", ["New York"])[0]
            weather_text = assistant.weather_service.get_weather(city)
            self._send_json({"city": city, "weather": weather_text})

        elif path == "/api/reminders":
            self._send_json({"reminders": assistant.reminder_service.get_active_reminders()})

        elif path == "/api/custom-commands":
            self._send_json({"commands": assistant.custom_commands.commands})

        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b"{}"

        try:
            body = json.loads(post_data.decode("utf-8"))
        except Exception:
            body = {}

        assistant = get_assistant()

        if path == "/api/command":
            text = body.get("command", "")
            result = assistant.handle_command(text)
            self._send_json(result)

        elif path == "/api/weather":
            city = body.get("city", "New York")
            weather_text = assistant.weather_service.get_weather(city)
            self._send_json({"city": city, "weather": weather_text})

        elif path == "/api/email":
            recipient = body.get("recipient", "")
            subject = body.get("subject", "Web Dashboard Note")
            message = body.get("body", "")
            success, msg = assistant.email_service.send_email(recipient, subject, message)
            self._send_json({"success": success, "message": msg})

        elif path == "/api/reminder":
            task = body.get("task", "Reminder")
            seconds = int(body.get("seconds", 10))
            msg = assistant.reminder_service.set_reminder(task, seconds)
            self._send_json({"success": True, "message": msg})

        elif path == "/api/custom-commands":
            trigger = body.get("trigger", "")
            action = body.get("action", "speak")
            target = body.get("target")
            response = body.get("response", "")
            msg = assistant.custom_commands.add_command(trigger, action, target, response)
            self._send_json({"success": True, "message": msg})

        else:
            self.send_error(404, "Not Found")

def run_server(host: str = None, port: int = None):
    h = host or Config.WEB_HOST
    p = port or Config.WEB_PORT
    server = HTTPServer((h, p), VoiceAssistantRequestHandler)
    print(f"\n🌐 Web Dashboard Server running at http://{h}:{p}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down web server.")
        server.server_close()
