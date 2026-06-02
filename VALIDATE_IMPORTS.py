#!/usr/bin/env python
"""Quick syntax and import check."""
import sys
import os

sys.path.insert(0, r"c:\Users\Kaptain\Documents\Avion creative HUB\Curious\LISA")

print("=" * 60)
print("LISA - Quick Validation Check")
print("=" * 60)

# Test imports
tests_passed = 0
tests_failed = 0

print("\n[CHECK 1] Testing NEW_tts module...")
try:
    from NEW_tts import TTSEngine, get_tts, speak, speak_sync
    print("✓ NEW_tts imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_tts import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_tts error: {e}")
    tests_failed += 1

print("\n[CHECK 2] Testing NEW_voice_input module...")
try:
    from NEW_voice_input import VoiceInput
    print("✓ NEW_voice_input imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_voice_input import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_voice_input error: {e}")
    tests_failed += 1

print("\n[CHECK 3] Testing NEW_intent_brain module...")
try:
    from NEW_intent_brain import IntentBrain
    print("✓ NEW_intent_brain imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_intent_brain import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_intent_brain error: {e}")
    tests_failed += 1

print("\n[CHECK 4] Testing NEW_executor module...")
try:
    from NEW_executor import Executor
    print("✓ NEW_executor imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_executor import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_executor error: {e}")
    tests_failed += 1

print("\n[CHECK 5] Testing NEW_session_manager module...")
try:
    from NEW_session_manager import SessionManager
    print("✓ NEW_session_manager imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_session_manager import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_session_manager error: {e}")
    tests_failed += 1

print("\n[CHECK 6] Testing NEW_main module...")
try:
    from NEW_main import LISA
    print("✓ NEW_main imports successful")
    tests_passed += 1
except ImportError as e:
    print(f"✗ NEW_main import failed: {e}")
    tests_failed += 1
except Exception as e:
    print(f"✗ NEW_main error: {e}")
    tests_failed += 1

print("\n" + "=" * 60)
print(f"Passed: {tests_passed}/6")
print(f"Failed: {tests_failed}/6")
print("=" * 60)

if tests_failed == 0:
    print("\n✓ All checks passed - LISA is ready to run!")
    sys.exit(0)
else:
    print(f"\n✗ {tests_failed} check(s) failed - see errors above")
    sys.exit(1)
