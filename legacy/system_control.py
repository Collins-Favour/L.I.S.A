"""
System Control Module - Handles app management, calculations, and document automation.
"""
import os
import subprocess
import time
import webbrowser

import psutil
import pyautogui
import requests


class AppManager:
    """Manage application launching and closing."""
    
    APP_PATHS = {
        # Common Windows applications
        'calculator': 'calc.exe',
        'calc': 'calc.exe',
        'notepad': 'notepad.exe',
        'file explorer': 'explorer.exe',
        'explorer': 'explorer.exe',
        'chrome': 'chrome.exe',
        'google chrome': 'chrome.exe',
        'firefox': 'firefox.exe',
        'edge': 'msedge.exe',
        'vs code': 'code.exe',
        'code': 'code.exe',
        'visual studio code': 'code.exe',
        'word': 'winword.exe',
        'excel': 'excel.exe',
        'powerpoint': 'powerpnt.exe',
        'paint': 'mspaint.exe',
        'task manager': 'taskmgr.exe',
        'settings': 'ms-settings:',
    }
    
    @staticmethod
    def open_app(app_name):
        """Open an application."""
        app_name_lower = app_name.lower().strip()
        app_path = AppManager.APP_PATHS.get(app_name_lower, app_name)
        
        try:
            # Try subprocess with shell
            subprocess.Popen(
                app_path,
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            return True, f"Opening {app_name}"
        except Exception as e1:
            try:
                # Try os.startfile
                os.startfile(app_path)  # type: ignore[attr-defined]
                return True, f"Opening {app_name}"
            except Exception as e2:
                return False, f"Could not open {app_name}"
    
    @staticmethod
    def close_app(app_name):
        """Close a running application."""
        app_name_lower = app_name.lower().strip()
        
        # Convert app name to executable name
        exe_name = AppManager.APP_PATHS.get(app_name_lower, f"{app_name}.exe").lower()
        if exe_name.endswith('.exe'):
            exe_name = exe_name[:-4]  # Remove .exe for matching
        
        closed = False
        try:
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    proc_name = proc.info['name'].lower()
                    if exe_name in proc_name or proc_name.replace('.exe', '') == exe_name:
                        proc.terminate()
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        except Exception as e:
            pass
        
        if closed:
            return True, f"Closed {app_name}"
        return False, f"Could not find running {app_name}"
    
    @staticmethod
    def list_running_apps():
        """List running applications."""
        apps = []
        try:
            for proc in psutil.process_iter(['name']):
                try:
                    apps.append(proc.info['name'])
                except psutil.NoSuchProcess:
                    pass
        except Exception:
            pass
        return apps[:10]  # Return first 10


class Calculator:
    """Handle calculator operations."""
    
    @staticmethod
    def calculate(expression):
        """Evaluate a mathematical expression."""
        try:
            # Use Python's eval (safe for simple math)
            result = eval(expression, {"__builtins__": {}}, {})
            return True, f"The result is {result}"
        except Exception as e:
            return False, f"Could not calculate {expression}"
    
    @staticmethod
    def open_and_calculate(expression):
        """Open calculator and perform calculation."""
        # Open calculator
        success, msg = AppManager.open_app('calculator')
        if not success:
            return False, msg
        
        # Wait for calc to open
        time.sleep(1)
        
        # Perform calculation
        calc_success, calc_msg = Calculator.calculate(expression)
        return calc_success, calc_msg


class WordAutomation:
    """Handle Word document automation."""
    
    @staticmethod
    def create_and_populate(text, repeat_count=1, save_path=None):
        """Create a Word document and populate it with text."""
        try:
            from docx import Document
            
            # Create document
            doc = Document()
            
            # Add text
            for _ in range(repeat_count):
                doc.add_paragraph(text)
            
            # Save document
            if save_path is None:
                save_path = os.path.join(os.path.expanduser("~\\Documents"), "lisa_document.docx")
            
            doc.save(save_path)
            return True, f"Created document with {repeat_count} repetitions at {save_path}"
        
        except ImportError:
            return False, "python-docx is not installed"
        except Exception as e:
            return False, f"Error creating document: {e}"
    
    @staticmethod
    def open_word_and_type(text, repeat_count=1):
        """Open Word and type text using pyautogui."""
        # Open Word
        success, msg = AppManager.open_app('word')
        if not success:
            return False, msg
        
        # Wait for Word to open
        time.sleep(3)
        
        # Click in document area
        pyautogui.click(400, 300)
        time.sleep(0.5)
        
        # Type text
        try:
            for i in range(repeat_count):
                pyautogui.typewrite(text, interval=0.01)
                if i < repeat_count - 1:
                    pyautogui.press('enter')
            return True, f"Typed {text} {repeat_count} times in Word"
        except Exception as e:
            return False, f"Error typing in Word: {e}"


class FileManager:
    """Handle file operations."""
    
    @staticmethod
    def open_file(file_path):
        """Open a file or folder."""
        try:
            if os.path.exists(file_path):
                os.startfile(file_path)  # type: ignore[attr-defined]
                return True, f"Opened {file_path}"
            return False, f"File not found: {file_path}"
        except Exception as e:
            return False, f"Could not open file: {e}"
    
    @staticmethod
    def open_explorer(path=None):
        """Open file explorer at a specific path."""
        if path is None:
            path = os.path.expanduser("~\\Documents")
        
        return FileManager.open_file(path)


class WeatherManager:
    """Handle weather queries."""
    
    @staticmethod
    def get_weather(location):
        """Get weather for a location."""
        try:
            # Geocode location
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"
            geo_response = requests.get(
                geo_url,
                params={"name": location, "count": 1, "language": "en", "format": "json"},
                timeout=5
            )
            geo_response.raise_for_status()
            
            results = geo_response.json().get("results", [])
            if not results:
                return False, f"Location {location} not found"
            
            loc = results[0]
            lat, lon = loc["latitude"], loc["longitude"]
            
            # Get weather
            weather_url = "https://api.open-meteo.com/v1/forecast"
            weather_response = requests.get(
                weather_url,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min,weather_code",
                    "timezone": "auto"
                },
                timeout=5
            )
            weather_response.raise_for_status()
            
            data = weather_response.json()
            current = data.get("current", {})
            
            temp = current.get("temperature_2m", "unknown")
            code = current.get("weather_code", 0)
            place = f"{loc.get('name')}, {loc.get('country_code')}"
            
            condition_map = {
                0: "clear sky",
                1: "mainly clear",
                2: "partly cloudy",
                3: "overcast",
                45: "foggy",
                61: "rain",
                63: "moderate rain",
                65: "heavy rain",
                71: "snow",
                80: "rain showers",
                95: "thunderstorm"
            }
            condition = condition_map.get(code, "unknown conditions")
            
            message = f"In {place}, it is {temp} degrees and {condition}"
            return True, message
        
        except Exception as e:
            return False, f"Could not fetch weather: {e}"
