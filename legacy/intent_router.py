"""
Intent Routing System - Understands user commands and routes to proper handlers.
"""
import re
from datetime import datetime


class IntentRouter:
    """Route user commands to appropriate handlers."""
    
    # Intent categories
    INTENTS = {
        'open_app': r'(?:open|launch|start)\s+(.+?)(?:\s+and|$)',
        'close_app': r'(?:close|quit|exit|stop)\s+(.+?)$',
        'calculate': r'(?:calculate|what is|compute|add|subtract|multiply|divide)\s+(.+)',
        'weather': r'(?:weather|temperature|forecast)\s+(?:in|for)\s+(.+)',
        'time': r'(?:what is the time|what\'s the time|current time|tell me the time)',
        'date': r'(?:what is the date|what\'s the date|today\'s date|current date|what day is it)',
        'word_create': r'(?:create|open|write|type)\s+(?:word|document|doc)(?:\s+and\s+)(?:type|write)\s+(.+)\s+(\d+)\s+times',
        'open_file': r'(?:open|load|read)\s+(?:file|file named|file called)\s+(.+)',
        'open_explorer': r'(?:open|show)\s+(?:file explorer|explorer|files|folder)\s+(.+)?',
        'web_search': r'(?:search|google|look up|find)\s+(?:for|)\s+(.+)',
        'conversation': r'(?:hi|hello|hey|how are you|what are you doing|thanks|goodbye)'
    }
    
    @staticmethod
    def parse(text):
        """Parse user input and return intent and parameters."""
        text_lower = text.lower().strip()
        
        for intent_name, pattern in IntentRouter.INTENTS.items():
            match = re.search(pattern, text_lower)
            if match:
                groups = match.groups()
                return {
                    'intent': intent_name,
                    'params': groups[0] if groups else None,
                    'full_params': groups,
                    'confidence': 0.9
                }
        
        # Default: conversation
        return {
            'intent': 'conversation',
            'params': text,
            'full_params': (text,),
            'confidence': 0.5
        }


class ResponseGenerator:
    """Generate appropriate responses for intents."""
    
    @staticmethod
    def generate(intent_dict, execution_result=None):
        """Generate response for an intent."""
        intent = intent_dict.get('intent')
        params = intent_dict.get('params')
        
        # If execution result available, use it
        if execution_result:
            success, message = execution_result
            return message if success else f"Failed: {message}"
        
        # Generate contextual response based on intent
        responses = {
            'open_app': f"Opening {params}",
            'close_app': f"Closing {params}",
            'calculate': f"Calculating {params}",
            'weather': f"Fetching weather for {params}",
            'time': f"It is {datetime.now().strftime('%I:%M %p')}",
            'date': f"Today is {datetime.now().strftime('%A, %B %d, %Y')}",
            'word_create': f"Creating Word document with text",
            'open_file': f"Opening file {params}",
            'open_explorer': f"Opening file explorer",
            'web_search': f"Searching for {params}",
            'conversation': _generate_conversation_response(params)
        }
        
        return responses.get(intent, "I didn't understand that")


def _generate_conversation_response(text):
    """Generate response for conversational input."""
    text_lower = text.lower().strip()
    
    if any(x in text_lower for x in ['hi', 'hello', 'hey']):
        return "Hello! I'm Lisa. How can I help?"
    elif any(x in text_lower for x in ['how are you', 'how are you doing']):
        return "I'm running smoothly and ready to assist"
    elif any(x in text_lower for x in ['what are you doing', 'whatcha doing']):
        return "Listening and waiting for your commands"
    elif any(x in text_lower for x in ['thanks', 'thank you', 'appreciate']):
        return "You're welcome"
    elif any(x in text_lower for x in ['bye', 'goodbye', 'see you', 'quit']):
        return "Goodbye! See you soon"
    else:
        return "I'm here to help. Try asking me to open an app or check the weather"
