# LISA - Quick Reference Card

## 🚀 Getting Started (2 Minutes)

### Windows Users
```
1. Double-click: START_LISA.bat
2. System installs dependencies
3. Tests run automatically
4. LISA starts listening
```

### Other Platforms
```
1. pip install -r requirements.txt
2. python NEW_main.py
```

---

## 🎤 Voice Commands

### Say These Phrases

**Wake Up**
- "Lisa"
- "Hey Lisa"
- "Listen Lisa"

**Apps**
- "Open calculator"
- "Open Word"
- "Open notepad"
- "Open file explorer"
- "Close calculator"

**Calculations**
- "83 plus 22"
- "100 minus 50"
- "5 times 12"
- "100 divided by 4"
- "Calculate 2+2"

**Information**
- "What time is it?"
- "What's the date?"
- "What's the weather?"

**Documents**
- "Create Word document"
- "Type [text] in Word"

**Exit**
- "Stop listening"
- "Goodbye"
- "Exit"

---

## 💬 Example Conversation

```
You:  "Lisa"
Lisa: "I'm here."

You:  "Open calculator"
Lisa: "Opening calculator."

You:  "What is 83 plus 22?"
Lisa: "Computing 83 plus 22. The result is 105."

You:  "Close calculator"
Lisa: "Closing calculator."

You:  "Goodbye"
Lisa: "Goodbye! Talk to you soon."
```

---

## 🔊 Voice Features

✅ **Always Female Voice**  
✅ **Always Speaks Responses**  
✅ **Never Silent**  
✅ **Confirms Every Action**  

---

## 📂 System Files

```
LISA/
├── NEW_main.py           ← Main program (START HERE)
├── NEW_tts.py            ← Voice output
├── NEW_voice_input.py    ← Microphone input
├── NEW_intent_brain.py   ← Command understanding
├── NEW_executor.py       ← System control
├── NEW_session_manager.py ← Conversation tracking
├── requirements.txt       ← Dependencies
├── START_LISA.bat        ← Windows launcher
├── DEPLOYMENT_GUIDE.md   ← Full setup guide
└── logs/                 ← Log files
```

---

## 🧪 Testing

```
# Quick test (30 seconds)
python VALIDATE_CORE.py

# Full test (2 minutes, may require audio)
python NEW_test_suite.py

# Manual command test
python -c "from NEW_intent_brain import IntentBrain; print(IntentBrain().parse('open calculator'))"
```

---

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| No sound | Check Windows volume & speakers |
| Wake word not detected | Speak loudly and clearly |
| Command not understood | Rephrase or check logs/intent_brain.log |
| App won't open | Verify app is installed |
| Microphone not working | Check Windows audio settings |

---

## 📝 Logs & Debug

```bash
# View main log (last 20 lines)
Get-Content logs\lisa.log -Tail 20

# Search for errors
Select-String "ERROR" logs\*.log

# Check intent parsing
Select-String "Parsing" logs\intent_brain.log -Last 5
```

---

## ⚙️ Quick Customization

### Change Timeout (Session ends after X seconds of inactivity)
Edit `NEW_main.py` line 140:
```python
session_timeout = 60
```

### Add Wake Word
Edit `NEW_voice_input.py` line 16:
```python
WAKE_WORDS = ['lisa', 'hey lisa', 'your_word']
```

### Change Voice Speed
Edit `NEW_tts.py` line 35:
```python
self.engine.setProperty('rate', 145)  # Higher = faster
```

---

## 🚨 Emergency Stop

**Keyboard**: Ctrl + C  
**Session Exit**: Say "Stop listening"  
**Force Exit**: Close terminal window  

---

## 📊 What LISA Can Do

✅ Listen and respond via voice  
✅ Open applications  
✅ Close applications  
✅ Perform calculations  
✅ Create Word documents  
✅ Open file explorer  
✅ Search the web  
✅ Tell time and date  
✅ Remember conversation history  

---

## 🔐 Privacy

- **Local Processing**: Most work happens on your computer
- **No Data Saved**: Commands not stored (unless in logs)
- **Session History**: Saved to `logs/session_history.json`
- **Mic Access**: Required for voice input

---

## 📞 Support

1. Check `logs/lisa.log` for errors
2. Read `DEPLOYMENT_GUIDE.md` for detailed help
3. Run `python VALIDATE_CORE.py` to verify system

---

## 🎯 Most Common Commands

```
"Lisa"                           → Activate
"Open calculator"               → Launch calculator
"83 plus 22"                    → Calculate math
"What time is it"              → Get time
"Create Word document"         → Open Word
"Stop listening"               → End session
```

---

**Quick Start**: `python NEW_main.py`  
**Full Guide**: See DEPLOYMENT_GUIDE.md  
**Latest Updates**: Check DELIVERY_SUMMARY.md
