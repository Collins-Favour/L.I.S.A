"""
LISA Voice Input Layer - Robust speech recognition with wake word detection.
Includes fallback to demo mode if PyAudio is unavailable.
"""
import os
import logging
import speech_recognition as sr
from threading import Event


class VoiceInput:
    """Capture voice input with wake word detection."""
    
    WAKE_WORDS = ['lisa', 'hey lisa', 'listen lisa']
    
    def __init__(self, log_dir="logs"):
        """Initialize voice recognition with fallback to demo mode."""
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.demo_mode = False
        
        # Try to initialize microphone, fall back to demo mode if unavailable
        try:
            self.microphone = sr.Microphone()
            
            # Configure recognizer
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.energy_threshold = 4000
            self.recognizer.pause_threshold = 1.0
            self.recognizer.phrase_time_limit = 15
            
            # Calibrate
            self._calibrate()
            self.logger.info("Voice Input initialized with real microphone")
        except Exception as e:
            self.logger.warning(f"PyAudio not available: {e}")
            self.logger.warning("Switching to DEMO MODE - text input from console")
            self.demo_mode = True
            self.logger.info("Voice Input initialized in DEMO MODE")
    
    def _calibrate(self):
        """Calibrate microphone (skip in demo mode)."""
        if self.demo_mode:
            return
        
        try:
            with self.microphone as source:
                self.logger.info("Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
                self.logger.info("Microphone calibrated")
        except Exception as e:
            self.logger.error(f"Calibration failed: {e}")
    
    def listen_for_wake_word(self, timeout=15):
        """
        Listen for wake word.
        
        Returns:
            True if wake word detected, False otherwise
        """
        if self.demo_mode:
            return self._demo_listen_for_wake_word()
        
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=5
                )
            
            text = self.recognizer.recognize_google(audio).lower()
            self.logger.info(f"Heard: {text}")
            
            for wake_word in self.WAKE_WORDS:
                if wake_word in text:
                    self.logger.info(f"✓ Wake word detected: {wake_word}")
                    return True
            
            return False
        
        except sr.UnknownValueError:
            self.logger.debug("Could not understand audio")
            return False
        except sr.RequestError as e:
            self.logger.error(f"API error: {e}")
            return False
        except sr.Timeout:
            self.logger.debug("Listening timeout")
            return False
        except Exception as e:
            self.logger.error(f"Listen error: {e}")
            return False
    
    def _demo_listen_for_wake_word(self):
        """Demo mode: wait for wake word via console input."""
        print("\n" + "="*60)
        print("LISA - DEMO MODE (CONSOLE INPUT)")
        print("="*60)
        print("Say 'LISA' to activate (or type it below)")
        print("Type: lisa")
        print("="*60)
        
        text = input("> ").strip().lower()
        self.logger.info(f"[DEMO] Input: {text}")
        
        for wake_word in self.WAKE_WORDS:
            if wake_word in text:
                self.logger.info(f"✓ Wake word detected: {wake_word}")
                print("✓ LISA activated!\n")
                return True
        
        return False
    
    def listen_for_command(self, timeout=7, retries=1):
        """
        Listen for command after wake word.
        
        Args:
            timeout: Listening timeout in seconds
            retries: Number of retry attempts
            
        Returns:
            Recognized text or None
        """
        if self.demo_mode:
            return self._demo_listen_for_command(retries)
        
        for attempt in range(retries):
            try:
                with self.microphone as source:
                    self.logger.info(f"Listening for command (attempt {attempt+1}/{retries})...")
                    audio = self.recognizer.listen(
                        source,
                        timeout=timeout,
                        phrase_time_limit=10
                    )
                
                text = self.recognizer.recognize_google(audio).lower()
                self.logger.info(f"Command: {text}")
                return text
            
            except sr.UnknownValueError:
                self.logger.debug(f"Could not understand (attempt {attempt+1})")
                if attempt < retries - 1:
                    from NEW_tts import speak_sync
                    speak_sync("I didn't catch that clearly. Please repeat.")
            
            except sr.RequestError as e:
                self.logger.error(f"API error: {e}")
                if attempt < retries - 1:
                    from NEW_tts import speak_sync
                    speak_sync("Network error. Please try again.")
            
            except sr.Timeout:
                self.logger.debug(f"Timeout (attempt {attempt+1})")
            
            except Exception as e:
                self.logger.error(f"Error: {e}")
        
        return None
    
    def _demo_listen_for_command(self, retries=1):
        """Demo mode: get command via console input."""
        for attempt in range(retries):
            print(f"What would you like me to do? (Attempt {attempt+1}/{retries})")
            text = input("> ").strip().lower()
            
            if text:
                self.logger.info(f"[DEMO] Command: {text}")
                print()
                return text
            
            if attempt < retries - 1:
                print("Please try again...\n")
        
        return None
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('VoiceInput')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'voice_input.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
