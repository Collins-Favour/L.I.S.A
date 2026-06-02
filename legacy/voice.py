import audioop
import os
import queue
import random
import re
import threading
import time
from datetime import datetime, timedelta

import pyttsx3
import speech_recognition as sr


class TTSEngine:
    def __init__(self, prefer_coqui=True):
        self._log_path = self._init_log_path()
        self._prefer_coqui = prefer_coqui
        self._tts = pyttsx3.init()
        self._tts_lock = threading.Lock()
        self._queue = queue.Queue()
        self._speaker_thread = threading.Thread(target=self._worker, daemon=True)
        self._speaker_thread.start()

        self._coqui = None
        self._coqui_speaker = None
        self._coqui_sample_rate = None
        self._coqui_audio = None
        self._coqui_device = None

        self._base_rate = 160  # Slightly slower for better clarity
        self._base_volume = 0.9

        # Initialize and configure voice BEFORE other setup
        self._select_female_voice()
        
        if self._prefer_coqui:
            self._init_coqui()

    def _log(self, message):
        print(message)
        self._append_log(message)

    def _init_log_path(self):
        log_dir = os.path.join(os.getcwd(), "logs")
        os.makedirs(log_dir, exist_ok=True)
        return os.path.join(log_dir, "voice.log")

    def _append_log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(self._log_path, "a", encoding="utf-8") as handle:
                handle.write(f"{timestamp} {message}\n")
        except Exception:
            pass

    def _select_female_voice(self):
        """Select a female voice from available Windows voices."""
        try:
            voices = self._tts.getProperty("voices")
            self._log(f"[VOICE] Available voices: {len(voices)}")
            for voice in voices:
                name = voice.name if hasattr(voice, 'name') else "Unknown"
                self._log(f"  - {name} (ID: {voice.id})")
        except Exception as e:
            self._log(f"[VOICE] Error listing voices: {e}")
            voices = []

        preferred = None
        
        # Priority 1: Look for Zira (known good female voice on Windows)
        for voice in voices:
            if hasattr(voice, 'name') and voice.name and "zira" in voice.name.lower():
                preferred = voice
                self._log(f"[VOICE] Found Zira voice: {voice.name}")
                break
        
        # Priority 2: Look for female-tagged voices
        if not preferred:
            for voice in voices:
                if hasattr(voice, 'name') and voice.name:
                    name_lower = voice.name.lower()
                    if any(x in name_lower for x in ["female", "woman", "girl", "zira", "eva"]):
                        if "male" not in name_lower and "man" not in name_lower:
                            preferred = voice
                            self._log(f"[VOICE] Found female voice: {voice.name}")
                            break
        
        # Priority 3: Skip obvious male voices
        if not preferred:
            for voice in voices:
                if hasattr(voice, 'name') and voice.name:
                    name_lower = voice.name.lower()
                    if not any(x in name_lower for x in ["male", "man", "boy", "david", "mark"]):
                        preferred = voice
                        self._log(f"[VOICE] Using neutral voice: {voice.name}")
                        break
        
        # Priority 4: Use any voice available
        if not preferred and voices:
            preferred = voices[0]
            self._log(f"[VOICE] Using default voice: {preferred.name}")
        
        # Apply voice selection
        if preferred:
            try:
                self._tts.setProperty("voice", preferred.id)
                self._log(f"[VOICE] Voice set to: {preferred.name}")
            except Exception as e:
                self._log(f"[VOICE] Failed to set voice: {e}")
        
        # Set speech rate and volume for female voice characteristics
        try:
            self._tts.setProperty("rate", self._base_rate)
            self._tts.setProperty("volume", self._base_volume)
            self._log(f"[VOICE] Rate: {self._base_rate}, Volume: {self._base_volume}")
        except Exception as e:
            self._log(f"[VOICE] Failed to set rate/volume: {e}")

    def _init_coqui(self):
        model_name = os.environ.get("LISA_TTS_MODEL", "tts_models/en/ljspeech/tacotron2-DDC")
        speaker = os.environ.get("LISA_TTS_SPEAKER", "")

        try:
            from TTS.api import TTS
        except Exception as exc:
            self._log(f"[VOICE] Coqui TTS not available: {exc}")
            return

        try:
            self._coqui = TTS(model_name)
            self._coqui_sample_rate = getattr(self._coqui, "sample_rate", 22050)
            self._coqui_speaker = speaker or None
            self._log(f"[VOICE] Coqui TTS loaded: {model_name}")
        except Exception as exc:
            self._log(f"[VOICE] Coqui TTS failed: {exc}")
            self._coqui = None
            return

        try:
            import sounddevice as sd

            self._coqui_audio = sd
        except Exception as exc:
            self._log(f"[VOICE] sounddevice not available: {exc}")
            self._coqui_audio = None

    def speak(self, text):
        if not text:
            return
        self._queue.put(text)

    def _worker(self):
        while True:
            text = self._queue.get()
            if text is None:
                break
            try:
                self._log(f"[VOICE] Speaking: {text}")
                response = self._humanize(text)
                time.sleep(0.15)

                if self._coqui and self._coqui_audio:
                    self._speak_coqui(response)
                else:
                    self._speak_pyttsx3(response)
            except Exception as exc:
                self._log(f"[VOICE ERROR] {exc}")

    def _speak_coqui(self, text):
        try:
            audio = self._coqui.tts(text, speaker=self._coqui_speaker)
            self._coqui_audio.stop()
            self._coqui_audio.play(audio, self._coqui_sample_rate)
            self._coqui_audio.wait()
        except Exception as exc:
            self._log(f"[VOICE ERROR] Coqui TTS failed: {exc}")
            self._speak_pyttsx3(text)

    def _speak_pyttsx3(self, text):
        with self._tts_lock:
            self._tts.stop()
            for sentence in self._split_sentences(text):
                rate = self._base_rate + random.randint(-12, 10)
                self._tts.setProperty("rate", rate)
                self._tts.say(sentence)
                self._tts.runAndWait()
                time.sleep(0.2)

    @staticmethod
    def _humanize(text):
        prefixes = ["Alright,", "Okay,", "Sure,", "Got it,", ""]
        prefix = random.choice(prefixes).strip()
        cleaned = text.strip()
        if prefix and not cleaned.lower().startswith(prefix.lower()):
            return f"{prefix} {cleaned}"
        return cleaned

    @staticmethod
    def _split_sentences(text):
        parts = re.split(r"(?<=[.!?])\s+", text.strip())
        return [part for part in parts if part]


