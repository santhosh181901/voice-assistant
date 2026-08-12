import json
import logging
import webbrowser
from pathlib import Path
from typing import List, Dict, Any, Optional
from src.config import Config

logger = logging.getLogger(__name__)

class CustomCommandsManager:
    """Manages custom user-defined triggers and actions loaded from custom_commands.json."""

    def __init__(self, json_path: Optional[Path] = None):
        self.json_path = json_path or Config.CUSTOM_COMMANDS_FILE
        self.commands: List[Dict[str, Any]] = []
        self.load_commands()

    def load_commands(self) -> None:
        """Loads custom commands from JSON configuration file."""
        if self.json_path.exists():
            try:
                with open(self.json_path, "r", encoding="utf-8") as f:
                    self.commands = json.load(f)
                logger.info(f"Loaded {len(self.commands)} custom commands from {self.json_path}")
            except Exception as err:
                logger.error(f"Error reading custom commands JSON: {err}")
                self.commands = []
        else:
            self.commands = []
            self.save_commands()

    def save_commands(self) -> None:
        """Saves current custom commands list to JSON configuration file."""
        try:
            with open(self.json_path, "w", encoding="utf-8") as f:
                json.dump(self.commands, f, indent=2)
            logger.info("Custom commands saved successfully.")
        except Exception as err:
            logger.error(f"Error saving custom commands: {err}")

    def add_command(self, trigger: str, action: str, target: Optional[str], response: str) -> str:
        """Adds a new custom command trigger and persists it to JSON."""
        new_cmd = {
            "trigger": trigger.strip().lower(),
            "action": action.strip().lower(),
            "target": target,
            "response": response
        }
        self.commands.append(new_cmd)
        self.save_commands()
        return f"Custom command '{trigger}' added successfully."

    def find_matching_command(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Finds if user input matches any defined custom trigger."""
        cleaned = user_input.strip().lower()
        for cmd in self.commands:
            trigger = cmd.get("trigger", "").lower()
            if trigger and trigger in cleaned:
                return cmd
        return None

    def execute_command(self, cmd: Dict[str, Any]) -> str:
        """Executes the action associated with a custom command."""
        action = cmd.get("action", "").lower()
        target = cmd.get("target")
        response = cmd.get("response", "Custom command executed.")

        if action == "open_url" and target:
            webbrowser.open(target)

        return response
