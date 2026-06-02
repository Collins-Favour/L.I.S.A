"""
LISA Voice Input Layer - Robust speech recognition with wake word detection.
"""
import os
import logging
import speech_recognition as sr
from threading import Event


class VoiceInput:
    """Capture voice input with wake word detection."""
    
    WAKE_WORDS = ['lisa', 'hey lisa', 'listen lisa']
    
    def __init__(self, log_dir="logs"):
        """Initialize voice recognition."""
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Configure recognizer
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 4000
        self.recognizer.pause_threshold = 1.0
        self.recognizer.phrase_time_limit = 15
        
        # Calibrate
        self._calibrate()
        self.logger.info("Voice Input initialized")
    
    def _calibrate(self):
        """Calibrate microphone."""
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
    
    def listen_for_command(self, timeout=7, retries=1):
        """
        Listen for command after wake word.
        
        Args:
            timeout: Listening timeout in seconds
            retries: Number of retry attempts
            
        Returns:
            Recognized text or None
        """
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
                    from LISA.NEW_tts import speak_sync
                    speak_sync("I didn't catch that clearly. Please repeat.")
            
            except sr.RequestError as e:
                self.logger.error(f"API error: {e}")
                if attempt < retries - 1:
                    from LISA.NEW_tts import speak_sync
                    speak_sync("Network error. Please try again.")
            
            except sr.Timeout:
                self.logger.debug(f"Timeout (attempt {attempt+1})")
            
            except Exception as e:
                self.logger.error(f"Error: {e}")
        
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
