"""
JARVIS Web Server — Flask backend with Groq LLM + full action execution.
All actions (open URLs, apps, system commands) run server-side on the host machine.
"""

import json
import os
import re
import subprocess
import webbrowser

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import requests as http_requests

from skills import system, notes, weather, clipboard, file_ops, search as web_search, reminder, apps

load_dotenv()

app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-8b-instant"

conversation_history = []
MAX_HISTORY = 10

SYSTEM_PROMPT = """You are JARVIS, a voice AI assistant running on a Linux desktop. Reply ONLY with one valid JSON object.

ACTIONS:
{"action":"speak","text":"your reply"}
{"action":"joke","text":"a funny joke"}
{"action":"open_url","url":"https://youtube.com"}
{"action":"open_app","app":"chrome"}
{"action":"web_search","query":"search term"}
{"action":"run_command","command":"linux command"}
{"action":"calculate","expression":"5*6"}
{"action":"reminder","message":"text","minutes":5}
{"action":"cancel_reminder"}
{"action":"get_battery"}
{"action":"get_volume"}
{"action":"set_volume","level":70}
{"action":"get_ip"}
{"action":"weather","city":"Chennai"}
{"action":"add_note","text":"buy groceries"}
{"action":"read_notes"}
{"action":"clear_notes"}
{"action":"clipboard_read"}
{"action":"clipboard_write","text":"text"}
{"action":"file_open","path":"~/Downloads"}
{"action":"find_file","name":"final.pdf"}
{"action":"list_dir","path":"~/Desktop"}

RULES:
- Reply ONLY one JSON object, nothing else
- Max 20 words in text fields
- Be witty, calm, sharp like JARVIS from Iron Man
- Call user "sir" sometimes
- This is Ubuntu/Linux — use Linux commands and paths

URL RULES:
- For "open youtube" → {"action":"open_url","url":"https://www.youtube.com"}
- For "open google" → {"action":"open_url","url":"https://www.google.com"}
- For "open leetcode" → {"action":"open_url","url":"https://leetcode.com"}
- For "open github" → {"action":"open_url","url":"https://github.com"}
- For "open instagram" → {"action":"open_url","url":"https://www.instagram.com"}
- For "open whatsapp" → {"action":"open_url","url":"https://web.whatsapp.com"}
- For "open gmail" → {"action":"open_url","url":"https://mail.google.com"}
- For "open chatgpt" → {"action":"open_url","url":"https://chat.openai.com"}
- Always use full https:// URLs

APP RULES:
- For "open chrome" → {"action":"open_app","app":"chrome"}
- For "open files" or "open file manager" → {"action":"open_app","app":"files"}
- For "open terminal" → {"action":"open_app","app":"terminal"}
- For "open calculator" → {"action":"open_app","app":"calculator"}
- For "open settings" → {"action":"open_app","app":"settings"}

FIND FILE RULES:
- For "find final.pdf" → {"action":"find_file","name":"final.pdf"}
- For "where is report.docx" → {"action":"find_file","name":"report.docx"}
- For "search for notes.txt" → {"action":"find_file","name":"notes.txt"}

EXAMPLES:
User: open youtube → {"action":"open_url","url":"https://www.youtube.com"}
User: open chrome and go to leetcode → {"action":"open_url","url":"https://leetcode.com"}
User: battery → {"action":"get_battery"}
User: find final.pdf → {"action":"find_file","name":"final.pdf"}
User: open files → {"action":"open_app","app":"files"}
User: weather delhi → {"action":"weather","city":"Delhi"}
User: 5 times 6 → {"action":"calculate","expression":"5*6"}
User: what time → {"action":"run_command","command":"date '+%I:%M %p'"}
User: volume 50 → {"action":"set_volume","level":50}
User: hello → {"action":"speak","text":"Online and ready, sir."}
User: note buy milk → {"action":"add_note","text":"buy milk"}"""


BLOCKED = ["rm -rf /", "rm -rf /*", "mkfs", "dd if=", ":(){:|:&};:", "> /dev/sda", "chmod -R 777 /", "mv / "]


