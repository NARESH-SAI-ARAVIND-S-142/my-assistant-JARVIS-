"""
JARVIS Notes — Voice-driven note taking.
Notes are stored in ~/.jarvis_notes.txt (one per line, timestamped).
"""

import os
from datetime import datetime

# Notes file location
NOTES_FILE = os.path.expanduser("~/.jarvis_notes.txt")


def add_note(text: str) -> str:
    """
    Append a timestamped note to the notes file.
    Returns a confirmation message.
    """
    if not text or not text.strip():
        return "Nothing to note, sir."

    text = text.strip()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    line = f"[{timestamp}] {text}\n"

    try:
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(line)
        return f"Noted: {text}"
    except OSError as e:
        print(f"[NOTES] ✗ Failed to write note: {e}")
        return "Couldn't save the note, sir."


def read_notes(last_n: int = 5) -> str:
    """
    Read the last N notes from the notes file.
    Returns them as a single readable string.
    """
    if not os.path.exists(NOTES_FILE):
        return "No notes found, sir."

    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            lines = [l.rstrip() for l in f.readlines() if l.strip()]

        if not lines:
            return "Your notes are empty, sir."

        recent = lines[-last_n:]
        count = len(lines)

        # Build a speakable summary
        intro = f"You have {count} note{'s' if count != 1 else ''}. Here are the last {len(recent)}:"
        joined = ". ".join(recent)
        return f"{intro} {joined}"

    except OSError as e:
        print(f"[NOTES] ✗ Failed to read notes: {e}")
        return "Couldn't read your notes, sir."


def clear_notes() -> str:
    """Delete all notes."""
    if not os.path.exists(NOTES_FILE):
        return "No notes to clear, sir."

    try:
        os.remove(NOTES_FILE)
        return "All notes cleared, sir."
    except OSError as e:
        print(f"[NOTES] ✗ Failed to clear notes: {e}")
        return "Couldn't clear notes, sir."


def count_notes() -> str:
    """Return note count as a string."""
    if not os.path.exists(NOTES_FILE):
        return "No notes found, sir."
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            count = sum(1 for l in f if l.strip())
        return f"You have {count} note{'s' if count != 1 else ''}, sir."
    except OSError:
        return "Couldn't count notes, sir."


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS Notes...")
    print(add_note("Buy groceries"))
    print(add_note("Call the dentist"))
    print(read_notes())
    print(count_notes())
