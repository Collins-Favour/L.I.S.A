import datetime
import json
import os
import platform
import re
import subprocess
import sys
import time
import webbrowser

import feedparser
import pyttsx3
import requests
import speech_recognition as sr


def load_config(path):
    abs_path = os.path.abspath(path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"Config not found: {abs_path}")
    with open(abs_path, "r", encoding="utf-8") as handle:
        cfg = json.load(handle)
    cfg["_config_dir"] = os.path.dirname(abs_path)
    return cfg


def init_tts(cfg):
    engine = pyttsx3.init()
    engine.setProperty("rate", cfg["voice"].get("rate", 175))
    engine.setProperty("volume", cfg["voice"].get("volume", 1.0))

    gender = cfg["voice"].get("gender", "female").lower()
    language = cfg["voice"].get("language", "en_US").lower().replace("-", "_")

    selected = None
    for voice in engine.getProperty("voices"):
        voice_name = (voice.name or "").lower()
        voice_id = (voice.id or "").lower()
        voice_langs = " ".join([str(x).lower() for x in getattr(voice, "languages", [])])

        is_gender_match = gender in voice_name or gender in voice_id
        is_language_match = language in voice_langs or language.replace("_", "-") in voice_langs
        is_us_match = "en_us" in voice_langs or "en-us" in voice_langs

        if gender == "female" and ("zira" in voice_name or "zira" in voice_id):
            selected = voice
            break

        if is_gender_match and (is_language_match or is_us_match):
            selected = voice
            break

    if selected:
        engine.setProperty("voice", selected.id)

    return engine


def say(engine, text, notify=None):
    print(f"Lisa: {text}")
    if notify:
        notify("Lisa", text)
    engine.say(text)
    engine.runAndWait()


def listen(recognizer, microphone, vosk_model=None, timeout=8, phrase_time_limit=10):
    with microphone as source:
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

    try:
        if vosk_model:
            # Some SpeechRecognition versions don't accept a model argument; use instance attribute.
            recognizer.vosk_model = vosk_model
            return recognizer.recognize_vosk(audio).lower()
        return recognizer.recognize_google(audio).lower()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        return ""
    except Exception:
        # If Vosk is misconfigured, fall back to silence and let the app continue.
        return ""


def weather_code_to_text(code):
    mapping = {
        0: "clear sky",
        1: "mainly clear",
        2: "partly cloudy",
        3: "overcast",
        45: "fog",
        48: "depositing rime fog",
        51: "light drizzle",
        53: "moderate drizzle",
        55: "dense drizzle",
        56: "light freezing drizzle",
        57: "dense freezing drizzle",
        61: "slight rain",
        63: "moderate rain",
        65: "heavy rain",
        66: "light freezing rain",
        67: "heavy freezing rain",
        71: "slight snow",
        73: "moderate snow",
        75: "heavy snow",
        77: "snow grains",
        80: "slight rain showers",
        81: "moderate rain showers",
        82: "violent rain showers",
        85: "slight snow showers",
        86: "heavy snow showers",
        95: "thunderstorm",
        96: "thunderstorm with slight hail",
        99: "thunderstorm with heavy hail",
    }
    return mapping.get(code, "unknown conditions")


def resolve_location(query, fallback):
    name = query or fallback
    url = "https://geocoding-api.open-meteo.com/v1/search"
    response = requests.get(url, params={"name": name, "count": 1, "language": "en", "format": "json"}, timeout=10)
    response.raise_for_status()
    payload = response.json()
    results = payload.get("results") or []
    if not results:
        return None
    return results[0]


def get_weather(location_name, cfg):
    location = resolve_location(location_name, cfg["location"])
    if not location:
        return None

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "auto",
    }
    response = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    current = data.get("current", {})
    daily = data.get("daily", {})
    temp_now = current.get("temperature_2m")
    code_now = current.get("weather_code")
    wind = current.get("wind_speed_10m")

    max_temp = (daily.get("temperature_2m_max") or [None])[0]
    min_temp = (daily.get("temperature_2m_min") or [None])[0]
    code_daily = (daily.get("weather_code") or [None])[0]

    return {
        "place": f"{location.get('name')}, {location.get('country_code')}",
        "temp_now": temp_now,
        "code_now": code_now,
        "wind": wind,
        "max_temp": max_temp,
        "min_temp": min_temp,
        "code_daily": code_daily,
    }


def extract_location(command):
    match = re.search(r"\b(?:in|for)\s+([a-zA-Z\s,.-]+)$", command)
    if match:
        return match.group(1).strip()
    return ""


