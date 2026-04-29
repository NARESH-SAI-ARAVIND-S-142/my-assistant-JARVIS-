"""
JARVIS Configuration — All settings in one place.
Tuned for maximum speed on CPU.
"""

import os

# ─── CPU THREADS ────────────────────────────────────────────────
CPU_THREADS = int(os.popen("nproc").read().strip() or "4")

# ─── WHISPER (Speech-to-Text via faster-whisper) ────────────────
WHISPER_MODEL = "base"          # base = accurate + fast with int8 (~140MB)
WHISPER_LANGUAGE = "en"         # skip auto-detection for speed
WHISPER_BEAM_SIZE = 1           # greedy = fastest decoding
WHISPER_BEST_OF = 1             # no retries
WHISPER_TEMPERATURE = 0         # no randomness = deterministic & faster

# ─── OLLAMA (Local LLM) ─────────────────────────────────────────
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5:1.5b"   # 1.5B params = 2-3x faster than phi3 on CPU
OLLAMA_OPTIONS = {
    "temperature": 0,           # deterministic = fastest
    "top_p": 0.9,
    "num_predict": 40,          # max 40 tokens — JSON responses are tiny
    "num_ctx": 384,             # smaller context = faster inference
    "repeat_penalty": 1.1,
    "num_thread": CPU_THREADS,  # use all CPU cores
}
OLLAMA_TIMEOUT = 120            # first load is slow, subsequent calls fast

# ─── AUDIO RECORDING ────────────────────────────────────────────
AUDIO_SAMPLE_RATE = 16000       # 16kHz — what Whisper expects
AUDIO_CHANNELS = 1              # mono
AUDIO_CHUNK_SIZE = 1024         # frames per buffer
AUDIO_FORMAT_WIDTH = 2          # 16-bit audio (2 bytes)
SILENCE_THRESHOLD = 500         # RMS below this = silence
SILENCE_DURATION = 1.0          # 1s silence to stop (was 1.5s)
MAX_RECORD_SECONDS = 10         # max recording (was 15s)

# ─── TTS (Text-to-Speech) ───────────────────────────────────────
TTS_RATE = 185                  # slightly faster speech
TTS_VOLUME = 0.9

# ─── APP MAPPINGS (Linux) ───────────────────────────────────────
APP_COMMANDS = {
    "chrome": "google-chrome",
    "browser": "xdg-open http://",
    "firefox": "firefox",
    "files": "nautilus",
    "file manager": "nautilus",
    "terminal": "gnome-terminal",
    "calculator": "gnome-calculator",
    "settings": "gnome-control-center",
    "text editor": "gedit",
    "editor": "gedit",
    "music": "rhythmbox",
    "videos": "totem",
    "screenshot": "gnome-screenshot",
}

# ─── DANGEROUS COMMANDS (blocked for safety) ────────────────────
BLOCKED_COMMANDS = [
    "rm -rf /",
    "rm -rf /*",
    "mkfs",
    "dd if=",
    ":(){:|:&};:",     # fork bomb
    "> /dev/sda",
    "chmod -R 777 /",
    "mv / ",
]

# ─── JARVIS SYSTEM PROMPT (compact for speed) ───────────────────
SYSTEM_PROMPT = """You are JARVIS, a voice AI. Reply ONLY with one JSON object.

ACTIONS:
{"action":"speak","text":"reply"} {"action":"open_app","app":"name"} {"action":"open_url","url":"https://..."} {"action":"web_search","query":"term"} {"action":"run_command","command":"cmd"} {"action":"reminder","message":"text","minutes":N} {"action":"cancel_reminder"} {"action":"calculate","expression":"2+2"} {"action":"joke","text":"joke"} {"action":"get_battery"} {"action":"get_volume"} {"action":"set_volume","level":N} {"action":"get_ip"} {"action":"weather","city":"name"} {"action":"add_note","text":"note"} {"action":"read_notes"} {"action":"clear_notes"} {"action":"clipboard_read"} {"action":"clipboard_write","text":"text"} {"action":"file_open","path":"path"} {"action":"list_dir","path":"path"}

RULES: JSON only. Max 15 words in text. Be like JARVIS from Iron Man. Linux system. Call user "sir".

User: hello → {"action":"speak","text":"Online and ready, sir."}
User: open youtube → {"action":"open_url","url":"https://youtube.com"}
User: 5 times 6 → {"action":"calculate","expression":"5*6"}
User: search AI → {"action":"web_search","query":"AI"}
User: joke → {"action":"joke","text":"Why do devs wear glasses? They can't C#."}
User: reminder 5 min meeting → {"action":"reminder","message":"meeting","minutes":5}
User: battery → {"action":"get_battery"}
User: volume 50 → {"action":"set_volume","level":50}
User: weather Chennai → {"action":"weather","city":"Chennai"}
User: note buy milk → {"action":"add_note","text":"buy milk"}
User: read notes → {"action":"read_notes"}
User: time → {"action":"run_command","command":"date '+%I:%M %p'"}
User: clipboard → {"action":"clipboard_read"}
User: list desktop → {"action":"list_dir","path":"~/Desktop"}""".strip()
