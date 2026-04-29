"""
JARVIS Command Executor — Parses JSON actions and dispatches them.
All skill actions are routed here from the LLM response.
"""

import subprocess
import webbrowser

import config
from tts import speak
from skills import search as web_search
from skills import apps
from skills import reminder
from skills import system


def execute(action: dict) -> None:
    """
    Execute a parsed JSON action from the LLM.
    Each action type is routed to the appropriate handler.
    """
    if not isinstance(action, dict):
        speak("I got a malformed command, sir.")
        return

    action_type = action.get("action", "").lower().strip()

    if not action_type:
        speak("I didn't understand that, sir.")
        return

    print(f"[EXEC] Action: {action_type} | Data: {action}")

    try:
        # ─── Conversation ────────────────────────────────────────
        if action_type == "speak":
            speak(action.get("text", "..."))

        elif action_type == "joke":
            speak(action.get("text", "I'm not feeling funny right now, sir."))

        # ─── Apps & URLs ─────────────────────────────────────────
        elif action_type == "open_app":
            speak(apps.open_app(action.get("app", "")))

        elif action_type == "open_url":
            url = action.get("url", "")
            if url:
                webbrowser.open(url)
                speak("Opening the link, sir.")
            else:
                speak("No URL provided, sir.")

        # ─── Web Search ──────────────────────────────────────────
        elif action_type == "web_search":
            query = action.get("query", "")
            if query:
                speak(f"Searching for {query}, sir.")
                results = web_search.search(query)
                brief = results[:150].split(". ")[0] if results else "No results found."
                speak(brief)
            else:
                speak("No search query provided, sir.")

        # ─── Terminal ────────────────────────────────────────────
        elif action_type == "run_command":
            _run_terminal(action.get("command", ""))

        # ─── Reminders ───────────────────────────────────────────
        elif action_type == "reminder":
            msg = action.get("message", "Time's up")
            mins = action.get("minutes", 5)
            try:
                mins = float(mins)
            except (ValueError, TypeError):
                mins = 5
            speak(reminder.set_reminder(msg, mins))

        elif action_type == "cancel_reminder":
            speak(reminder.cancel_all())

        # ─── Math ────────────────────────────────────────────────
        elif action_type == "calculate":
            _calculate(action.get("expression", ""))

        # ─── System Controls ─────────────────────────────────────
        elif action_type == "get_battery":
            speak(system.get_battery())

        elif action_type == "get_volume":
            speak(system.get_volume())

        elif action_type == "set_volume":
            level = action.get("level", 70)
            try:
                level = int(level)
            except (ValueError, TypeError):
                level = 70
            speak(system.set_volume(level))

        elif action_type == "get_ip":
            speak(system.get_ip())

        # ─── Notes ───────────────────────────────────────────────
        elif action_type == "add_note":
            from skills import notes
            speak(notes.add_note(action.get("text", "")))

        elif action_type == "read_notes":
            from skills import notes
            speak(notes.read_notes())

        elif action_type == "clear_notes":
            from skills import notes
            speak(notes.clear_notes())

        # ─── Weather ─────────────────────────────────────────────
        elif action_type == "weather":
            from skills import weather
            speak(weather.get_weather(action.get("city", "")))

        # ─── Clipboard ───────────────────────────────────────────
        elif action_type == "clipboard_read":
            from skills import clipboard
            speak(clipboard.read_clipboard())

        elif action_type == "clipboard_write":
            from skills import clipboard
            speak(clipboard.write_clipboard(action.get("text", "")))

        # ─── File Operations ─────────────────────────────────────
        elif action_type == "file_open":
            from skills import file_ops
            speak(file_ops.open_file(action.get("path", "")))

        elif action_type == "list_dir":
            from skills import file_ops
            speak(file_ops.list_directory(action.get("path", "~")))

        else:
            speak(f"I don't know how to do '{action_type}', sir.")

    except Exception as e:
        print(f"[EXEC] Error: {e}")
        speak("Something went wrong executing that, sir.")


def _run_terminal(command: str) -> None:
    """Run a terminal command safely."""
    if not command:
        speak("No command to run, sir.")
        return

    # Safety check — block dangerous commands
    cmd_lower = command.lower()
    for blocked in config.BLOCKED_COMMANDS:
        if blocked in cmd_lower:
            speak("I can't run that command, sir. It's too dangerous.")
            print(f"[EXEC] BLOCKED dangerous command: {command}")
            return

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True,
            text=True, timeout=10
        )
        output = result.stdout.strip() or result.stderr.strip()
        if output:
            if len(output) > 200:
                output = output[:200] + "..."
            speak(output)
        else:
            speak("Command executed, sir.")
    except subprocess.TimeoutExpired:
        speak("That command is taking too long, sir.")
    except Exception as e:
        print(f"[EXEC] Command error: {e}")
        speak("Command failed, sir.")


def _calculate(expression: str) -> None:
    """Safely evaluate a math expression."""
    if not expression:
        speak("No expression to calculate, sir.")
        return

    # Only allow safe math characters
    allowed = set("0123456789+-*/().% ")
    if not all(c in allowed for c in expression):
        speak("That expression looks unsafe, sir.")
        return

    try:
        result = eval(expression)  # noqa: S307 — input is sanitized
        speak(f"The answer is {result}")
    except ZeroDivisionError:
        speak("Cannot divide by zero, sir.")
    except Exception:
        speak("Couldn't calculate that, sir.")


if __name__ == "__main__":
    print("Testing executor...")
    execute({"action": "speak", "text": "Executor module online."})
    execute({"action": "calculate", "expression": "15 * 23"})
