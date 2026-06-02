"""
LISA Session Manager - Manage active sessions and conversation state.
"""
import os
import json
import logging
import threading
import time
from datetime import datetime


class SessionManager:
    """Manage Lisa conversation sessions."""
    
    def __init__(self, log_dir="logs"):
        """Initialize session manager."""
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.history_file = os.path.join(self.log_dir, 'session_history.json')
        
        # Session state
        self.active = False
        self.session_start = None
        self.commands = []
        self.responses = []
        
        self.logger.info("Session Manager initialized")
    
    def start_session(self):
        """Start a new session."""
        self.active = True
        self.session_start = datetime.now()
        self.commands = []
        self.responses = []
        
        self.logger.info("Session started")
        return True
    
    def end_session(self):
        """End current session."""
        self.active = False
        
        # Save session
        self._save_session()
        
        self.logger.info("Session ended")
        return True
    
    def add_command(self, command, intent, confidence):
        """Log command to session."""
        self.commands.append({
            'timestamp': datetime.now().isoformat(),
            'text': command,
            'intent': intent,
            'confidence': confidence
        })
        self.logger.debug(f"Command logged: {command}")
    
    def add_response(self, response, action=None, success=True):
        """Log response to session."""
        self.responses.append({
            'timestamp': datetime.now().isoformat(),
            'text': response,
            'action': action,
            'success': success
        })
        self.logger.debug(f"Response logged: {response}")
    
    def _save_session(self):
        """Save session to history file."""
        try:
            session_data = {
                'start': self.session_start.isoformat() if self.session_start else None,
                'end': datetime.now().isoformat(),
                'duration_seconds': (datetime.now() - self.session_start).total_seconds() if self.session_start else 0,
                'command_count': len(self.commands),
                'commands': self.commands,
                'responses': self.responses
            }
            
            # Load existing history
            history = []
            if os.path.exists(self.history_file):
                try:
                    with open(self.history_file, 'r', encoding='utf-8') as f:
                        history = json.load(f)
                except:
                    history = []
            
            # Add new session
            history.append(session_data)
            
            # Save
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2)
            
            self.logger.info(f"Session saved to {self.history_file}")
        
        except Exception as e:
            self.logger.error(f"Error saving session: {e}")
    
    def get_session_summary(self):
        """Get summary of current session."""
        if not self.active or not self.session_start:
            return None
        
        duration = (datetime.now() - self.session_start).total_seconds()
        
        return {
            'duration_seconds': duration,
            'command_count': len(self.commands),
            'response_count': len(self.responses),
            'success_count': sum(1 for r in self.responses if r.get('success', True))
        }
    
    def is_active(self):
        """Check if session is active."""
        return self.active
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('SessionManager')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'session.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
