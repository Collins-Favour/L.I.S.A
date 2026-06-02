import os
import re
from datetime import datetime

from LISA.actions import (
    close_app,
    open_app,
    open_maps,
    open_path,
    open_url,
    search_web,
    system_usage,
    type_text,
)

SPECIAL_FOLDERS = {
    "documents": os.path.expanduser("~\\Documents"),
    "downloads": os.path.expanduser("~\\Downloads"),
    "desktop": os.path.expanduser("~\\Desktop"),
    "pictures": os.path.expanduser("~\\Pictures"),
    "music": os.path.expanduser("~\\Music"),
    "videos": os.path.expanduser("~\\Videos"),
}


def _response(speech, action_type="none", value=""):
    return {
        "speech": speech,
        "action": {
            "type": action_type,
            "value": value,
        },
    }


def split_commands(text):
    parts = re.split(r",|\band then\b|\bthen\b", text, flags=re.IGNORECASE)
    return [part.strip() for part in parts if part.strip()]


def parse_segment(segment):
    lower = segment.lower()

    match = re.match(r"open (.+) and search for (.+)", lower)
    if match:
        return [
            {"action": "open_app", "value": match.group(1).strip()},
            {"action": "search", "value": match.group(2).strip()},
        ]

    match = re.match(r"open (.+) and type (.+)", lower)
    if match:
        return [
            {"action": "open_app", "value": match.group(1).strip()},
            {"action": "type", "value": match.group(2).strip()},
        ]

    match = re.match(r"open (.+) and add (.+)", lower)
    if match:
        return [
            {"action": "open_app", "value": match.group(1).strip()},
            {"action": "add", "value": match.group(2).strip()},
        ]

    return [{"action": "raw", "value": segment.strip()}]


def parse_intents(text):
    commands = []
    for segment in split_commands(text):
        commands.extend(parse_segment(segment))
    return commands


def _classify_intent(text):
    """Classify user intent from text."""
    lower = text.lower()
    
    # Greetings
    if lower in {"hello", "hi", "hey", "good morning", "good afternoon", "good evening"}:
        return "greeting.general"
    if "how are you" in lower:
        return "greeting.status"
    if "what are you doing" in lower:
        return "greeting.activity"
    
    # Memory/Identity
    if "remember my name is" in lower:
        return "memory.name.remember"
    if "what is my name" in lower or "my name" in lower:
        return "memory.name.recall"
    
    # Time & Date
    if any(x in lower for x in ["what is the time", "what time is it", "what's the time", "what's the time"]):
        return "time.current"
    if any(x in lower for x in ["today's date", "what is the date", "what date is it", "what day is it"]):
        return "time.date"
    
    # Weather
    if "weather" in lower:
        return "weather.current"
    if "where am i" in lower:
        return "location.current"
    
    # File Operations
    if lower.startswith("open file"):
        return "file.open"
    if lower.startswith("go to "):
        return "file.navigate"
    
    # Maps
    if "open maps" in lower or "show maps" in lower:
        return "maps.search"
    
    # Application Control
    if lower.startswith("open "):
        return "app.open"
    if lower.startswith("close "):
        return "app.close"
    
    # System Info
    if any(x in lower for x in ["ram usage", "memory usage", "system memory"]):
        return "system.memory"
    if "cpu usage" in lower or "processor usage" in lower:
        return "system.cpu"
    if any(x in lower for x in ["running programs", "running apps", "running applications", "open apps"]):
        return "system.processes"
    
    # Search & Input
    if lower.startswith("search for"):
        return "web.search"
    if lower.startswith("type "):
        return "input.type"
    
    return None