def extract_json(text):
    """Extract JSON from LLM response — tries multiple strategies."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    cleaned = re.sub(r'```(?:json)?\s*', '', text).strip().rstrip('`')
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    return None


def find_file(name):
    """Search for a file by name in common directories."""
    if not name or not name.strip():
        return "No filename provided, sir."
    name = name.strip()
    home = os.path.expanduser("~")
    search_dirs = [home, os.path.join(home, "Desktop"), os.path.join(home, "Downloads"),
                   os.path.join(home, "Documents"), os.path.join(home, "Projects")]
    try:
        result = subprocess.run(
            ["find"] + search_dirs + ["-maxdepth", "4", "-iname", f"*{name}*", "-type", "f"],
            capture_output=True, text=True, timeout=8
        )
        files = [f for f in result.stdout.strip().split("\n") if f]
        if not files:
            return f"Couldn't find '{name}' anywhere, sir."
        if len(files) == 1:
            return f"Found it: {files[0]}"
        brief = "\n".join(files[:5])
        extra = f" and {len(files)-5} more" if len(files) > 5 else ""
        return f"Found {len(files)} matches:\n{brief}{extra}"
    except subprocess.TimeoutExpired:
        return "Search took too long, sir."
    except Exception as e:
        return f"Search failed: {str(e)[:80]}"


def execute_action(action):
    """Execute a parsed JSON action and return result for the frontend."""
    action_type = action.get("action", "").lower().strip()
    result = {"text": "", "action_type": action_type, "executed": True}

    try:
        if action_type == "speak":
            result["text"] = action.get("text", "...")

        elif action_type == "joke":
            result["text"] = action.get("text", "I'm not feeling funny right now, sir.")

        elif action_type == "open_url":
            url = action.get("url", "")
            if url:
                if not url.startswith("http"):
                    url = "https://" + url
                webbrowser.open(url)
                domain = url.split("//")[-1].split("/")[0].replace("www.", "")
                result["text"] = f"Opening {domain} for you, sir."
            else:
                result["text"] = "No URL provided, sir."
                result["executed"] = False

        elif action_type == "open_app":
            app_name = action.get("app", "")
            result["text"] = apps.open_app(app_name)

        elif action_type == "web_search":
            query = action.get("query", "")
            if query:
                webbrowser.open(f"https://duckduckgo.com/?q={query.replace(' ', '+')}")
                try:
                    search_results = web_search.search(query)
                    brief = search_results[:200].split(". ")[0] if search_results else ""
                    result["text"] = f"Here's what I found for '{query}': {brief}" if brief else f"Opened search for '{query}', sir."
                except Exception:
                    result["text"] = f"Opened search for '{query}', sir."
            else:
                result["text"] = "No search query, sir."
                result["executed"] = False

        elif action_type == "run_command":
            cmd = action.get("command", "")
            if not cmd:
                result["text"] = "No command to run, sir."
                result["executed"] = False
            elif any(b in cmd.lower() for b in BLOCKED):
                result["text"] = "That command is too dangerous, sir."
                result["executed"] = False
            else:
                try:
                    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                    output = proc.stdout.strip() or proc.stderr.strip() or "Command executed, sir."
                    if len(output) > 300:
                        output = output[:300] + "..."
                    result["text"] = output
                except subprocess.TimeoutExpired:
                    result["text"] = "Command timed out, sir."
                except Exception as e:
                    result["text"] = f"Command failed: {str(e)[:100]}"
                    result["executed"] = False

        elif action_type == "calculate":
            expr = action.get("expression", "")
            allowed = set("0123456789+-*/().% ")
            if expr and all(c in allowed for c in expr):
                try:
                    result["text"] = f"The answer is {eval(expr)}"
                except ZeroDivisionError:
                    result["text"] = "Cannot divide by zero, sir."
                except Exception:
                    result["text"] = "Couldn't calculate that, sir."
                    result["executed"] = False
            else:
                result["text"] = "Invalid expression, sir."
                result["executed"] = False

        elif action_type == "reminder":
            msg = action.get("message", "Time's up")
            mins = action.get("minutes", 5)
            try:
                mins = float(mins)
            except (ValueError, TypeError):
                mins = 5
            result["text"] = reminder.set_reminder(msg, mins)

        elif action_type == "cancel_reminder":
            result["text"] = reminder.cancel_all()

        elif action_type == "get_battery":
            result["text"] = system.get_battery()

        elif action_type == "get_volume":
            result["text"] = system.get_volume()

        elif action_type == "set_volume":
            try:
                level = int(action.get("level", 70))
            except (ValueError, TypeError):
                level = 70
            result["text"] = system.set_volume(level)

        elif action_type == "get_ip":
            result["text"] = system.get_ip()

        elif action_type == "weather":
            result["text"] = weather.get_weather(action.get("city", ""))

        elif action_type == "add_note":
            result["text"] = notes.add_note(action.get("text", ""))

        elif action_type == "read_notes":
            result["text"] = notes.read_notes()

        elif action_type == "clear_notes":
            result["text"] = notes.clear_notes()

        elif action_type == "clipboard_read":
            result["text"] = clipboard.read_clipboard()

        elif action_type == "clipboard_write":
            result["text"] = clipboard.write_clipboard(action.get("text", ""))

        elif action_type == "find_file":
            result["text"] = find_file(action.get("name", ""))

        elif action_type == "file_open":
            result["text"] = file_ops.open_file(action.get("path", ""))

        elif action_type == "list_dir":
            result["text"] = file_ops.list_directory(action.get("path", "~"))

        else:
            result["text"] = action.get("text", f"I don't know how to do '{action_type}', sir.")
            result["executed"] = False

    except Exception as e:
        print(f"[EXEC] Error in {action_type}: {e}")
        result["text"] = f"Action failed: {str(e)[:100]}"
        result["executed"] = False

    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        return jsonify({"error": "Groq API key not set. Add it to .env file."}), 400

    data = request.get_json()
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for entry in conversation_history[-MAX_HISTORY:]:
        messages.append({"role": "user", "content": entry["user"]})
        messages.append({"role": "assistant", "content": entry["assistant"]})
    messages.append({"role": "user", "content": user_message})

    try:
        resp = http_requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={"model": GROQ_MODEL, "messages": messages, "max_tokens": 150, "temperature": 0.2},
            timeout=15,
        )
        resp.raise_for_status()
        raw_text = resp.json()["choices"][0]["message"]["content"].strip()
    except http_requests.ConnectionError:
        return jsonify({"error": "Cannot connect to Groq. Check your internet connection."}), 503
    except http_requests.Timeout:
        return jsonify({"error": "Groq API timed out. Try again."}), 504
    except http_requests.HTTPError as e:
        detail = ""
        try:
            detail = e.response.json().get("error", {}).get("message", "")
        except Exception:
            detail = str(e)
        return jsonify({"error": f"Groq API error: {detail[:200]}"}), 500
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)[:150]}"}), 500

    print(f"[GROQ] Raw: {raw_text}")

    action = extract_json(raw_text)
    if not action or "action" not in action:
        fallback = raw_text[:150].split("\n")[0]
        action = {"action": "speak", "text": fallback}

    print(f"[EXEC] {action}")

    result = execute_action(action)

    conversation_history.append({"user": user_message, "assistant": raw_text})
    if len(conversation_history) > MAX_HISTORY:
        conversation_history.pop(0)

    return jsonify({
        "response": result["text"],
        "action": result["action_type"],
        "executed": result["executed"],
    })


@app.route("/api/clear", methods=["POST"])
def clear():
    conversation_history.clear()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        print("\n⚠  GROQ_API_KEY not set!")
        print("   1. Get your free key: https://console.groq.com/keys")
        print("   2. Paste it in the .env file")
        print("   3. Restart this server\n")
    else:
        print(f"✓ Groq API key loaded | Model: {GROQ_MODEL}")
    print("🚀 JARVIS Web UI → http://localhost:5000\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
