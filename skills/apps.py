"""
JARVIS App Launcher — Opens applications on Linux.
"""

import shutil
import subprocess

import config


def open_app(name: str) -> str:
    """
    Open an application by name.
    Returns a status message string.
    """
    if not name or not name.strip():
        return "No application specified, sir."

    name_lower = name.lower().strip()

    # Check if we have a mapped command
    command = config.APP_COMMANDS.get(name_lower)

    if command:
        return _launch(command, name_lower)

    # Try fuzzy matching
    for key, cmd in config.APP_COMMANDS.items():
        if name_lower in key or key in name_lower:
            return _launch(cmd, key)

    # Try launching the name directly
    if shutil.which(name_lower):
        return _launch(name_lower, name_lower)

    return f"I couldn't find '{name}', sir."


def _launch(command: str, display_name: str) -> str:
    """Launch a command in the background."""
    try:
        subprocess.Popen(
            command.split(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return f"Opening {display_name}, sir."
    except FileNotFoundError:
        return f"'{display_name}' is not installed, sir."
    except Exception as e:
        print(f"[APPS] Error: {e}")
        return f"Failed to open {display_name}, sir."


if __name__ == "__main__":
    print(open_app("calculator"))
