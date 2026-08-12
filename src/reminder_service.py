import re
import time
import threading
import logging
from typing import List, Dict, Any, Callable, Optional

logger = logging.getLogger(__name__)

class ReminderService:
    """Manages active background timed reminders and triggers audio/callback alerts."""

    def __init__(self, callback_func: Optional[Callable[[str], None]] = None):
        self.callback_func = callback_func
        self.reminders: List[Dict[str, Any]] = []
        self._lock = threading.Lock()

    def parse_duration_seconds(self, text: str) -> Optional[int]:
        """Parses duration phrases (e.g., '10 seconds', '2 minutes', '1 hour') into total seconds."""
        if not text:
            return None

        total_seconds = 0
        found = False

        hours_match = re.search(r"(\d+)\s*(?:hour|hr|hours)", text, re.IGNORECASE)
        if hours_match:
            total_seconds += int(hours_match.group(1)) * 3600
            found = True

        mins_match = re.search(r"(\d+)\s*(?:minute|min|minutes)", text, re.IGNORECASE)
        if mins_match:
            total_seconds += int(mins_match.group(1)) * 60
            found = True

        secs_match = re.search(r"(\d+)\s*(?:second|sec|seconds)", text, re.IGNORECASE)
        if secs_match:
            total_seconds += int(secs_match.group(1))
            found = True

        # Fallback: simple bare number assume seconds if small, or default
        if not found:
            num_match = re.search(r"\b(\d+)\b", text)
            if num_match:
                total_seconds = int(num_match.group(1))
                found = True

        return total_seconds if found and total_seconds > 0 else None

    def set_reminder(self, task: str, seconds: int) -> str:
        """Schedules a timed reminder in the background."""
        task_desc = task.strip() if task else "Timer expired!"
        trigger_time = time.time() + seconds

        reminder_id = len(self.reminders) + 1
        reminder_entry = {
            "id": reminder_id,
            "task": task_desc,
            "seconds": seconds,
            "trigger_time": trigger_time,
            "status": "pending"
        }

        with self._lock:
            self.reminders.append(reminder_entry)

        timer = threading.Timer(seconds, self._trigger_reminder, args=[reminder_entry])
        timer.daemon = True
        timer.start()

        return f"Reminder set for '{task_desc}' in {seconds} seconds."

    def _trigger_reminder(self, reminder_entry: Dict[str, Any]) -> None:
        """Internal callback executed when timer expires."""
        reminder_entry["status"] = "triggered"
        alert_msg = f"REMINDER ALERT: {reminder_entry['task']}"
        logger.info(alert_msg)
        print(f"\n🔔 [{alert_msg}] 🔔")

        if self.callback_func:
            try:
                self.callback_func(f"Reminder alert! {reminder_entry['task']}")
            except Exception as err:
                logger.error(f"Error in reminder callback: {err}")

    def get_active_reminders(self) -> List[Dict[str, Any]]:
        """Returns list of all active and past reminders."""
        with self._lock:
            return list(self.reminders)
