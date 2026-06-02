"""
LISA Core Module Quick Validator - No audio hardware required
"""
import sys
import os

def validate():
    """Quick validation of all modules."""
    print("\n" + "=" * 60)
    print("LISA CORE MODULE VALIDATOR")
    print("=" * 60 + "\n")
    
    tests = {
        "Intent Brain": _test_intent_brain,
        "Session Manager": _test_session_manager,
        "Executor - Math": _test_executor_math,
        "Executor - Apps": _test_executor_apps,
    }
    
    passed = 0
    failed = 0
    
    for name, test_func in tests.items():
        try:
            result = test_func()
            if result:
                print(f"✓ {name}")
                passed += 1
            else:
                print(f"✗ {name}")
                failed += 1
        except Exception as e:
            print(f"✗ {name} - {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")
    
    return failed == 0


def _test_intent_brain():
    """Test intent brain."""
    from NEW_intent_brain import IntentBrain
    
    brain = IntentBrain()
    
    # Test parsing
    tests = [
        ("open calculator", "open_app"),
        ("83 plus 22", "math"),
        ("hello", "greeting"),
        ("what time is it", "time"),
    ]
    
    for cmd, expected_intent in tests:
        result = brain.parse(cmd)
        if result.get('intent') != expected_intent:
            return False
    
    # Test response generation
    result = brain.parse("open calculator")
    text, action = brain.generate_response(result)
    if not text or not action:
        return False
    
    return True


def _test_session_manager():
    """Test session manager."""
    from NEW_session_manager import SessionManager
    
    session = SessionManager()
    
    # Start session
    session.start_session()
    if not session.is_active():
        return False
    
    # Log command
    session.add_command("test", "test_intent", 0.9)
    if len(session.commands) == 0:
        return False
    
    # Log response
    session.add_response("test response")
    if len(session.responses) == 0:
        return False
    
    # End session
    session.end_session()
    if session.is_active():
        return False
    
    return True


def _test_executor_math():
    """Test executor math operations."""
    from NEW_executor import Executor
    
    executor = Executor()
    
    # Test calculate
    success, msg = executor.calculate({'expression': '83 plus 22'})
    if not success or '105' not in str(msg):
        return False
    
    # Test math operation
    success, msg = executor.math_operation({
        'num1': '10',
        'op': 'plus',
        'num2': '5'
    })
    if not success or '15' not in str(msg):
        return False
    
    return True


def _test_executor_apps():
    """Test executor app recognition."""
    from NEW_executor import Executor
    
    executor = Executor()
    
    # Just check that paths are defined
    if len(executor.APP_PATHS) == 0:
        return False
    
    # Check calculator path
    if 'calculator' not in executor.APP_PATHS:
        return False
    
    # Check that methods exist
    if not hasattr(executor, 'open_app'):
        return False
    if not hasattr(executor, 'close_app'):
        return False
    
    return True


if __name__ == '__main__':
    success = validate()
    sys.exit(0 if success else 1)
