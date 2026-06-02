"""
LISA Core Brain - Orchestrates intent recognition, execution, and response.
"""
import os
import re

from LISA.intent_router import IntentRouter, ResponseGenerator
from LISA.system_control import (
    AppManager, Calculator, WordAutomation, FileManager, WeatherManager
)
from LISA.tts_engine import speak, speak_blocking


class LISABrain:
    """Core decision engine for LISA."""
    
    def __init__(self):
        """Initialize LISA brain."""
        self.app_manager = AppManager()
        self.calculator = Calculator()
        self.word_automation = WordAutomation()
        self.file_manager = FileManager()
        self.weather = WeatherManager()
        self.router = IntentRouter()
        self.response_gen = ResponseGenerator()
        self._log("[BRAIN] Initialized")
    
    def process_command(self, text):
        """
        Process user command and return response.
        
        Args:
            text: User input text
            
        Returns:
            Response string to be spoken
        """
        self._log(f"[BRAIN] Processing: {text}")
        
        # Parse intent
        intent_dict = self.router.parse(text)
        self._log(f"[BRAIN] Intent: {intent_dict['intent']}")
        
        # Execute based on intent
        intent = intent_dict['intent']
        params = intent_dict['params']
        full_params = intent_dict['full_params']
        
        result = None
        
        try:
            if intent == 'open_app':
                result = self.app_manager.open_app(params)
            
            elif intent == 'close_app':
                result = self.app_manager.close_app(params)
            
            elif intent == 'calculate':
                # Parse expression
                expr = params.replace('plus', '+').replace('minus', '-') \
                    .replace('times', '*').replace('multiplied by', '*') \
                    .replace('divided by', '/').replace('by', '*')
                result = self.calculator.calculate(expr)
            
            elif intent == 'weather':
                result = self.weather.get_weather(params)
            
            elif intent == 'time':
                from datetime import datetime
                time_str = datetime.now().strftime('%I:%M %p')
                result = (True, f"It is {time_str}")
            
            elif intent == 'date':
                from datetime import datetime
                date_str = datetime.now().strftime('%A, %B %d, %Y')
                result = (True, f"Today is {date_str}")
            
            elif intent == 'word_create':
                if len(full_params) >= 2:
                    text_to_write = full_params[0]
                    repeat_count = int(full_params[1])
                    result = self.word_automation.create_and_populate(text_to_write, repeat_count)
                else:
                    result = (False, "Could not parse Word command")
            
            elif intent == 'open_file':
                result = self.file_manager.open_file(params)
            
            elif intent == 'open_explorer':
                result = self.file_manager.open_explorer(params)
            
            elif intent == 'web_search':
                import webbrowser
                url = f"https://www.google.com/search?q={params.replace(' ', '+')}"
                webbrowser.open(url)
                result = (True, f"Searching for {params}")
            
            elif intent == 'conversation':
                response = self.response_gen.generate(intent_dict)
                result = (True, response)
            
            else:
                result = (False, f"Unknown intent: {intent}")
        
        except Exception as e:
            self._log(f"[BRAIN] Error: {e}")
            result = (False, f"Error: {str(e)}")
        
        # Generate response
        if result:
            success, message = result
            response = message if success else f"Failed: {message}"
        else:
            response = self.response_gen.generate(intent_dict)
        
        self._log(f"[BRAIN] Response: {response}")
        return response
    
    def _log(self, message):
        """Log message."""
        print(message)
        try:
            log_dir = os.path.join(os.getcwd(), "logs")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "brain.log"), "a", encoding="utf-8") as f:
                f.write(message + "\n")
        except:
            pass


# Global LISA instance
_lisa_brain = None


def get_brain():
    """Get or create global LISA brain."""
    global _lisa_brain
    if _lisa_brain is None:
        _lisa_brain = LISABrain()
    return _lisa_brain


def process(text):
    """Process user command and return response."""
    return get_brain().process_command(text)
