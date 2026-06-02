"""
Robust TTS Engine for LISA - Ensures voice output always works.
Uses pyttsx3 with proper threading and error handling.
"""
import os
import threading
import time
from queue import Queue

import pyttsx3


class TTSEngine:
    """Thread-safe TTS engine that never fails silently."""
    
    def __init__(self, voice_type="female"):
        """Initialize TTS engine with specified voice type."""
        self.engine = pyttsx3.init()
        self.queue = Queue()
        self.running = True
        self.lock = threading.Lock()
        self.voice_type = voice_type
        
        # Configure voice
        self._setup_voice()
        
        # Start worker thread
        self.worker = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker.start()
        
        self._log(f"[TTS] Engine initialized with {voice_type} voice")
    
    def _setup_voice(self):
        """Configure voice to female if possible."""
        try:
            voices = self.engine.getProperty('voices')
            self._log(f"[TTS] Found {len(voices)} voices")
            
            # Priority 1: Find Zira (female)
            for voice in voices:
                name = voice.name.lower() if hasattr(voice, 'name') else ""
                self._log(f"[TTS] Available: {name}")
                if 'zira' in name:
                    self.engine.setProperty('voice', voice.id)
                    self._log(f"[TTS] ✓ Selected Zira voice")
                    break
            else:
                # Priority 2: Find any female voice
                for voice in voices:
                    name = voice.name.lower() if hasattr(voice, 'name') else ""
                    if any(x in name for x in ['female', 'woman', 'girl']):
                        self.engine.setProperty('voice', voice.id)
                        self._log(f"[TTS] ✓ Selected female voice: {name}")
                        break
                else:
                    # Use first voice if no female found
                    if voices:
                        self.engine.setProperty('voice', voices[0].id)
                        self._log(f"[TTS] Using default voice: {voices[0].name}")
            
            # Set speech parameters
            self.engine.setProperty('rate', 150)  # Speed
            self.engine.setProperty('volume', 0.9)  # Volume
            self._log("[TTS] Voice parameters set: rate=150, volume=0.9")
            
        except Exception as e:
            self._log(f"[TTS ERROR] Setup failed: {e}")
    
    def _worker_loop(self):
        """Worker thread that processes TTS queue."""
        while self.running:
            try:
                # Get text from queue with timeout
                text = self.queue.get(timeout=1)
                if text is None:
                    break
                
                # Speak the text
                self._speak_now(text)
                
            except:
                # Queue timeout - just continue
                pass
    
    def _speak_now(self, text):
        """Speak text immediately (called from worker thread)."""
        try:
            with self.lock:
                self.engine.stop()  # Stop any ongoing speech
                self.engine.say(text)
                self.engine.runAndWait()
            self._log(f"[TTS] ✓ Spoke: {text[:50]}...")
        except Exception as e:
            self._log(f"[TTS ERROR] Failed to speak: {e}")
    
    def speak(self, text):
        """Queue text for speaking (non-blocking)."""
        if not text:
            return
        self.queue.put(text)
        self._log(f"[TTS] Queued: {text[:50]}...")
    
    def speak_blocking(self, text):
        """Speak text immediately and wait for completion."""
        if not text:
            return
        self._speak_now(text)
    
    def shutdown(self):
        """Gracefully shutdown TTS engine."""
        self.running = False
        self.queue.put(None)
        self.worker.join(timeout=2)
    
    def _log(self, message):
        """Log message to file and console."""
        print(message)
        try:
            log_dir = os.path.join(os.getcwd(), "logs")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "tts.log"), "a", encoding="utf-8") as f:
                f.write(message + "\n")
        except:
            pass


# Global TTS instance
_tts_engine = None


def get_tts():
    """Get or create global TTS engine."""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = TTSEngine(voice_type="female")
    return _tts_engine


def speak(text):
    """Speak text using global TTS engine."""
    get_tts().speak(text)


def speak_blocking(text):
    """Speak text and wait for completion."""
    get_tts().speak_blocking(text)
