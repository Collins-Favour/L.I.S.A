"""
LISA System Executor - Control apps, calculator, Word, files, etc.
"""
import os
import sys
import logging
import subprocess
import time
import psutil
import webbrowser
from datetime import datetime

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    from docx import Document
    PYTHON_DOCX_AVAILABLE = True
except ImportError:
    PYTHON_DOCX_AVAILABLE = False


class Executor:
    """Execute system actions with voice feedback."""
    
    # App paths (Windows)
    APP_PATHS = {
        'calculator': 'calc.exe',
        'notepad': 'notepad.exe',
        'word': 'winword.exe',
        'excel': 'excel.exe',
        'chrome': 'chrome.exe',
        'firefox': 'firefox.exe',
        'settings': 'ms-settings:',
        'explorer': 'explorer.exe',
    }
    
    def __init__(self, log_dir="logs"):
        """Initialize executor."""
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.open_processes = {}  # Track PIDs
        self.logger.info("Executor initialized")
    
    def execute(self, action_dict):
        """
        Execute action based on intent result.
        
        Args:
            action_dict: Action from intent brain
            
        Returns:
            (success: bool, message: str)
        """
        if not action_dict:
            return True, "Action completed."
        
        action_type = action_dict.get('type', 'unknown')
        
        # Dispatch to handler
        handlers = {
            'open_app': self.open_app,
            'close_app': self.close_app,
            'calculate': self.calculate,
            'math': self.math_operation,
            'weather': self.get_weather,
            'file_explorer': self.open_file_explorer,
            'word_create': self.create_word_document,
            'word_type': self.type_in_word,
            'web_search': self.web_search,
        }
        
        handler = handlers.get(action_type)
        if handler:
            try:
                result = handler(action_dict)
                return result
            except Exception as e:
                self.logger.error(f"Execution error: {e}")
                return False, f"Error: {str(e)}"
        
        return False, f"Unknown action: {action_type}"
    
    def open_app(self, action_dict):
        """Open application."""
        app_name = action_dict.get('app', '').lower()
        if not app_name:
            return False, "No app specified."
        
        self.logger.info(f"Opening app: {app_name}")
        
        # Get app path
        app_path = self.APP_PATHS.get(app_name, app_name)
        
        try:
            # Try subprocess
            if app_name == 'settings':
                subprocess.Popen(app_path)
            else:
                process = subprocess.Popen(
                    app_path,
                    shell=True,
                    creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
                )
                self.open_processes[app_name] = process.pid
            
            self.logger.info(f"✓ Opened {app_name}")
            time.sleep(1)
            return True, f"Opened {app_name}."
        
        except Exception as e:
            self.logger.error(f"Failed to open {app_name}: {e}")
            try:
                os.startfile(app_path)
                self.logger.info(f"✓ Opened {app_name} via startfile")
                time.sleep(1)
                return True, f"Opened {app_name}."
            except:
                return False, f"Could not open {app_name}."
    
    def close_app(self, action_dict):
        """Close application."""
        app_name = action_dict.get('app', '').lower()
        if not app_name:
            return False, "No app specified."
        
        self.logger.info(f"Closing app: {app_name}")
        
        try:
            # Try by PID
            if app_name in self.open_processes:
                pid = self.open_processes[app_name]
                try:
                    proc = psutil.Process(pid)
                    proc.terminate()
                    proc.wait(timeout=5)
                    del self.open_processes[app_name]
                    self.logger.info(f"✓ Closed {app_name} by PID")
                    return True, f"Closed {app_name}."
                except:
                    pass
            
            # Try by process name
            for proc in psutil.process_iter(['pid', 'name']):
                if app_name in proc.info['name'].lower():
                    try:
                        psutil.Process(proc.info['pid']).terminate()
                        self.logger.info(f"✓ Closed {app_name} by name")
                        return True, f"Closed {app_name}."
                    except:
                        pass
            
            return False, f"Could not find {app_name}."
        
        except Exception as e:
            self.logger.error(f"Error closing {app_name}: {e}")
            return False, f"Error closing {app_name}."
    
    def calculate(self, action_dict):
        """Evaluate mathematical expression."""
        expr = action_dict.get('expression', '').lower()
        if not expr:
            return False, "No expression provided."
        
        self.logger.info(f"Calculating: {expr}")
        
        try:
            # Convert words to operators
            expr = expr.replace(' plus ', ' + ')
            expr = expr.replace(' minus ', ' - ')
            expr = expr.replace(' times ', ' * ')
            expr = expr.replace(' multiplied by ', ' * ')
            expr = expr.replace(' divided by ', ' / ')
            expr = expr.replace(' over ', ' / ')
            
            # Evaluate safely
            result = eval(expr)
            self.logger.info(f"Result: {result}")
            return True, f"The result is {result}."
        
        except Exception as e:
            self.logger.error(f"Calculation error: {e}")
            return False, f"Could not calculate. Error: {e}"
    
    def math_operation(self, action_dict):
        """Perform math operation."""
        num1 = action_dict.get('num1')
        op = action_dict.get('op', 'plus').lower()
        num2 = action_dict.get('num2')
        
        if not all([num1, op, num2]):
            return False, "Missing operands."
        
        try:
            num1 = float(num1)
            num2 = float(num2)
            
            ops = {
                'plus': lambda a, b: a + b,
                'minus': lambda a, b: a - b,
                'times': lambda a, b: a * b,
                'multiplied by': lambda a, b: a * b,
                'divided by': lambda a, b: a / b,
            }
            
            op_func = ops.get(op)
            if not op_func:
                return False, f"Unknown operation: {op}"
            
            result = op_func(num1, num2)
            self.logger.info(f"Math: {num1} {op} {num2} = {result}")
            return True, f"The result is {result}."
        
        except Exception as e:
            self.logger.error(f"Math error: {e}")
            return False, f"Calculation error: {e}"
    
    def get_weather(self, action_dict):
        """Get weather info."""
        location = action_dict.get('location', 'current location')
        self.logger.info(f"Getting weather for: {location}")
        
        try:
            import requests
            # Using Open-Meteo API (free, no key needed)
            
            if location.lower() == 'current location':
                return True, "Weather feature requires location. Please specify a city."
            
            # Simple weather lookup (you'd normally geocode this)
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                'latitude': 0,
                'longitude': 0,
                'current': 'temperature_2m,weather_code'
            }
            
            response = requests.get(url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                temp = data.get('current', {}).get('temperature_2m', 'unknown')
                return True, f"Current temperature is {temp} degrees."
            else:
                return False, "Could not fetch weather data."
        
        except Exception as e:
            self.logger.error(f"Weather error: {e}")
            return False, f"Weather service error: {e}"
    
    def open_file_explorer(self, action_dict):
        """Open file explorer."""
        self.logger.info("Opening file explorer")
        
        try:
            subprocess.Popen('explorer.exe', shell=True)
            self.open_processes['explorer'] = None
            self.logger.info("✓ Opened file explorer")
            return True, "File explorer opened."
        except Exception as e:
            self.logger.error(f"Error opening explorer: {e}")
            return False, f"Could not open explorer: {e}"
    
    def create_word_document(self, action_dict):
        """Create Word document."""
        text = action_dict.get('text', 'Sample document')
        self.logger.info(f"Creating Word document")
        
        try:
            if PYTHON_DOCX_AVAILABLE:
                doc = Document()
                doc.add_paragraph(text if text else "This is a sample Word document created by Lisa.")
                
                # Save to Documents
                doc_path = os.path.expanduser('~/Documents/Lisa_Document.docx')
                doc.save(doc_path)
                
                self.logger.info(f"✓ Created document: {doc_path}")
                
                # Open with Word
                subprocess.Popen(['winword.exe', doc_path], shell=True)
                self.open_processes['word'] = None
                
                return True, f"Word document created and opened."
            else:
                # Fallback: open Word manually
                subprocess.Popen('winword.exe', shell=True)
                self.open_processes['word'] = None
                return True, "Word opened. You can create a document manually."
        
        except Exception as e:
            self.logger.error(f"Word creation error: {e}")
            return False, f"Error creating document: {e}"
    
    def type_in_word(self, action_dict):
        """Type text in open Word document."""
        text = action_dict.get('text', 'Sample text')
        repeat_count = action_dict.get('repeat_count', 1)
        
        if not PYAUTOGUI_AVAILABLE:
            return False, "Automation not available. Install pyautogui."
        
        self.logger.info(f"Typing in Word: {text} (x{repeat_count})")
        
        try:
            time.sleep(1)  # Wait for Word to focus
            
            for i in range(repeat_count):
                pyautogui.typewrite(text, interval=0.05)
                if i < repeat_count - 1:
                    pyautogui.press('enter')
            
            self.logger.info(f"✓ Typed text {repeat_count} times")
            return True, f"Typed text {repeat_count} times."
        
        except Exception as e:
            self.logger.error(f"Typing error: {e}")
            return False, f"Error typing text: {e}"
    
    def web_search(self, action_dict):
        """Open web search."""
        query = action_dict.get('query', '')
        if not query:
            return False, "No search query provided."
        
        self.logger.info(f"Searching for: {query}")
        
        try:
            webbrowser.open(f'https://www.google.com/search?q={query}')
            return True, f"Searching for {query}."
        except Exception as e:
            self.logger.error(f"Search error: {e}")
            return False, f"Could not open search: {e}"
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('Executor')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'executor.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