def _handle_raw(raw, memory):
    """Handle raw text input with LISA personality."""
    lower = raw.lower()
    intent = _classify_intent(raw)
    
    # === GREETINGS ===
    if intent == "greeting.general":
        greeting = memory.recall("last_greeting_time")
        hour = datetime.now().hour
        if hour >= 18:
            time_greet = "Good evening"
        elif hour >= 12:
            time_greet = "Good afternoon"
        else:
            time_greet = "Good morning"
        memory.remember("last_greeting_time", datetime.now().isoformat(), persistent=False)
        return [_response(f"{time_greet}. I'm here and ready.")]
    
    if intent == "greeting.status":
        return [_response("I'm operating smoothly. All systems nominal.")]
    
    if intent == "greeting.activity":
        return [_response("Listening carefully and standing by.")]
    
    # === MEMORY ===
    if intent == "memory.name.remember":
        name = raw.split("is", 1)[1].strip() if "is" in raw else ""
        if name:
            memory.remember("user_name", name)
            return [_response(f"Noted. I'll remember you as {name}.")]
        return [_response("I didn't catch your name. Please try again.")]
    
    if intent == "memory.name.recall":
        name = memory.recall("user_name")
        if name:
            return [_response(f"You're {name}.")]
        return [_response("I don't have your name stored yet.")]
    
    # === TIME & DATE ===
    if intent == "time.current":
        now = datetime.now().strftime("%I:%M %p")
        return [_response(f"It's {now}.")]
    
    if intent == "time.date":
        today = datetime.now().strftime("%A, %B %d")
        return [_response(f"Today is {today}.")]
    
    # === WEATHER ===
    if intent == "weather.current":
        match = re.search(r"weather in (.+?)(?:\s+or\s+|$|\.)", lower)
        location = match.group(1).strip() if match else ""
        if not location:
            return [_response("Which location?")]
        return [_response(f"Fetching weather for {location}.", "weather", location)]
    
    if intent == "location.current":
        return [_response("Your device doesn't have location access configured.")]
    
    # === FILE OPERATIONS ===
    if intent == "file.open":
        filename = raw.replace("open file named", "").replace("open file", "").strip()
        if not filename:
            return [_response("Which file should I open?")]
        for base in [os.getcwd(), os.path.expanduser("~\\Documents")]:
            candidate = os.path.join(base, filename)
            if os.path.exists(candidate):
                return [_response(f"Opening {filename}.", "open_file", candidate)]
        return [_response(f"File not found: {filename}.")]
    
    if intent == "file.navigate":
        location = raw[6:].strip().lower()
        if location in SPECIAL_FOLDERS:
            return [_response(f"Navigating to {location}.", "open_file", SPECIAL_FOLDERS[location])]
        expanded = os.path.expanduser(raw[6:].strip())
        return [_response(f"Opening location.", "open_file", expanded)]
    
    # === MAPS ===
    if intent == "maps.search":
        query = raw.replace("open maps", "").replace("show maps", "").strip()
        if not query:
            return [_response("Which location should I map?")]
        return [_response(f"Opening maps for {query}.", "maps", query)]
    
    # === APPLICATION CONTROL ===
    if intent == "app.open":
        target = raw[5:].strip().lower()
        if target in {"chatgpt", "chat gpt"}:
            return [_response("Opening ChatGPT.", "open_url", "https://chat.openai.com")]
        if target.startswith("http") or "." in target:
            url = target if target.startswith("http") else f"https://{target}"
            return [_response(f"Opening {target}.", "open_url", url)]
        return [_response(f"Opening {target}.", "open_app", target)]
    
    if intent == "app.close":
        target = raw[6:].strip()
        if target == "it":
            last_app = memory.recall("last_app")
            if last_app:
                return [_response(f"Closing {last_app}.", "close_app", last_app)]
            return [_response("Nothing to close.")]
        return [_response(f"Closing {target}.", "close_app", target)]
    
    # === SYSTEM INFO ===
    if intent == "system.memory":
        usage = system_usage()
        return [_response(f"RAM at {usage['ram_percent']} percent.")]
    
    if intent == "system.cpu":
        usage = system_usage()
        return [_response(f"CPU at {usage['cpu_percent']} percent.")]
    
    if intent == "system.processes":
        return [_response("Listing processes.", "list_apps", "")]
    
    # === SEARCH & INPUT ===
    if intent == "web.search":
        query = raw.replace("search for", "").strip()
        if not query:
            return [_response("Search for what?")]
        return [_response(f"Searching for {query}.", "search", query)]
    
    if intent == "input.type":
        phrase = raw.replace("type", "").strip()
        if not phrase:
            return [_response("Type what?")]
        return [_response("Typing.", "type", phrase)]
    
    # === FALLBACK ===
    return [_response("I didn't quite catch that. Can you rephrase?")]


def run_command(text, memory):
    """Process user command and return structured responses with LISA personality."""
    memory.remember("last_command", text, persistent=False)
    intents = parse_intents(text)
    responses = []
    
    for command in intents:
        action = command.get("action")
        
        if action == "raw":
            responses.extend(_handle_raw(command["value"], memory))
            continue
        
        if action == "open_app":
            memory.remember("last_app", command["value"], persistent=False)
            responses.append(_response("Starting application.", "open_app", command["value"]))
        
        elif action == "search":
            responses.append(_response("Searching.", "search", command["value"]))
        
        elif action == "type":
            responses.append(_response("Typing.", "type", command["value"]))
        
        elif action == "add":
            numbers = re.findall(r"-?\d+", command["value"])
            if len(numbers) >= 2:
                total = sum(int(n) for n in numbers[:2])
                responses.append(_response(f"Result is {total}.", "type", str(total)))
            else:
                responses.append(_response("Need two numbers."))
        
        else:
            responses.append(_response("I didn't understand that."))
    
    return responses if responses else [_response("I didn't catch that.")]
