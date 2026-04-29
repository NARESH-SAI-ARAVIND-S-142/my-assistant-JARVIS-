#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║     JARVIS — Just A Rather Very Intelligent System          ║
║     Voice AI Assistant | CPU-Only | 100% Local & Free       ║
╚══════════════════════════════════════════════════════════════╝

Main entry point. Run this file to start JARVIS.
Usage: python3 jarvis.py
"""

import sys
import time

BANNER = r"""
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
   Just A Rather Very Intelligent System  v1.0
   CPU-Only | 100% Free | Fully Local
"""


def main():
    print(BANNER)

    # ─── Import modules (shows loading progress) ────────────────
    print("[BOOT] Loading modules...")

    try:
        from tts import speak
    except Exception as e:
        print(f"[BOOT] ✗ TTS failed to load: {e}")
        sys.exit(1)

    try:
        from brain import think, check_ollama
    except Exception as e:
        print(f"[BOOT] ✗ Brain failed to load: {e}")
        sys.exit(1)

    try:
        from executor import execute
    except Exception as e:
        print(f"[BOOT] ✗ Executor failed to load: {e}")
        sys.exit(1)

    try:
        from stt import listen
    except Exception as e:
        print(f"[BOOT] ✗ STT failed to load: {e}")
        print("[BOOT]   Make sure pyaudio and whisper are installed.")
        sys.exit(1)

    # ─── Pre-flight checks ──────────────────────────────────────
    print("[BOOT] Checking Ollama...")
    if not check_ollama():
        speak("My brain is offline, sir. Please start Ollama and pull the model.")
        print("\n[BOOT] Fix the issues above, then run jarvis.py again.")
        print("[BOOT] Quick fix:")
        print("  1. Open another terminal")
        print("  2. Run: ollama serve")
        print("  3. Run: ollama pull phi3")
        print("  4. Run jarvis.py again")
        sys.exit(1)

    print("[BOOT] ✓ All systems online.")

    # ─── Preload Whisper model ───────────────────────────────────
    print("[BOOT] Preloading Whisper model...")
    # Trigger a dummy call to force model loading now
    from stt import _get_model
    _get_model()

    # ─── Startup greeting ────────────────────────────────────────
    speak("JARVIS online and ready, sir.")
    print()
    print("=" * 50)
    print("  Say something — I'm listening.")
    print("  Press Ctrl+C to shut down.")
    print("=" * 50)
    print()

    # ─── Main loop ───────────────────────────────────────────────
    while True:
        try:
            # Step 1: Listen for voice input
            user_text = listen()

            if not user_text:
                continue

            # Skip whisper hallucinations (common with tiny model)
            hallucinations = [
                "thank you", "thanks for watching",
                "subscribe", "you", "bye",
            ]
            if user_text.lower().strip(". ") in hallucinations:
                continue

            print(f"\n[YOU] {user_text}")

            # Step 2: Send to LLM brain
            print("[BRAIN] Thinking...")
            start = time.time()
            action = think(user_text)
            elapsed = time.time() - start
            print(f"[BRAIN] Response in {elapsed:.1f}s")

            # Step 3: Execute the action
            execute(action)

            print()  # Visual separator

        except KeyboardInterrupt:
            print("\n")
            speak("Goodbye, sir. Shutting down.")
            print("[JARVIS] Shutdown complete.")
            sys.exit(0)

        except Exception as e:
            print(f"[JARVIS] Unexpected error: {e}")
            try:
                speak("I encountered an error, sir. Continuing.")
            except Exception:
                pass
            continue


if __name__ == "__main__":
    main()
