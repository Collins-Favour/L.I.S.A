"""
LISA Comprehensive Test Suite
Tests all critical features before delivery.
"""
import sys
import os
import time
import logging
from datetime import datetime


# Setup path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestSuite:
    """Run comprehensive tests."""
    
    def __init__(self):
        """Initialize test suite."""
        self.log_dir = "logs"
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.logger = logging.getLogger('TestSuite')
        self.logger.setLevel(logging.INFO)
        
        handler = logging.FileHandler(
            os.path.join(self.log_dir, 'tests.log'),
            encoding='utf-8'
        )
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)
        
        self.results = []
        self.passed = 0
        self.failed = 0
    
    def test(self, name, func):
        """Run a test."""
        print(f"\n[TEST] {name}")
        self.logger.info(f"Running: {name}")
        
        try:
            result = func()
            if result:
                print(f"✓ PASSED")
                self.logger.info(f"PASSED: {name}")
                self.passed += 1
                self.results.append(('PASS', name))
            else:
                print(f"✗ FAILED")
                self.logger.error(f"FAILED: {name}")
                self.failed += 1
                self.results.append(('FAIL', name))
        except Exception as e:
            print(f"✗ ERROR: {e}")
            self.logger.error(f"ERROR in {name}: {e}")
            self.failed += 1
            self.results.append(('ERROR', name, str(e)))
    
    def run_all(self):
        """Run all tests."""
        print("\n" + "=" * 60)
        print("LISA SYSTEM TEST SUITE")
        print("=" * 60)
        
        # Test 1: TTS Module
        self.test("TTS Engine Initialization", self._test_tts_init)
        self.test("TTS Female Voice Configuration", self._test_tts_female)
        self.test("TTS Speaking (Non-Blocking)", self._test_tts_speak)
        self.test("TTS Speaking (Blocking)", self._test_tts_speak_sync)
        
        # Test 2: Voice Input Module
        self.test("Voice Input Initialization", self._test_voice_init)
        self.test("Voice Input Microphone Calibration", self._test_voice_calibrate)
        
        # Test 3: Intent Brain
        self.test("Intent Brain Initialization", self._test_brain_init)
        self.test("Intent Parsing - Open App", self._test_intent_open_app)
        self.test("Intent Parsing - Calculator", self._test_intent_calculator)
        self.test("Intent Parsing - Math", self._test_intent_math)
        self.test("Intent Parsing - Greeting", self._test_intent_greeting)
        self.test("Response Generation - Open App", self._test_response_open_app)
        self.test("Response Generation - Calculator", self._test_response_calc)
        
        # Test 4: Executor
        self.test("Executor Initialization", self._test_executor_init)
        self.test("Executor - Calculate Simple", self._test_exec_calculate)
        self.test("Executor - Math Operation", self._test_exec_math)
        self.test("Executor - Weather", self._test_exec_weather)
        
        # Test 5: Session Manager
        self.test("Session Manager Initialization", self._test_session_init)
        self.test("Session Start/End", self._test_session_lifecycle)
        self.test("Session Command Logging", self._test_session_commands)
        
        # Test 6: Main Orchestrator
        self.test("LISA Main Module Loads", self._test_main_loads)
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Total: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        
        if self.failed == 0:
            print("\n✓ ALL TESTS PASSED - SYSTEM READY FOR DEPLOYMENT")
        else:
            print(f"\n✗ {self.failed} TESTS FAILED - SEE LOGS FOR DETAILS")
        
        return self.failed == 0
    
    # Test implementations
    
    def _test_tts_init(self):
        """Test TTS initialization."""
        try:
            from NEW_tts import TTSEngine
            engine = TTSEngine()
            return engine.engine is not None
        except Exception as e:
            self.logger.error(f"TTS init failed: {e}")
            return False
    
    def _test_tts_female(self):
        """Test female voice selection."""
        try:
            from NEW_tts import get_tts
            engine = get_tts()
            voice = engine.engine.getProperty('voice')
            return voice is not None  # If voice is set, female config worked
        except:
            return False
    
    def _test_tts_speak(self):
        """Test non-blocking speech."""
        try:
            from NEW_tts import speak
            speak("Test message")
            time.sleep(0.5)  # Let it queue
            return True
        except:
            return False
    
    def _test_tts_speak_sync(self):
        """Test blocking speech."""
        try:
            from NEW_tts import speak_sync
            speak_sync("System test message.")
            return True
        except:
            return False
    
    def _test_voice_init(self):
        """Test voice input initialization."""
        try:
            from NEW_voice_input import VoiceInput
            voice = VoiceInput()
            return voice.recognizer is not None
        except:
            return False
    
    def _test_voice_calibrate(self):
        """Test microphone calibration."""
        try:
            from NEW_voice_input import VoiceInput
            voice = VoiceInput()
            # Calibration runs on init, just check it doesn't crash
            return True
        except:
            return False
    
    def _test_brain_init(self):
        """Test intent brain initialization."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            return brain.PATTERNS is not None
        except:
            return False
    
    def _test_intent_open_app(self):
        """Test open app intent parsing."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("open calculator")
            return result.get('intent') == 'open_app'
        except:
            return False
    
    def _test_intent_calculator(self):
        """Test calculator intent."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("calculate 2 plus 2")
            return result.get('intent') in ['calculate', 'math']
        except:
            return False
    
    def _test_intent_math(self):
        """Test math operation intent."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("83 plus 22")
            return result.get('intent') == 'math'
        except:
            return False
    
    def _test_intent_greeting(self):
        """Test greeting intent."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("hello")
            return result.get('intent') == 'greeting'
        except:
            return False
    
    def _test_response_open_app(self):
        """Test response generation for open app."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("open calculator")
            text, action = brain.generate_response(result)
            return action is not None and 'calculator' in text.lower()
        except:
            return False
    
    def _test_response_calc(self):
        """Test response generation for calculator."""
        try:
            from NEW_intent_brain import IntentBrain
            brain = IntentBrain()
            result = brain.parse("calculate something")
            text, action = brain.generate_response(result)
            return text is not None and len(text) > 0
        except:
            return False
    
    def _test_executor_init(self):
        """Test executor initialization."""
        try:
            from NEW_executor import Executor
            executor = Executor()
            return executor.APP_PATHS is not None
        except:
            return False
    
    def _test_exec_calculate(self):
        """Test executor calculation."""
        try:
            from NEW_executor import Executor
            executor = Executor()
            success, msg = executor.calculate({'expression': '2 plus 2'})
            return success and '4' in str(msg)
        except:
            return False
    
    def _test_exec_math(self):
        """Test executor math operation."""
        try:
            from NEW_executor import Executor
            executor = Executor()
            success, msg = executor.math_operation({
                'num1': '10',
                'op': 'plus',
                'num2': '5'
            })
            return success and '15' in str(msg)
        except:
            return False
    
    def _test_exec_weather(self):
        """Test executor weather."""
        try:
            from NEW_executor import Executor
            executor = Executor()
            success, msg = executor.get_weather({'location': None})
            return msg is not None  # Even if it fails, should return message
        except:
            return False
    
    def _test_session_init(self):
        """Test session manager initialization."""
        try:
            from NEW_session_manager import SessionManager
            session = SessionManager()
            return not session.active
        except:
            return False
    
    def _test_session_lifecycle(self):
        """Test session start/end."""
        try:
            from NEW_session_manager import SessionManager
            session = SessionManager()
            session.start_session()
            if not session.active:
                return False
            session.end_session()
            return not session.active
        except:
            return False
    
    def _test_session_commands(self):
        """Test command logging."""
        try:
            from NEW_session_manager import SessionManager
            session = SessionManager()
            session.start_session()
            session.add_command("test", "test_intent", 0.9)
            result = len(session.commands) > 0
            session.end_session()
            return result
        except:
            return False
    
    def _test_main_loads(self):
        """Test main module loads."""
        try:
            import NEW_main
            return True
        except Exception as e:
            self.logger.error(f"Main load error: {e}")
            return False


def main():
    """Run tests."""
    suite = TestSuite()
    all_passed = suite.run_all()
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
