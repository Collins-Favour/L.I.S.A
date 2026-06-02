# LISA Repository Setup Guide

Complete guide for cloning, installing, and configuring the LISA voice assistant repository.

---

## 📋 Prerequisites

Before you start, ensure you have:
- **Python 3.8+** (recommended: 3.10 or 3.12)
- **Git** installed
- **pip** (Python package manager)
- **Windows 10/11** (for full system control features)
- ~500MB free disk space
- A working microphone and speakers

### Check Your Python Version
```bash
python --version
```

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/lisa.git
cd lisa
```

### Step 2: Create Python Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run LISA
```bash
python NEW_main.py
```

That's it! LISA will start listening and waiting for the wake word "Lisa".

---

## 🔧 Detailed Installation Steps

### 1. Clone the Repository

Choose your preferred method:

**HTTPS:**
```bash
git clone https://github.com/yourusername/lisa.git
cd lisa
```

**SSH (if you have SSH keys configured):**
```bash
git clone git@github.com:yourusername/lisa.git
cd lisa
```

### 2. Create Virtual Environment

A virtual environment isolates LISA dependencies from your system Python.

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
# You'll see (venv) in your terminal
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

With the virtual environment activated:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Dependencies include:**
- `pyttsx3` - Text-to-speech with female voice
- `SpeechRecognition` - Audio input and recognition
- `PyAudio` - Audio device interface
- `PyQt5` - Optional desktop UI
- `python-docx` - Word document automation
- `pyautogui` - System automation
- `requests` - HTTP requests
- `psutil` - System monitoring

### 4. Configuration (Optional)

Edit `config/config.json` to customize:

```json
{
  "wake_word": "lisa",          // Change wake word
  "location": "Seattle, WA",    // Your location (for weather)
  "voice": {
    "gender": "female",         // Voice gender preference
    "language": "en_US",        // Language code
    "rate": 175,                // Speech speed (100-300)
    "volume": 1.0               // Volume (0.0-1.0)
  },
  "speech": {
    "vosk_model_path": "models\\vosk-model-small-en-us-0.15"
  },
  "apps": {
    "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe"
  }
}
```

---

## ▶️ Running LISA

### Option 1: Windows Batch File (Easiest)
```bash
START_LISA.bat
```

This automatically:
- Activates the virtual environment
- Installs/updates dependencies
- Runs the test suite
- Starts LISA

### Option 2: Manual Command
```bash
# Activate environment first
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run LISA
python NEW_main.py
```

### Option 3: Desktop GUI
```bash
python lisa_ui.py
```

---

## 🧪 Testing

Run the test suite to verify your installation:

```bash
python NEW_test_suite.py
```

Expected output:
```
test_tts ... ok
test_wake_word ... ok
test_intent_brain ... ok
test_executor ... ok

OK
```

---

## 🎤 First Time Usage

1. Run LISA: `python NEW_main.py`
2. Wait for the startup message
3. Say the wake word: **"Lisa"**
4. Speak your command clearly
5. LISA will respond and execute the action

### Example Commands
- "What time is it?"
- "Open calculator"
- "What's the weather?"
- "Create a Word document"

---

## 🐛 Troubleshooting

### Issue: `ModuleNotFoundError` (Missing Dependencies)
**Solution:** Ensure virtual environment is activated
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Then reinstall
pip install -r requirements.txt
```

### Issue: `No module named 'pyaudio'`
**Solution:** Install additional system dependencies

**Windows:**
```bash
pip install pipwin
pipwin install pyaudio
```

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev
pip install pyaudio
```

### Issue: Microphone Not Detected
**Solutions:**
1. Check system audio settings
2. Test microphone: `python -m speech_recognition`
3. Ensure microphone is plugged in and enabled
4. Check Windows Sound Settings → Microphone

### Issue: LISA Doesn't Respond
**Solutions:**
1. Verify wake word in `config/config.json`
2. Speak clearly near the microphone
3. Check terminal output for error messages
4. Restart LISA: `Ctrl+C` then `python NEW_main.py`

### Issue: TTS (Voice Output) Not Working
**Solutions:**
1. Check speaker volume
2. Verify audio device in Windows Sound Settings
3. Test with: `python NEW_tts.py`

---

## 📁 Repository Structure

```
LISA/
├── NEW_main.py               # Main orchestrator
├── NEW_tts.py                # Text-to-speech engine
├── NEW_voice_input.py        # Speech recognition
├── NEW_intent_brain.py       # Command processing
├── NEW_executor.py           # System actions
├── NEW_session_manager.py    # Session tracking
├── NEW_test_suite.py         # Test suite
├── requirements.txt          # Python dependencies
├── config/
│   ├── config.json          # Configuration file
│   ├── requirements.txt      # Copy of requirements
│   └── START_LISA.bat        # Quick start batch file
├── docs/
│   ├── README_LISA.md        # Full system documentation
│   ├── DEPLOYMENT_GUIDE.md   # Production deployment
│   ├── QUICK_REFERENCE.md    # Voice commands reference
│   ├── SYSTEM_INDEX.md       # Features overview
│   └── REPOSITORY_SETUP.md   # This file
├── logs/
│   ├── tts.log
│   ├── voice_input.log
│   ├── intent_brain.log
│   ├── executor.log
│   └── session.log
├── models/
│   └── vosk-model-small-en-us-0.15/  # Optional: Offline speech model
├── core/                     # Alternative modular implementation
├── legacy/                   # Previous versions (reference only)
└── testing/                  # Test utilities
```

---

## 🔄 Keeping LISA Updated

To get the latest updates:

```bash
# Navigate to LISA directory
cd lisa

# Pull latest changes
git pull origin main

# Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Update dependencies
pip install -r requirements.txt --upgrade

# Run tests
python NEW_test_suite.py
```

---

## 📦 Docker (Optional)

If you prefer to use Docker:

```bash
docker build -t lisa .
docker run -i lisa
```

---

## 🤝 Getting Help

If you encounter issues:

1. **Check Troubleshooting** section above
2. **Read the logs:** Check `logs/` directory for detailed error messages
3. **Review documentation:** See `docs/DEPLOYMENT_GUIDE.md`
4. **Create an issue:** Open a GitHub issue with:
   - Your OS and Python version
   - Error message (full traceback)
   - Steps to reproduce
   - What you expected vs. what happened

---

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Test suite passes (`python NEW_test_suite.py`)
- [ ] Microphone working
- [ ] Speakers working
- [ ] LISA starts and waits for wake word
- [ ] Wake word "Lisa" triggers response

---

## 📚 Next Steps

After successful installation:

1. **Read:** [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Learn voice commands
2. **Explore:** [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Deep dive into features
3. **Configure:** Edit `config/config.json` for your preferences
4. **Develop:** Check [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

---

## 📝 License

This project is licensed under MIT. See LICENSE file for details.

## 👤 Author

Created by [Your Name/Organization]

## 🙏 Acknowledgments

- Vosk models: https://alphacephei.com/vosk/
- SpeechRecognition library: https://github.com/Uberi/speech_recognition
- pyttsx3: https://github.com/nateshmbhat/pyttsx3

---

**Version:** 2.0  
**Last Updated:** June 2, 2026  
**Status:** Production Ready ✅
