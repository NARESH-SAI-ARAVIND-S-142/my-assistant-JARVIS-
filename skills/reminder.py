"""
JARVIS Reminder — Sets timed reminders using threading.
"""

import threading

# Store active reminders
_active_reminders: list[threading.Timer] = []


def _on_reminder(message: str) -> None:
    """Called when a reminder fires."""
    # Import here to avoid circular imports
    from tts import speak
    print(f"\n[REMINDER] ⏰ {message}")
    speak(f"Reminder: {message}")


def set_reminder(message: str, minutes: int) -> str:
    """
    Set a reminder that will speak after the given minutes.
    Returns a confirmation message.
    """
    if minutes <= 0:
        return "I need a positive number of minutes, sir."

    if not message or not message.strip():
        message = "Time's up, sir."

    seconds = minutes * 60
    timer = threading.Timer(seconds, _on_reminder, args=[message])
    timer.daemon = True
    timer.start()
    _active_reminders.append(timer)

    if minutes == 1:
        return f"Reminder set for 1 minute, sir."
    return f"Reminder set for {minutes} minutes, sir."


def cancel_all() -> str:
    """Cancel all active reminders."""
    count = 0
    for timer in _active_reminders:
        if timer.is_alive():
            timer.cancel()
            count += 1
    _active_reminders.clear()
    if count == 0:
        return "No active reminders to cancel, sir."
    return f"Cancelled {count} reminder(s), sir."


if __name__ == "__main__":
    import time
    print("Setting a 0.1 minute (6 second) test reminder...")
    print(set_reminder("Test reminder", 0.1))
    time.sleep(8)
    print("Test complete.")
