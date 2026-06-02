import os
import subprocess
import time
import webbrowser

import psutil
import pyautogui
import requests


APP_ALIASES = {
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "notepad": "notepad.exe",
    "explorer": "explorer.exe",
    "file explorer": "explorer.exe",
    "files": "explorer.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "visual studio": "devenv.exe",
    "vs code": "code.exe",
    "visual studio code": "code.exe",
    "code": "code.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "paint": "mspaint.exe",
    "settings": "ms-settings:",
    "control panel": "control.exe",
    "task manager": "taskmgr.exe",
    "paint": "mspaint.exe",
}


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


def resolve_location(name):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    response = requests.get(url, params={"name": name, "count": 1, "language": "en", "format": "json"}, timeout=10)
    response.raise_for_status()
    results = response.json().get("results") or []
    if not results:
        return None
    return results[0]


def get_weather(location_name):
    try:
        location = resolve_location(location_name)
        if not location:
            return False, "I could not find that location."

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
        max_temp = (daily.get("temperature_2m_max") or [None])[0]
        min_temp = (daily.get("temperature_2m_min") or [None])[0]
        code_daily = (daily.get("weather_code") or [None])[0]

        now_text = weather_code_to_text(code_now) if code_now is not None else "unknown"
        day_text = weather_code_to_text(code_daily) if code_daily is not None else "unknown"

        place = f"{location.get('name')}, {location.get('country_code')}"
        speech = (
            f"In {place}, it is {temp_now} degrees and {now_text}. "
            f"Today looks like {day_text} with a high of {max_temp} and a low of {min_temp}."
        )
        return True, speech
    except Exception:
        return False, "I could not fetch the weather right now."


def open_app(name):
    """Open an application on Windows."""
    app_name = name.lower().strip()
    app = APP_ALIASES.get(app_name, name)
    
    try:
        # Method 1: Try subprocess with shell=True (handles both .exe and commands)
        subprocess.Popen(app, shell=True, creationflags=subprocess.CREATE_NEW_CONSOLE)
        return True, f"Opening {name}."
    except Exception as e1:
        try:
            # Method 2: Try os.startfile (native Windows method, good for apps and files)
            os.startfile(app)  # type: ignore[attr-defined]
            return True, f"Opening {name}."
        except Exception as e2:
            try:
                # Method 3: Try direct subprocess call
                subprocess.Popen([app], shell=False)
                return True, f"Opening {name}."
            except Exception as e3:
                return False, f"Could not open {name}. Not found or blocked."


def close_app(name):
    target = APP_ALIASES.get(name, name).lower()
    closed = False
    for proc in psutil.process_iter(["name"]):
        try:
            if proc.info["name"] and proc.info["name"].lower() == target:
                proc.terminate()
                closed = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    if closed:
        return True, f"Closed {name}."
    return False, f"I could not find a running {name}."


def open_url(url):
    webbrowser.open(url)
    return True, f"Opening {url}."


def open_maps(query):
    url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
    webbrowser.open(url)
    return True, f"Opening maps for {query}."


def search_web(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return True, f"Searching for {query}."


def type_text(text, delay=0.02):
    time.sleep(0.5)
    pyautogui.write(text, interval=delay)
    return True, "Typed the text."


def press_enter():
    pyautogui.press("enter")


def open_path(path):
    if os.path.exists(path):
        os.startfile(path)  # type: ignore[attr-defined]
        return True, f"Opening {path}."
    return False, "I could not find that path."


def list_running_apps(limit=10):
    names = []
    for proc in psutil.process_iter(["name"]):
        name = proc.info.get("name")
        if name and name not in names:
            names.append(name)
        if len(names) >= limit:
            break
    return names


def system_usage():
    memory = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=0.5)
    return {
        "ram_percent": int(memory.percent),
        "cpu_percent": int(cpu),
    }
