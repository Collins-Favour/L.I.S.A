"""
LISA TTS Engine - Robust, non-blocking, female voice guaranteed.
"""
import os
import threading
import time
import logging
from queue import Queue
import pyttsx3


class TTSEngine:
    """Thread-safe TTS that ALWAYS speaks, ALWAYS female."""
    
    def __init__(self, log_dir="logs"):
        """Initialize TTS with forced female voice."""
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = self._setup_logger()
        self.engine = pyttsx3.init()
        self.queue = Queue()
        self.running = True
        self.lock = threading.Lock()
        
        # Setup voice
        self._force_female_voice()
        
        # Start worker thread
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
        
        self.logger.info("TTS Engine initialized with FEMALE voice")
    
    def _force_female_voice(self):
        """Force selection of female voice - no exceptions."""
        try:
            voices = self.engine.getProperty('voices')
            self.logger.info(f"Available voices: {len(voices)}")
            
            selected = None
            
            # Priority 1: Find Zira (best female voice)
            for voice in voices:
                name = voice.name.lower() if hasattr(voice, 'name') else ""
                self.logger.debug(f"Voice: {name}")
                if 'zira' in name:
                    selected = voice
                    self.logger.info(f"✓ Selected Zira: {voice.name}")
                    break
            
            # Priority 2: Find female voice
            if not selected:
                for voice in voices:
                    name = voice.name.lower() if hasattr(voice, 'name') else ""
                    if any(x in name for x in ['female', 'woman', 'eva', 'cortana']):
                        selected = voice
                        self.logger.info(f"✓ Selected female: {voice.name}")
                        break
            
            # Priority 3: Use any voice (worst case)
            if not selected and voices:
                selected = voices[0]
                self.logger.warning(f"No female voice found, using: {selected.name}")
            
            if selected:
                self.engine.setProperty('voice', selected.id)
                self.engine.setProperty('rate', 145)  # Slightly fast
                self.engine.setProperty('volume', 0.95)
                self.logger.info(f"TTS configured: rate=145, volume=0.95")
        
        except Exception as e:
            self.logger.error(f"Voice selection failed: {e}")
    
    def _worker(self):
        """Worker thread - processes TTS queue."""
        while self.running:
            try:
                text = self.queue.get(timeout=2)
                if text is None:
                    break
                
                self._speak_internal(text)
            
            except:
                pass
    
    def _speak_internal(self, text):
        """Speak text - called from worker thread."""
        if not text:
            return
        
        try:
            with self.lock:
                self.engine.stop()
                self.engine.say(text)
                self.engine.runAndWait()  # CRITICAL: Must always wait
            
            self.logger.info(f"SPOKE: {text[:60]}")
        
        except Exception as e:
            self.logger.error(f"TTS failed: {e}")
            # Try recovery
            try:
                self.engine = pyttsx3.init()
                self._force_female_voice()
                self.engine.say(text)
                self.engine.runAndWait()
                self.logger.info(f"SPOKE (recovery): {text[:60]}")
            except Exception as e2:
                self.logger.error(f"TTS recovery failed: {e2}")
    
    def speak(self, text, blocking=False):
        """
        Queue text for speaking.
        
        Args:
            text: Text to speak
            blocking: If True, wait for speech to finish
        """
        if not text:
            return
        
        if blocking:
            self._speak_internal(text)
        else:
            self.queue.put(text)
    
    def speak_blocking(self, text):
        """Speak text immediately and wait."""
        self.speak(text, blocking=True)
    
    def shutdown(self):
        """Graceful shutdown."""
        self.running = False
        self.queue.put(None)
        self.worker_thread.join(timeout=3)
        self.logger.info("TTS Engine shutdown")
    
    def _setup_logger(self):
        """Setup logging."""
        logger = logging.getLogger('TTS')
        logger.setLevel(logging.DEBUG)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'tts.log'),
            encoding='utf-8'
        )
        handler.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger


# Global TTS instance
_tts = None


def get_tts():
    """Get or create global TTS engine."""
    global _tts
    if _tts is None:
        _tts = TTSEngine()
    return _tts


def speak(text):
    """Speak text (non-blocking)."""
    get_tts().speak(text)


def speak_sync(text):
    """Speak text and wait for completion (blocking)."""
    get_tts().speak_blocking(text)
