"""
JARVIS Clipboard — Read from and write to the system clipboard.
Uses pyperclip (works on Linux with xclip or xsel installed).
"""

import subprocess


def _pyperclip_available() -> bool:
    """Check if pyperclip is importable."""
    try:
        import pyperclip  # noqa: F401
        return True
    except ImportError:
        return False


def _xclip_available() -> bool:
    """Check if xclip command is available."""
    try:
        result = subprocess.run(
            ["which", "xclip"], capture_output=True, timeout=2
        )
        return result.returncode == 0
    except Exception:
        return False


def _xsel_available() -> bool:
    """Check if xsel command is available."""
    try:
        result = subprocess.run(
            ["which", "xsel"], capture_output=True, timeout=2
        )
        return result.returncode == 0
    except Exception:
        return False


def read_clipboard() -> str:
    """
    Read the current clipboard content.
    Returns a speakable string describing the clipboard contents.
    """
    # Try pyperclip first
    if _pyperclip_available():
        try:
            import pyperclip
            text = pyperclip.paste()
            if not text:
                return "Clipboard is empty, sir."
            if len(text) > 200:
                return f"Clipboard has a long text. It starts with: {text[:100]}"
            return f"Clipboard contains: {text}"
        except Exception as e:
            print(f"[CLIPBOARD] ✗ pyperclip read error: {e}")

    # Fallback: xclip
    if _xclip_available():
        try:
            result = subprocess.run(
                ["xclip", "-selection", "clipboard", "-o"],
                capture_output=True, text=True, timeout=3
            )
            text = result.stdout.strip()
            if not text:
                return "Clipboard is empty, sir."
            if len(text) > 200:
                return f"Clipboard has a long text. It starts with: {text[:100]}"
            return f"Clipboard contains: {text}"
        except Exception as e:
            print(f"[CLIPBOARD] ✗ xclip read error: {e}")

    # Fallback: xsel
    if _xsel_available():
        try:
            result = subprocess.run(
                ["xsel", "--clipboard", "--output"],
                capture_output=True, text=True, timeout=3
            )
            text = result.stdout.strip()
            if not text:
                return "Clipboard is empty, sir."
            return f"Clipboard contains: {text}"
        except Exception as e:
            print(f"[CLIPBOARD] ✗ xsel read error: {e}")

    return "Clipboard access is unavailable. Install xclip or pyperclip, sir."


def write_clipboard(text: str) -> str:
    """
    Write text to the clipboard.
    Returns a confirmation message.
    """
    if not text or not text.strip():
        return "Nothing to copy to clipboard, sir."

    text = text.strip()

    # Try pyperclip first
    if _pyperclip_available():
        try:
            import pyperclip
            pyperclip.copy(text)
            short = text[:50] + "..." if len(text) > 50 else text
            return f"Copied to clipboard: {short}"
        except Exception as e:
            print(f"[CLIPBOARD] ✗ pyperclip write error: {e}")

    # Fallback: xclip
    if _xclip_available():
        try:
            proc = subprocess.run(
                ["xclip", "-selection", "clipboard"],
                input=text, text=True, timeout=3
            )
            if proc.returncode == 0:
                return "Copied to clipboard, sir."
        except Exception as e:
            print(f"[CLIPBOARD] ✗ xclip write error: {e}")

    # Fallback: xsel
    if _xsel_available():
        try:
            proc = subprocess.run(
                ["xsel", "--clipboard", "--input"],
                input=text, text=True, timeout=3
            )
            if proc.returncode == 0:
                return "Copied to clipboard, sir."
        except Exception as e:
            print(f"[CLIPBOARD] ✗ xsel write error: {e}")

    return "Couldn't write to clipboard. Install xclip or pyperclip, sir."


def clear_clipboard() -> str:
    """Clear the clipboard."""
    return write_clipboard("")


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS Clipboard...")
    print(write_clipboard("Hello from JARVIS"))
    print(read_clipboard())
