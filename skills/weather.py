"""
JARVIS Weather — Free weather via wttr.in (no API key needed).
Requires internet. Falls back gracefully if offline.
"""

import re

import requests


# wttr.in one-line format codes:
#   %l  = location
#   %C  = weather condition
#   %t  = temperature (°C by default)
#   %h  = humidity
#   %w  = wind
_WTTR_URL = "https://wttr.in/{city}?format=%l:+%C,+%t,+humidity+%h,+wind+%w"
_TIMEOUT = 8  # seconds


def get_weather(city: str = "") -> str:
    """
    Fetch current weather for a city.

    Args:
        city: City name (e.g. "Chennai", "London"). Defaults to auto-detect location.

    Returns:
        A short, speakable weather string.
    """
    city = city.strip() if city else ""

    # URL-encode spaces in city name
    city_encoded = city.replace(" ", "+") if city else ""
    url = _WTTR_URL.format(city=city_encoded)

    try:
        resp = requests.get(url, timeout=_TIMEOUT, headers={"Accept": "text/plain"})
        resp.raise_for_status()

        text = resp.text.strip()

        if not text:
            return "Couldn't fetch weather data, sir."

        # Strip ANSI color codes that wttr.in sometimes includes
        text = re.sub(r"\x1b\[[0-9;]*m", "", text)

        # Ensure it's speakable (replace degree symbol)
        text = text.replace("°", " degrees ")
        text = text.replace("+", " plus ").replace("...", "").strip()

        return f"Current weather — {text}"

    except requests.ConnectionError:
        return "I'm offline, sir. Can't fetch weather right now."
    except requests.Timeout:
        return "Weather service timed out, sir."
    except requests.HTTPError as e:
        print(f"[WEATHER] ✗ HTTP error: {e}")
        return "Couldn't fetch weather, sir."
    except Exception as e:
        print(f"[WEATHER] ✗ Unexpected error: {e}")
        return "Weather lookup failed, sir."


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS Weather...")
    print(get_weather("Chennai"))
    print(get_weather("London"))
    print(get_weather())  # auto-detect location