class VoiceEngine:
    def __init__(
        self,
        wake_words,
        on_status,
        on_heard,
        on_response,
        on_audio_level,
        on_error,
        device_index=None,
        model_path=None,
        require_offline=False,
    ):
        self._wake_words = [word.lower() for word in wake_words]
        self._on_status = on_status
        self._on_heard = on_heard
        self._on_response = on_response
        self._on_audio_level = on_audio_level
        self._on_error = on_error
        self._require_offline = require_offline
        self._model_path = model_path or os.environ.get("LISA_VOSK_PATH")
        self._model_missing = False

        self._stop_event = threading.Event()
        self._running_lock = threading.Lock()
        self._running = False
        self._log_path = self._init_log_path()
        self._recognizer = None
        self._microphone = None
        self._vosk_model = None
        self._last_error_at = None
        self._error_backoff = 1.0
        self._failures = 0
        self._awake = False
        self._last_active = time.time()
        self._silence_hits = 0

        self._tts = TTSEngine(prefer_coqui=True)
        self._init_recognizer()

        self._log("[VOICE] Available microphones:")
        for idx, name in enumerate(self.list_microphones()):
            self._log(f"  [{idx}] {name}")

        try:
            self._microphone = sr.Microphone(device_index=device_index, sample_rate=16000)
            with self._microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.8)
            self._log("[VOICE] Microphone ready")
        except Exception as exc:
            self._log(f"[ERROR] Microphone unavailable: {exc}")
            self._on_error("Mic not detected")

        self._load_vosk_model()

    @staticmethod
    def list_microphones():
        return sr.Microphone.list_microphone_names()

    @property
    def model_missing(self):
        return self._model_missing

    @property
    def model_required(self):
        return self._require_offline or bool(self._model_path)

    def _log(self, message):
        print(message)
        self._append_log(message)

    def _init_log_path(self):
        log_dir = os.path.join(os.getcwd(), "logs")
        os.makedirs(log_dir, exist_ok=True)
        return os.path.join(log_dir, "voice.log")

    def _append_log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(self._log_path, "a", encoding="utf-8") as handle:
                handle.write(f"{timestamp} {message}\n")
        except Exception:
            pass

    def _init_recognizer(self):
        self._recognizer = sr.Recognizer()
        self._recognizer.dynamic_energy_threshold = True
        self._recognizer.energy_threshold = 260
        self._recognizer.pause_threshold = 1.6
        self._recognizer.non_speaking_duration = 0.6

    def _reset_recognizer(self):
        self._init_recognizer()
        if self._microphone:
            with self._microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
        self._log("[VOICE] Recognizer reset")

    def _load_vosk_model(self):
        model_path = self._model_path
        if not model_path:
            default_path = os.path.join(os.getcwd(), "models", "vosk-model-small-en-us-0.15")
            if os.path.isdir(default_path):
                model_path = default_path

        if not model_path or not os.path.isdir(model_path):
            if self.model_required:
                self._model_missing = True
                self._log("[ERROR] Vosk model not found")
                self._on_error("Speech model not installed")
            return

        try:
            import vosk

            self._vosk_model = vosk.Model(model_path)
            self._log("[VOICE] Model loaded")
        except Exception as exc:
            self._log(f"[ERROR] Vosk model failed: {exc}")
            self._vosk_model = None
            if self._require_offline:
                self._model_missing = True
                self._on_error("Speech model not installed")

    def stop(self):
        self._stop_event.set()

    def respond(self, text):
        if not text:
            return
        self._on_response(text)
        self._tts.speak(text)

    def test_listen(self, timeout=4, phrase_time_limit=4):
        if not self._microphone:
            raise RuntimeError("Microphone is not available.")
        if self._model_missing:
            raise RuntimeError("Speech model not installed.")
        with self._microphone as source:
            audio = self._recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        self._emit_audio_level(audio)
        self._log("[VOICE] Audio captured")
        try:
            text = self._recognize(audio).lower()
            if text:
                self._log(f"[VOICE] Speech recognized: {text}")
            return text
        except sr.UnknownValueError:
            self._log("[ERROR] No speech detected (test)")
            return ""

    def _recognize(self, audio):
        if self._vosk_model:
            try:
                self._recognizer.vosk_model = self._vosk_model
                return self._recognizer.recognize_vosk(audio)
            except Exception as exc:
                self._log(f"[ERROR] Vosk failure, falling back: {exc}")
        return self._recognizer.recognize_google(audio)

    def listen_loop(self, on_command):
        if not self._microphone:
            self._on_status("Mic not detected")
            return
        if self._model_missing:
            self._on_status("Speech model missing")
            return

        with self._running_lock:
            if self._running:
                self._log("[VOICE] Listen loop already running")
                return
            self._running = True
            self._stop_event.clear()

        self._log("[VOICE] Listening started")
        while not self._stop_event.is_set():
            try:
                if not self._awake:
                    text = self._listen_for_wake()
                    if not text:
                        self._on_status("Idle")
                        continue

                    self._awake = True
                    self._last_active = time.time()
                    self._silence_hits = 0
                    self._log(f"[VOICE] Wake detected: {text}")
                    self.respond("Yes, I'm here.")
                    continue

                self._on_status("Listening...")
                command, silent = self._listen_for_command()
                if silent:
                    self._silence_hits += 1
                    if time.time() - self._last_active > 20 or self._silence_hits >= 3:
                        self._awake = False
                        self._silence_hits = 0
                    continue

                if not command:
                    self._failures += 1
                    if self._failures == 1:
                        self.respond("Sorry, I didn't catch that. Can you say it again?")
                    elif self._failures == 2:
                        self.respond("I'm having trouble hearing you clearly.")
                    else:
                        self._reset_recognizer()
                        self._failures = 0
                    continue

                self._last_active = time.time()
                self._silence_hits = 0
                self._failures = 0
                self._on_heard(command)

                if "go to sleep" in command or "sleep" == command.strip():
                    self.respond("Okay. Going to sleep.")
                    self._awake = False
                    continue

                on_command(command)
                self._reset_recognizer()

            except sr.WaitTimeoutError:
                self._on_status("Idle")
                self._on_audio_level(0)
            except sr.UnknownValueError:
                self._log("[ERROR] No speech detected")
                self._on_status("Idle")
            except Exception as exc:
                if self._should_report_error():
                    self._on_error("Mic error detected")
                    self._log(f"[ERROR] {exc}")
                self._on_status("Idle")
                self._on_audio_level(0)

            time.sleep(0.1)

        with self._running_lock:
            self._running = False
        self._log("[VOICE] Listening stopped")

    def _listen_for_wake(self):
        self._on_status("Idle")
        with self._microphone as source:
            audio = self._recognizer.listen(source, timeout=2)
        self._emit_audio_level(audio)
        self._log("[VOICE] Audio captured")
        self._on_status("Thinking...")
        text = self._safe_recognize(audio)
        if not text:
            return ""
        lowered = text.lower()
        if any(word in lowered for word in self._wake_words):
            return lowered
        return ""

    def _listen_for_command(self):
        try:
            with self._microphone as source:
                audio = self._recognizer.listen(source, timeout=6)
            self._emit_audio_level(audio)
            self._log("[VOICE] Audio captured")
            self._on_status("Thinking...")
            return self._safe_recognize(audio), False
        except sr.WaitTimeoutError:
            self._on_status("Idle")
            self._on_audio_level(0)
            return "", True

    def _safe_recognize(self, audio):
        try:
            text = self._recognize(audio)
            if text:
                self._log(f"[VOICE] Speech recognized: {text}")
            return text
        except sr.UnknownValueError:
            self._log("[ERROR] No speech detected")
            return ""

    def _emit_audio_level(self, audio):
        try:
            raw = audio.get_raw_data()
            rms = audioop.rms(raw, audio.sample_width)
            level = min(100, int(rms / 32767 * 150))
            self._on_audio_level(level)
        except Exception:
            self._on_audio_level(0)

    def _should_report_error(self):
        now = datetime.utcnow()
        if not self._last_error_at or now - self._last_error_at > timedelta(seconds=self._error_backoff):
            self._last_error_at = now
            self._error_backoff = min(8.0, self._error_backoff * 2)
            return True
        return False
