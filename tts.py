"""
JARVIS Text-to-Speech — Speaks responses using pyttsx3.
Fully offline, instant, no API keys needed.
"""

import pyttsx3
import config

# ─── Initialize TTS engine ──────────────────────────────────────
_engine = None


def _get_engine():
    """Lazily initialize the TTS engine (singleton)."""
    global _engine
    if _engine is not None:
        return _engine

    try:
        _engine = pyttsx3.init()

        # Set speech rate
        _engine.setProperty("rate", config.TTS_RATE)

        # Set volume
        _engine.setProperty("volume", config.TTS_VOLUME)

        # Try to select a male voice (JARVIS-like)
        voices = _engine.getProperty("voices")
        for voice in voices:
            # On Linux (espeak), male voices often have "male" in the name
            if "male" in voice.name.lower() and "female" not in voice.name.lower():
                _engine.setProperty("voice", voice.id)
                break

        return _engine

    except Exception as e:
        print(f"[TTS] ⚠ Engine init failed: {e}")
        print("[TTS] Will print responses to console instead.")
        return None


def speak(text: str) -> None:
    """
    Speak the given text aloud.
    Falls back to printing if TTS engine is unavailable.
    """
    if not text or not text.strip():
        return

    print(f"[JARVIS] {text}")

    engine = _get_engine()
    if engine is None:
        return

    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"[TTS] ⚠ Speech failed: {e}")
        # Reset engine on failure so it re-initializes next time
        global _engine
        _engine = None


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS TTS...")
    speak("JARVIS text to speech module is online and operational, sir.")
    print("TTS test complete.")
