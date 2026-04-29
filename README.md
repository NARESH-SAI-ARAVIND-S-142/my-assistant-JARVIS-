# 🤖 JARVIS — Just A Rather Very Intelligent System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_UI-000000?style=for-the-badge&logo=flask&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM_API-F55036?style=for-the-badge)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-blue?style=for-the-badge)
![Linux](https://img.shields.io/badge/Linux-Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)

**A voice-controlled AI assistant that listens, thinks, acts, and speaks.**  
Two modes: 🌐 Web UI (Groq-powered) | 💻 Terminal (fully offline via Ollama)

</div>

---

## ✨ Features

- 🎤 **Voice Input** — Browser mic (Web Speech API) or local mic (faster-whisper)
- 🔊 **Voice Output** — Browser SpeechSynthesis or pyttsx3 (offline)
- ⚡ **Lightning-fast LLM** — Groq API (web) or Ollama (terminal, offline)
- 🌐 **Open any website** — YouTube, LeetCode, Netflix, Gmail, etc.
- 📁 **Find files** — Search your filesystem by filename
- 🔋 **System controls** — Battery, volume, IP address
- 🌤️ **Live weather** — Via wttr.in (no API key needed)
- 📝 **Voice notes** — Add, read, clear timestamped notes
- 📋 **Clipboard** — Read/write clipboard by voice
- 🔍 **Web search** — DuckDuckGo (no API key)
- 🧮 **Math** — Calculate expressions by voice
- ⏰ **Reminders** — Set timed voice reminders
- 🛡️ **Safety** — Blocks dangerous terminal commands
- 🎨 **Futuristic UI** — Arc reactor, glassmorphism, scan lines

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/NARESH-SAI-ARAVIND-S-142/my-assistant-JARVIS-.git
cd my-assistant-JARVIS-
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Web Mode (Recommended — fastest)

```bash
# Get your free API key from https://console.groq.com/keys
cp .env.example .env
# Edit .env and paste your GROQ_API_KEY

python3 app.py
# Open http://localhost:5000 in Chrome
```

### 3. Terminal Mode (Fully offline)

```bash
# Install Ollama: https://ollama.ai
ollama serve                    # Terminal 1
ollama pull qwen2.5:1.5b       # One-time download

source venv/bin/activate
python3 jarvis.py               # Terminal 2
```

---

## 🗣️ What You Can Say

| Command | What Happens |
|---------|-------------|
| "Open YouTube" | Opens youtube.com in browser |
| "Open Chrome" | Launches Google Chrome |
| "Open calculator" | Launches gnome-calculator |
| "Search Python tutorials" | Opens DuckDuckGo search |
| "What is 15 times 23" | Calculates and speaks: 345 |
| "Battery level" | Reports actual battery % |
| "Set volume to 50" | Changes system volume |
| "What's my IP address" | Shows local IP |
| "Weather in Chennai" | Fetches live weather |
| "What time is it" | Speaks current time |
| "Tell me a joke" | Tells a joke |
| "Find final.pdf" | Searches filesystem for the file |
| "List my desktop files" | Lists ~/Desktop contents |
| "Note down buy groceries" | Saves a timestamped note |
| "Read my notes" | Reads back saved notes |
| "Set reminder in 5 minutes" | Sets a timed reminder |
| "Read my clipboard" | Speaks clipboard contents |
| "Open files" | Opens file manager |
| "Hello" | JARVIS greets you |

---

## 🏗️ Architecture

```
┌─────────────────── Web Mode ───────────────────┐
│ Browser Mic → Web Speech API → Flask → Groq    │
│ Groq → JSON Action → Execute → Speak Result    │
└─────────────────────────────────────────────────┘

┌─────────────── Terminal Mode ──────────────────┐
│ Microphone → faster-whisper → Ollama LLM       │
│ Ollama → JSON Action → Executor → pyttsx3 TTS  │
└─────────────────────────────────────────────────┘

Both modes share → [Skills: apps, search, system, notes,
                     weather, clipboard, file_ops, reminder]
```

---

## 📁 Project Structure

```
├── app.py              # Web server (Flask + Groq)
├── jarvis.py           # Terminal assistant (Ollama)
├── config.py           # All settings & system prompts
├── brain.py            # Ollama LLM integration
├── stt.py              # Speech-to-text (faster-whisper)
├── tts.py              # Text-to-speech (pyttsx3)
├── executor.py         # JSON action dispatcher
├── templates/
│   └── index.html      # Web UI
├── skills/
│   ├── apps.py         # App launcher (13 Linux apps)
│   ├── search.py       # DuckDuckGo web search
│   ├── reminder.py     # Timed reminders
│   ├── system.py       # Battery, volume, IP
│   ├── notes.py        # Voice note-taking
│   ├── weather.py      # Live weather (wttr.in)
│   ├── clipboard.py    # Clipboard read/write
│   └── file_ops.py     # File search, open, list
├── .env.example        # API key template
├── requirements.txt    # Python dependencies
└── .gitignore
```

---

## ⚙️ Tech Stack

| Component | Web Mode | Terminal Mode |
|-----------|----------|--------------|
| LLM | Groq (llama-3.1-8b-instant) | Ollama (qwen2.5:1.5b) |
| Speech Input | Browser Web Speech API | faster-whisper (int8) |
| Speech Output | Browser SpeechSynthesis | pyttsx3 |
| Web Search | DuckDuckGo | DuckDuckGo |
| Weather | wttr.in | wttr.in |
| Framework | Flask | Python CLI |

---

## 🔧 Supported Actions (22 total)

| Action | Description |
|--------|-------------|
| `speak` | Speak a text response |
| `joke` | Tell a joke |
| `open_url` | Open any URL in browser |
| `open_app` | Launch a Linux desktop app |
| `web_search` | Search DuckDuckGo |
| `run_command` | Run a safe shell command |
| `calculate` | Evaluate math expressions |
| `reminder` | Set a timed reminder |
| `cancel_reminder` | Cancel all reminders |
| `get_battery` | Check battery level |
| `get_volume` / `set_volume` | Get/set system volume |
| `get_ip` | Get local IP address |
| `weather` | Get current weather |
| `add_note` / `read_notes` / `clear_notes` | Voice notes |
| `clipboard_read` / `clipboard_write` | Clipboard ops |
| `find_file` | Search filesystem by filename |
| `file_open` | Open a file/folder |
| `list_dir` | List directory contents |

---

## 🛡️ Safety

- Blocks 8 dangerous command patterns (rm -rf, mkfs, fork bomb, etc.)
- Math expressions sanitized before evaluation
- All subprocesses have 10-second timeouts
- API keys stored in `.env` (gitignored)

---

## 📜 License

This project is open source and available for personal use.

---

<div align="center">
<i>Built with ❤️ — Inspired by JARVIS from Iron Man</i>
</div>