def get_news(cfg, limit=5):
    items = []
    for feed_url in cfg.get("news_feeds", []):
        feed = feedparser.parse(feed_url)
        for entry in feed.entries[:limit]:
            title = entry.get("title")
            if title:
                items.append(title)
        if len(items) >= limit:
            break
    return items[:limit]


def open_target(command, cfg):
    target = command.replace("open", "", 1).strip()
    if not target:
        return False

    apps = cfg.get("apps", {})
    for key, value in apps.items():
        if target == key.lower():
            if platform.system().lower() == "windows":
                os.startfile(value)  # type: ignore[attr-defined]
            else:
                subprocess.Popen([value])
            return True

    if re.match(r"^https?://", target) or "." in target:
        url = target if re.match(r"^https?://", target) else f"https://{target}"
        webbrowser.open(url)
        return True

    return False


def handle_command(command, engine, cfg, notify=None):
    if not command:
        return

    if "weather" in command or "forecast" in command:
        location = extract_location(command)
        weather = get_weather(location, cfg)
        if not weather:
            say(engine, "I could not find that location.", notify)
            return
        now_text = weather_code_to_text(weather["code_now"]) if weather["code_now"] is not None else "unknown"
        day_text = weather_code_to_text(weather["code_daily"]) if weather["code_daily"] is not None else "unknown"
        say(
            engine,
            f"In {weather['place']}, it is {weather['temp_now']} degrees and {now_text}. "
            f"Today looks like {day_text} with a high of {weather['max_temp']} and a low of {weather['min_temp']}.",
            notify,
        )
        return

    if "news" in command or "updates" in command:
        headlines = get_news(cfg)
        if not headlines:
            say(engine, "I could not fetch any updates right now.", notify)
            return
        say(engine, "Here are the latest headlines.", notify)
        for item in headlines:
            say(engine, item, notify)
        return

    if command.startswith("open "):
        if not open_target(command, cfg):
            say(engine, "I could not open that.", notify)
        return

    if "time" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        say(engine, f"It is {now}.", notify)
        return

    if "date" in command or "day" in command:
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        say(engine, f"Today is {today}.", notify)
        return

    if "stop" in command or "exit" in command or "quit" in command:
        say(engine, "Goodbye.", notify)
        raise SystemExit(0)

    say(engine, "I am not sure how to help with that yet.", notify)


class LisaAssistant:
    def __init__(self, cfg, notify=None, on_user_text=None, on_heard_text=None, device_index=None):
        self.cfg = cfg
        self.notify = notify
        self.on_user_text = on_user_text
        self.on_heard_text = on_heard_text

        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone(device_index=device_index)
        with self.microphone as source:
            # Calibrate once to reduce repeated timeouts from constant re-adjusting.
            self.recognizer.adjust_for_ambient_noise(source, duration=0.8)

        self.vosk_model = None
        vosk_path = cfg.get("speech", {}).get("vosk_model_path")
        config_dir = cfg.get("_config_dir") or os.getcwd()
        if vosk_path and not os.path.isabs(vosk_path):
            vosk_path = os.path.join(config_dir, vosk_path)

        if vosk_path and os.path.isdir(vosk_path):
            try:
                import vosk

                self.vosk_model = vosk.Model(vosk_path)
            except Exception:
                self.vosk_model = None
        elif vosk_path:
            self.vosk_model = None

        self.engine = init_tts(cfg)
        self.wake_word = cfg.get("wake_word", "lisa").lower()

    def say(self, text):
        say(self.engine, text, self.notify)

    def listen_once(self):
        return listen(self.recognizer, self.microphone, self.vosk_model)

    def process_text(self, text):
        if text is None:
            self.say("I did not hear you. Please try again.")
            return

        if not text:
            return

        if self.on_heard_text:
            self.on_heard_text(text)

        if self.wake_word in text:
            command = text.replace(self.wake_word, "").strip()
            if not command:
                self.say("Yes? How can I help?")
                command = self.listen_once()
            if command is None or not command:
                self.say("I did not quite get that. Please repeat.")
                return
            if self.on_user_text:
                self.on_user_text(command)
            handle_command(command, self.engine, self.cfg, self.notify)


def main():
    cfg = load_config("config.json")
    assistant = LisaAssistant(cfg)

    assistant.say("Lisa is ready. Say my name to begin.")

    while True:
        text = assistant.listen_once()
        if not text:
            continue

        assistant.process_text(text)

        time.sleep(0.2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
