"""
JARVIS Brain — Sends user text to Ollama LLM and parses JSON responses.
Uses phi3 model running locally on CPU.
"""

import json
import re

import requests

import config

# ─── Conversation buffer (last 3 exchanges for context) ─────────
_history: list[dict] = []
MAX_HISTORY = 3


def _build_prompt(user_text: str) -> str:
    """Build the full prompt with system prompt, history, and user text."""
    parts = [config.SYSTEM_PROMPT, ""]

    # Add recent conversation history for context
    for entry in _history[-MAX_HISTORY:]:
        parts.append(f"User: {entry['user']}")
        parts.append(f"JARVIS: {entry['response']}")
        parts.append("")

    parts.append(f"User: {user_text}")
    parts.append("JARVIS:")

    return "\n".join(parts)


def _extract_json(text: str) -> dict | None:
    """
    Extract a JSON object from the LLM's response.
    Handles cases where the LLM wraps JSON in markdown or extra text.
    """
    text = text.strip()

    # Try direct JSON parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON object in the text using regex
    # Matches the outermost { ... } block
    match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Try removing markdown code fences
    cleaned = re.sub(r'```(?:json)?\s*', '', text)
    cleaned = cleaned.strip().rstrip('`')
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    return None


def think(user_text: str) -> dict:
    """
    Send user text to Ollama and get back a parsed JSON action.
    
    Returns a dict like: {"action": "speak", "text": "Hello, sir."}
    Always returns a valid action dict, even on errors.
    """
    if not user_text or not user_text.strip():
        return {"action": "speak", "text": "I didn't catch that, sir."}

    prompt = _build_prompt(user_text)

    # ─── Call Ollama API ─────────────────────────────────────────
    try:
        response = requests.post(
            f"{config.OLLAMA_HOST}/api/generate",
            json={
                "model": config.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": config.OLLAMA_OPTIONS,
            },
            timeout=config.OLLAMA_TIMEOUT,
        )
        response.raise_for_status()

    except requests.ConnectionError:
        print("[BRAIN] ✗ Cannot connect to Ollama!")
        print("[BRAIN]   Start it with: ollama serve")
        return {
            "action": "speak",
            "text": "My brain is offline, sir. Please start Ollama.",
        }

    except requests.Timeout:
        print("[BRAIN] ✗ Ollama took too long to respond.")
        return {
            "action": "speak",
            "text": "I'm having trouble thinking, sir. Please try again.",
        }

    except requests.HTTPError as e:
        error_text = response.text if response else str(e)
        if "model" in error_text.lower() and "not found" in error_text.lower():
            print(f"[BRAIN] ✗ Model '{config.OLLAMA_MODEL}' not found!")
            print(f"[BRAIN]   Download it with: ollama pull {config.OLLAMA_MODEL}")
            return {
                "action": "speak",
                "text": f"Model not found, sir. Run ollama pull {config.OLLAMA_MODEL}.",
            }
        print(f"[BRAIN] ✗ Ollama error: {error_text}")
        return {"action": "speak", "text": "Something went wrong, sir."}

    # ─── Parse response ──────────────────────────────────────────
    try:
        result = response.json()
        raw_text = result.get("response", "").strip()
    except (json.JSONDecodeError, KeyError):
        print("[BRAIN] ✗ Invalid response from Ollama.")
        return {"action": "speak", "text": "I got a garbled response, sir."}

    if not raw_text:
        return {"action": "speak", "text": "I have nothing to say, sir."}

    print(f"[BRAIN] Raw LLM output: {raw_text}")

    # ─── Extract JSON action ────────────────────────────────────
    action = _extract_json(raw_text)

    if action is None or "action" not in action:
        # Fallback: treat the raw text as a spoken response
        print("[BRAIN] ⚠ Could not parse JSON, falling back to speak.")
        # Truncate if too long
        fallback_text = raw_text[:100].split("\n")[0]
        action = {"action": "speak", "text": fallback_text}

    # ─── Update conversation history ────────────────────────────
    _history.append({
        "user": user_text,
        "response": json.dumps(action),
    })

    # Keep history bounded
    if len(_history) > MAX_HISTORY:
        _history.pop(0)

    return action


def check_ollama() -> bool:
    """Check if Ollama is running and the model is available."""
    try:
        r = requests.get(f"{config.OLLAMA_HOST}/api/tags", timeout=5)
        r.raise_for_status()
        models = r.json().get("models", [])
        model_names = [m.get("name", "") for m in models]
        # Check both full name (qwen2.5:1.5b) and base name (qwen2.5)
        for name in model_names:
            if name == config.OLLAMA_MODEL or name.startswith(config.OLLAMA_MODEL + ":") or config.OLLAMA_MODEL == name.split(":")[0]:
                return True
        print(f"[BRAIN] ⚠ Model '{config.OLLAMA_MODEL}' not found.")
        print(f"[BRAIN]   Available models: {model_names}")
        print(f"[BRAIN]   Run: ollama pull {config.OLLAMA_MODEL}")
        return False
    except requests.ConnectionError:
        print("[BRAIN] ✗ Ollama is not running!")
        print("[BRAIN]   Start it with: ollama serve")
        return False
    except Exception as e:
        print(f"[BRAIN] ✗ Error checking Ollama: {e}")
        return False


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS Brain...")
    if check_ollama():
        print("Ollama is running. Sending test query...")
        result = think("hello")
        print(f"Response: {json.dumps(result, indent=2)}")
    else:
        print("Fix Ollama issues above before testing.")
