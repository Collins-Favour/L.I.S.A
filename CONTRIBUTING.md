# Contributing to LISA

Thank you for your interest in contributing to LISA! This guide will help you get started.

---

## 🎯 Before You Start

- Read the [README.md](README.md) to understand what LISA is
- Check [REPOSITORY_SETUP.md](docs/REPOSITORY_SETUP.md) for development setup
- Review existing [Issues](https://github.com/yourusername/lisa/issues) to avoid duplicates
- Check [Pull Requests](https://github.com/yourusername/lisa/pulls) to see ongoing work

---

## 🚀 Development Setup

### 1. Fork the Repository

Click the "Fork" button on GitHub to create your own copy.

### 2. Clone Your Fork

```bash
git clone https://github.com/your-username/lisa.git
cd lisa
```

### 3. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Development Dependencies

```bash
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 pylint
```

### 5. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bug fixes
git checkout -b fix/bug-description
```

---

## 📝 Coding Standards

### Code Style

We use **PEP 8** with some modifications. Follow these guidelines:

#### Naming Conventions
```python
# Functions and variables: snake_case
def process_audio_input():
    input_buffer = []
    
# Classes: PascalCase
class SpeechRecognizer:
    pass
    
# Constants: UPPER_SNAKE_CASE
DEFAULT_WAKE_WORD = "lisa"
MAX_RETRY_ATTEMPTS = 3
```

#### Docstrings

```python
def recognize_wake_word(audio_chunk: bytes) -> bool:
    """
    Detect if audio contains the wake word.
    
    Args:
        audio_chunk: Raw audio bytes from microphone
        
    Returns:
        True if wake word detected, False otherwise
        
    Raises:
        AudioError: If audio processing fails
    """
    # Implementation
    pass
```

#### Type Hints

Always include type hints:

```python
from typing import List, Dict, Optional

def process_commands(
    commands: List[str],
    config: Dict[str, any]
) -> Optional[str]:
    """Process multiple commands."""
    pass
```

### Code Formatting

**Format your code before committing:**

```bash
# Format with black
black lisa/

# Check with flake8
flake8 lisa/

# Advanced linting
pylint lisa/
```

### Comments

```python
# Good: Explain WHY, not WHAT
# Skip wake word detection for 2 seconds after response
# to avoid feedback loop
time.sleep(2)

# Bad: Obvious from code
# Increment counter
counter += 1
```

---

## 🧪 Testing

### Write Tests

Create tests for new features:

```python
# test_new_feature.py
import unittest
from new_feature import MyFeature

class TestMyFeature(unittest.TestCase):
    def setUp(self):
        self.feature = MyFeature()
    
    def test_basic_functionality(self):
        result = self.feature.process("test")
        self.assertEqual(result, "expected_value")
    
    def test_edge_case(self):
        with self.assertRaises(ValueError):
            self.feature.process("")

if __name__ == '__main__':
    unittest.main()
```

### Run Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest test_new_feature.py

# Run with coverage
python -m pytest --cov=lisa tests/

# Run existing test suite
python NEW_test_suite.py
```

### Ensure All Tests Pass

```bash
python NEW_test_suite.py
```

---

## 📋 Commit Guidelines

### Commit Message Format

```
<type>: <subject>

<body (optional)>

Fixes #<issue-number> (if applicable)
```

### Types
- `feat:` A new feature
- `fix:` A bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, missing semicolons, etc.)
- `refactor:` Code refactoring without feature changes
- `test:` Adding or updating tests
- `chore:` Build process, dependencies, tools

### Examples

```bash
git commit -m "feat: add weather location configuration"

git commit -m "fix: prevent TTS queue overflow
- Added maximum queue size check
- Implemented FIFO overflow handling
Fixes #123"

git commit -m "docs: update voice commands reference"

git commit -m "refactor: extract intent parsing to separate module"
```

---

## 🔄 Creating a Pull Request

### Before Submitting

1. **Update your branch with latest main:**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run tests:**
   ```bash
   python NEW_test_suite.py
   python -m pytest
   ```

3. **Format code:**
   ```bash
   black lisa/
   flake8 lisa/
   ```

4. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

### Pull Request Template

When creating a PR, include:

```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] New feature
- [ ] Bug fix
- [ ] Documentation update
- [ ] Performance improvement

## Related Issue
Fixes #123

## Testing
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] All existing tests still pass

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] No breaking changes
```

---

## 📊 Project Structure for Development

```
LISA/
├── NEW_main.py              # Main orchestrator (core logic)
├── NEW_tts.py               # Text-to-speech (voice output)
├── NEW_voice_input.py       # Speech recognition (audio input)
├── NEW_intent_brain.py      # Command parsing (intent classification)
├── NEW_executor.py          # Action execution (system control)
├── NEW_session_manager.py   # Session/conversation management
├── NEW_test_suite.py        # Main test suite
├── tests/                   # Additional test files
├── docs/                    # Documentation
├── config/                  # Configuration files
├── logs/                    # Log files (generated)
└── legacy/                  # Legacy code (reference only)
```

### Key Modules

| Module | Responsibility | Key Classes |
|--------|----------------|-------------|
| `NEW_main.py` | Orchestration | `LISAAssistant` |
| `NEW_tts.py` | Voice output | `TextToSpeech` |
| `NEW_voice_input.py` | Voice input | `SpeechRecognizer` |
| `NEW_intent_brain.py` | Command processing | `IntentBrain` |
| `NEW_executor.py` | System actions | `SystemExecutor` |
| `NEW_session_manager.py` | State management | `SessionManager` |

---

## 🐛 Reporting Bugs

When reporting a bug, include:

1. **Title:** Clear, concise description
2. **Reproduction Steps:** Exactly how to reproduce
3. **Expected Behavior:** What should happen
4. **Actual Behavior:** What actually happens
5. **Environment:** OS, Python version, etc.
6. **Logs:** Relevant log entries from `logs/` directory
7. **Screenshots:** If applicable

### Bug Report Template

```markdown
## Bug: [Brief Description]

### Steps to Reproduce
1. Step 1
2. Step 2
3. ...

### Expected Behavior
What should happen

### Actual Behavior
What actually happens

### Environment
- OS: Windows 11
- Python: 3.12.1
- LISA Version: 2.0

### Logs
```
[Error log output here]
```

### Additional Context
Any other relevant information
```

---

## 💡 Feature Requests

### Suggest a Feature

1. **Check existing issues** - Your feature might already be requested
2. **Use the template below**
3. **Be specific** - Explain the use case and benefit

### Feature Request Template

```markdown
## Feature: [Clear Title]

### Problem
What problem does this solve?

### Proposed Solution
How should it work?

### Example Usage
```
Say: "Lisa, [example command]"
Response: [expected response]
```

### Alternative Approaches
Other ways to solve this?

### Benefits
Why should this be added?

### Additional Context
Anything else?
```

---

## 📚 Documentation

### Writing Documentation

1. Use clear, simple language
2. Include code examples
3. Add troubleshooting sections
4. Update table of contents

### Where to Document

- **User guides:** `docs/`
- **Code comments:** Inline with complex logic
- **API documentation:** Docstrings in Python files
- **Configuration:** `config/config.json` comments

### Build Documentation (if using Sphinx)

```bash
pip install sphinx
cd docs
make html
```

---

## 🚢 Release Process

### Version Numbers

We follow Semantic Versioning: `MAJOR.MINOR.PATCH`

- `MAJOR`: Breaking changes
- `MINOR`: New features (backward compatible)
- `PATCH`: Bug fixes

### Release Checklist

- [ ] Update version in `__init__.py`
- [ ] Update `CHANGELOG.md`
- [ ] Create git tag: `git tag v2.0.0`
- [ ] Push tag: `git push origin v2.0.0`
- [ ] Create GitHub release with notes

---

## 🎓 Learning Resources

- **Python Best Practices:** [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- **Git Workflow:** [Atlassian Git Tutorials](https://www.atlassian.com/git/tutorials)
- **Testing:** [Python unittest docs](https://docs.python.org/3/library/unittest.html)
- **LISA Docs:** See [docs/](docs/) folder

---

## ❓ Getting Help

- **Questions:** Open a GitHub Discussion
- **Issues:** Check existing GitHub Issues
- **Documentation:** Read the docs first
- **Community:** Join our community chat (if available)

---

## 🙏 Thank You

Your contributions make LISA better! Whether it's code, documentation, bug reports, or feature suggestions, we appreciate your involvement.

---

## 📜 Code of Conduct

This project is committed to providing a welcoming and inspiring community for all.

- **Be respectful** - Everyone's welcome
- **Be constructive** - Provide helpful feedback
- **Be inclusive** - Welcome diverse perspectives
- **Report issues** - Use community channels appropriately

---

**Version:** 1.0  
**Last Updated:** June 2, 2026

Happy contributing! 🎉
