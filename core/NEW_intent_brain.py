"""
LISA Intent Brain - Grok integration + local fallback for command interpretation.
"""
import os
import re
import json
import logging
from datetime import datetime


class IntentBrain:
    """Parse commands into structured intents."""
    
    # Command patterns (regex)
    PATTERNS = {
        'open_app': r'open\s+(calculator|notepad|word|excel|chrome|firefox|settings|explorer)',
        'close_app': r'close\s+(calculator|notepad|word|excel|chrome|firefox)',
        'calculate': r'(?:calculate|compute|what is|solve)\s+(.+?)(?:\?|$)',
        'math': r'(\d+)\s+(plus|minus|times|divided by|multiplied by)\s+(\d+)',
        'file_open': r'open\s+file\s+(.+)',
        'file_explorer': r'open\s+(?:file\s+)?explorer',
        'word_create': r'(?:create|open|type in)\s+word|word\s+document',
        'word_type': r'type\s+(?:in\s+word|word)?\s*(.+)',
        'weather': r'(?:weather|temperature|how is it outside)(?:\s+in\s+(.+))?',
        'time': r'(?:what is the )?time',
        'date': r'(?:what is the )?date',
        'web_search': r'search\s+(?:for\s+)?(.+)',
        'control_volume': r'(?:set|turn)\s+volume\s+(?:to|up|down)\s*(.+)?',
        'system_shutdown': r'(?:shutdown|turn off|restart)\s+(?:computer)?',
        'greeting': r'(?:hello|hi|hey|good morning|good afternoon)',
    }
    
    def __init__(self, log_dir="logs", grok_api_key=None):
        """
        Initialize Intent Brain.
        
        Args:
            log_dir: Logging directory
            grok_api_key: Grok API key (optional)
        """
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.grok_api_key = grok_api_key
        self.logger.info("Intent Brain initialized")
    
    def parse(self, command):
        """
        Parse command into structured intent.
        
        Args:
            command: Raw voice command text
            
        Returns:
            Dict with intent, parameters, confidence
        """
        if not command:
            return self._null_intent()
        
        command = command.strip().lower()
        self.logger.info(f"Parsing: {command}")
        
        # Try Grok first (if available)
        if self.grok_api_key:
            result = self._parse_grok(command)
            if result:
                return result
        
        # Local pattern matching
        result = self._parse_local(command)
        self.logger.info(f"Parsed intent: {result['intent']} (confidence: {result['confidence']})")
        
        return result
    
    def _parse_local(self, command):
        """Local pattern-based parsing."""
        # Check each pattern
        for intent, pattern in self.PATTERNS.items():
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return {
                    'intent': intent,
                    'params': match.groups() if match.groups() else (),
                    'full_text': command,
                    'confidence': 0.95,
                    'method': 'local_pattern'
                }
        
        # If no pattern matches, try conversation
        if any(word in command for word in ['hello', 'hi', 'hey', 'how are you', 'thanks', 'goodbye']):
            return {
                'intent': 'conversation',
                'params': (command,),
                'full_text': command,
                'confidence': 0.8,
                'method': 'local_keyword'
            }
        
        # Fallback: unknown
        return self._null_intent(command)
    
    def _parse_grok(self, command):
        """Parse using Grok API (not implemented - requires API key setup)."""
        # TODO: Implement Grok integration when API key provided
        # For now, skip and use local parsing
        return None
    
    def _null_intent(self, command=""):
        """Unknown intent."""
        return {
            'intent': 'unknown',
            'params': (command,),
            'full_text': command,
            'confidence': 0.0,
            'method': 'null'
        }
    
    def generate_response(self, intent_result):
        """
        Generate voice response for intent.
        
        Args:
            intent_result: Result from parse()
            
        Returns:
            Response text and action dict
        """
        intent = intent_result.get('intent', 'unknown')
        params = intent_result.get('params', ())
        
        # Safely get param
        def get_param(index, default=None):
            try:
                return params[index] if index < len(params) else default
            except (IndexError, TypeError):
                return default
        
        # Map intent to response + action
        responses = {
            'greeting': {
                'text': "Hello! I'm here and ready to help.",
                'action': None
            },
            'open_app': {
                'text': f"Opening {get_param(0) or 'application'}.",
                'action': {'type': 'open_app', 'app': get_param(0)}
            },
            'close_app': {
                'text': f"Closing {get_param(0) or 'application'}.",
                'action': {'type': 'close_app', 'app': get_param(0)}
            },
            'calculate': {
                'text': f"Calculating {get_param(0) or 'expression'}.",
                'action': {'type': 'calculate', 'expression': get_param(0)}
            },
            'math': {
                'text': f"Computing {get_param(0)} {get_param(1)} {get_param(2)}.",
                'action': {'type': 'math', 'num1': get_param(0), 'op': get_param(1), 'num2': get_param(2)}
            },
            'weather': {
                'text': f"Checking weather{f' in {get_param(0)}' if get_param(0) else ''}.",
                'action': {'type': 'weather', 'location': get_param(0)}
            },
            'time': {
                'text': f"The time is {datetime.now().strftime('%I:%M %p')}.",
                'action': None
            },
            'date': {
                'text': f"Today is {datetime.now().strftime('%A, %B %d, %Y')}.",
                'action': None
            },
            'file_explorer': {
                'text': "Opening file explorer.",
                'action': {'type': 'file_explorer', 'path': None}
            },
            'word_create': {
                'text': "Opening Word document.",
                'action': {'type': 'word_create', 'text': None}
            },
            'word_type': {
                'text': f"Typing in Word: {get_param(0) or 'text'}",
                'action': {'type': 'word_type', 'text': get_param(0)}
            },
            'web_search': {
                'text': f"Searching for {get_param(0) or 'query'}.",
                'action': {'type': 'web_search', 'query': get_param(0)}
            },
            'conversation': {
                'text': self._conversation_response(get_param(0) or ""),
                'action': None
            },
            'unknown': {
                'text': "I didn't quite understand that. Can you rephrase?",
                'action': None
            }
        }
        
        result = responses.get(intent, responses['unknown'])
        return result['text'], result['action']
    
    def _conversation_response(self, text):
        """Generate conversational response."""
        greetings = ["Hello!", "Hi there!", "Hey!", "Good to see you!"]
        questions = [
            "How can I assist?",
            "What can I do for you?",
            "What would you like me to do?"
        ]
        
        if any(word in text for word in ['how are you', 'how do you do']):
            return "I'm doing great! How can I help you today?"
        elif any(word in text for word in ['thank', 'thanks']):
            return "You're welcome! Anything else?"
        elif any(word in text for word in ['goodbye', 'bye', 'see you']):
            return "Goodbye! Talk to you soon."
        else:
            import random
            return random.choice(greetings) + " " + random.choice(questions)
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('IntentBrain')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'intent_brain.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
