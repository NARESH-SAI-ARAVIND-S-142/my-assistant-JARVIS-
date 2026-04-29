"""
JARVIS System Controls — Volume, brightness, battery for Linux.
"""

import subprocess


def _run(cmd: str) -> str:
    """Run a shell command and return its output."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True,
            text=True, timeout=5
        )
        return result.stdout.strip() or result.stderr.strip()
    except subprocess.TimeoutExpired:
        return "Command timed out, sir."
    except Exception as e:
        return f"Command failed: {e}"


def set_volume(level: int) -> str:
    """Set system volume (0-100)."""
    level = max(0, min(100, level))
    output = _run(f"pactl set-sink-volume @DEFAULT_SINK@ {level}%")
    if "error" in output.lower():
        # Fallback to amixer
        _run(f"amixer set Master {level}%")
    return f"Volume set to {level}%, sir."


def get_volume() -> str:
    """Get current volume level."""
    output = _run("pactl get-sink-volume @DEFAULT_SINK@")
    if "%" in output:
        # Extract percentage
        for part in output.split():
            if "%" in part:
                return f"Volume is at {part}, sir."
    return "Couldn't read volume, sir."


def get_battery() -> str:
    """Get battery status."""
    try:
        with open("/sys/class/power_supply/BAT0/capacity") as f:
            level = f.read().strip()
        with open("/sys/class/power_supply/BAT0/status") as f:
            status = f.read().strip()
        return f"Battery is at {level}%, {status.lower()}, sir."
    except FileNotFoundError:
        return _run("upower -i /org/freedesktop/UPower/devices/battery_BAT0 | grep percentage") or "No battery info available, sir."


def get_ip() -> str:
    """Get local IP address."""
    output = _run("hostname -I")
    if output:
        ip = output.split()[0]
        return f"Your IP address is {ip}, sir."
    return "Couldn't determine IP address, sir."


if __name__ == "__main__":
    print(get_battery())
    print(get_volume())
    print(get_ip())
