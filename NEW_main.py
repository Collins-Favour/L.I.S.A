"""
LISA Main Entry Point - Orchestrates all systems.
"""
import os
import sys
import time
import signal
import logging
from NEW_tts import get_tts, speak, speak_sync
from NEW_voice_input import VoiceInput
from NEW_intent_brain import IntentBrain
from NEW_executor import Executor
from NEW_session_manager import SessionManager


class LISA:
    """Main Lisa orchestrator."""
    
    def __init__(self, log_dir="logs"):
        """Initialize Lisa."""
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.logger.info("=" * 50)
        self.logger.info("LISA SYSTEM STARTING")
        self.logger.info("=" * 50)
        
        # Initialize all components
        self.logger.info("Initializing TTS...")
        self.tts = get_tts()
        
        self.logger.info("Initializing Voice Input...")
        self.voice_input = VoiceInput(log_dir=log_dir)
        
        self.logger.info("Initializing Intent Brain...")
        self.brain = IntentBrain(log_dir=log_dir)
        
        self.logger.info("Initializing Executor...")
        self.executor = Executor(log_dir=log_dir)
        
        self.logger.info("Initializing Session Manager...")
        self.session = SessionManager(log_dir=log_dir)
        
        self.running = True
        self.logger.info("LISA initialized successfully!")
    
    def startup_message(self):
        """Play startup message."""
        msg = "Hello! I'm Lisa, your voice assistant. Say Lisa to get my attention."
        self.logger.info(f"Startup: {msg}")
        speak_sync(msg)
    
    def wake_loop(self):
        """Wait for wake word."""
        self.logger.info("Listening for wake word...")
        
        while self.running:
            if self.voice_input.listen_for_wake_word(timeout=15):
                self.logger.info("Wake word detected!")
                speak_sync("I'm here.")
                return True
        
        return False
    
    def session_loop(self):
        """Main conversation loop."""
        self.logger.info("Entering session loop")
        self.session.start_session()
        
        session_timeout = 60  # Timeout if no activity for 1 minute
        last_command_time = None
        
        while self.running and self.session.is_active():
            # Check timeout
            if last_command_time:
                idle_time = (time.time() - last_command_time)
                if idle_time > session_timeout:
                    self.logger.info("Session timeout (no activity)")
                    speak_sync("Session ending due to inactivity. Goodbye!")
                    break
            
            # Listen for command
            self.logger.info("Listening for command...")
            command = self.voice_input.listen_for_command(timeout=7, retries=1)
            last_command_time = time.time()
            
            if not command:
                continue
            
            self.logger.info(f"Command: {command}")
            
            # Check for exit commands
            if any(word in command for word in ['stop listening', 'exit', 'quit', 'goodbye']):
                self.logger.info("Exit command detected")
                speak_sync("Goodbye! Talk to you soon.")
                break
            
            # Process command
            self._process_command(command)
        
        self.session.end_session()
        self.logger.info("Session loop ended")
    
    def _process_command(self, command):
        """Process single command."""
        try:
            # Parse intent
            self.logger.info("Parsing intent...")
            intent_result = self.brain.parse(command)
            intent = intent_result.get('intent', 'unknown')
            confidence = intent_result.get('confidence', 0.0)
            
            self.logger.info(f"Intent: {intent} (confidence: {confidence})")
            
            # Log in session
            self.session.add_command(command, intent, confidence)
            
            # Generate response + action
            self.logger.info("Generating response...")
            response_text, action = self.brain.generate_response(intent_result)
            
            # Speak response BEFORE executing
            self.logger.info(f"Speaking: {response_text}")
            speak_sync(response_text)
            
            self.session.add_response(response_text, action=str(action))
            
            # Execute action if present
            if action:
                self.logger.info(f"Executing action: {action}")
                success, message = self.executor.execute(action)
                
                if success and message:
                    self.logger.info(f"Action result: {message}")
                    speak_sync(message)
                    self.session.add_response(message, action=str(action), success=True)
                elif not success and message:
                    self.logger.warning(f"Action failed: {message}")
                    speak_sync(f"Sorry, {message}")
                    self.session.add_response(f"Error: {message}", action=str(action), success=False)
        
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            error_msg = f"Error: {str(e)}"
            speak_sync(error_msg)
            self.session.add_response(error_msg, success=False)
    
    def run(self):
        """Main run loop."""
        try:
            self.startup_message()
            
            while self.running:
                # Wait for wake word
                if not self.wake_loop():
                    break
                
                # Process commands in session
                self.session_loop()
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
            self.shutdown()
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            self.shutdown()
    
    def shutdown(self):
        """Shutdown gracefully."""
        self.logger.info("Shutting down...")
        self.running = False
        
        if self.session.is_active():
            self.session.end_session()
        
        self.tts.shutdown()
        self.logger.info("LISA shutdown complete")
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('LISA')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'lisa.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger


# Global Lisa instance
_lisa = None


def get_lisa():
    """Get or create global Lisa instance."""
    global _lisa
    if _lisa is None:
        _lisa = LISA()
    return _lisa


def main():
    """Entry point."""
    import time
    
    lisa = get_lisa()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        lisa.shutdown()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Run
    lisa.run()


if __name__ == '__main__':
    main()
