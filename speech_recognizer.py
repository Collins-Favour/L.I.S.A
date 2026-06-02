"""
Speech Recognition Module - Handles listening and wake word detection.
"""
import os
import threading
import time

import speech_recognition as sr

from LISA.tts_engine import speak_blocking


class SpeechRecognizer:
    """Robust speech recognition with wake word detection."""
    
    WAKE_WORDS = ['lisa', 'hey lisa', 'listen lisa']
    
    def __init__(self):
        """Initialize recognizer."""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Configure recognizer
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 4000
        self.recognizer.pause_threshold = 1.0
        self.recognizer.non_speaking_duration = 0.3
        
        self._calibrate_microphone()
        self._log("[SPEECH] Recognizer initialized")
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise."""
        try:
            with self.microphone as source:
                self._log("[SPEECH] Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self._log("[SPEECH] Microphone calibrated")
        except Exception as e:
            self._log(f"[SPEECH] Calibration failed: {e}")
    
    def listen_for_wake_word(self, timeout=10):
        """Listen for wake word."""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=5)
            
            # Try Google Speech Recognition
            text = self.recognizer.recognize_google(audio).lower()
            self._log(f"[SPEECH] Heard: {text}")
            
            # Check for wake word
            for wake_word in self.WAKE_WORDS:
                if wake_word in text:
                    return True
            
            return False
        
        except sr.UnknownValueError:
            return False
        except sr.RequestError as e:
            self._log(f"[SPEECH] Service error: {e}")
            return False
        except Exception as e:
            self._log(f"[SPEECH] Listen error: {e}")
            return False
    
    def listen_for_command(self, timeout=5):
        """Listen for command after wake word."""
        try:
            with self.microphone as source:
                self._log("[SPEECH] Listening for command...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            # Try Google Speech Recognition
            text = self.recognizer.recognize_google(audio).lower()
            self._log(f"[SPEECH] Command: {text}")
            return text
        
        except sr.UnknownValueError:
            self._log("[SPEECH] Could not understand command")
            return None
        except sr.RequestError as e:
            self._log(f"[SPEECH] Service error: {e}")
            return None
        except Exception as e:
            self._log(f"[SPEECH] Error: {e}")
            return None
    
    def _log(self, message):
        """Log message."""
        print(message)
        try:
            log_dir = os.path.join(os.getcwd(), "logs")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "speech.log"), "a", encoding="utf-8") as f:
                f.write(message + "\n")
        except:
            pass


class ListeningLoop:
    """Main listening loop for continuous voice assistant operation."""
    
    def __init__(self):
        """Initialize listening loop."""
        self.recognizer = SpeechRecognizer()
        self.running = True
        self._log("[LISTENER] Initialized")
    
    def run(self, command_callback):
        """
        Run the main listening loop.
        
        Args:
            command_callback: Function to call when command is recognized
        """
        self._log("[LISTENER] Starting main loop...")
        
        while self.running:
            try:
                # Wait for wake word
                self._log("[LISTENER] Waiting for wake word...")
                if not self.recognizer.listen_for_wake_word(timeout=15):
                    continue
                
                # Acknowledge wake
                self._log("[LISTENER] Wake word detected!")
                speak_blocking("I'm here")
                
                # Listen for command
                command = self.recognizer.listen_for_command(timeout=7)
                if not command:
                    speak_blocking("I didn't catch that")
                    continue
                
                self._log(f"[LISTENER] Executing command: {command}")
                
                # Call command callback
                response = command_callback(command)
                if response:
                    self._log(f"[LISTENER] Response: {response}")
                    speak_blocking(response)
                
                # Small delay before next cycle
                time.sleep(0.5)
            
            except KeyboardInterrupt:
                self._log("[LISTENER] Interrupted by user")
                break
            except Exception as e:
                self._log(f"[LISTENER] Error: {e}")
                time.sleep(1)
                continue
    
    def stop(self):
        """Stop the listening loop."""
        self.running = False
    
    def _log(self, message):
        """Log message."""
        print(message)
        try:
            log_dir = os.path.join(os.getcwd(), "logs")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "listener.log"), "a", encoding="utf-8") as f:
                f.write(message + "\n")
        except:
            pass
