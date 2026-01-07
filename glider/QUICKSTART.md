# 🚀 Quick Start Guide (5 Minutes)

## Installation

### 1️⃣ Install Python (if not already installed)
- Go to https://www.python.org/downloads/
- Download Python 3.10 or higher
- Run installer and **CHECK "Add Python to PATH"**
- Click Install

### 2️⃣ Download Project Files
Option A: Clone from GitHub
```bash
git clone <your-repo-url>
cd voice_to_text_project
```

Option B: Download ZIP
- Extract to a folder on your computer

### 3️⃣ Open Command Prompt in Project Folder
- Windows: Shift + Right-click → "Open PowerShell window here"
- Or: `cd path/to/voice_to_text_project`

### 4️⃣ Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` at the start of the command line.

### 5️⃣ Install Dependencies (One Command)
```bash
pip install -r requirements.txt
```

This takes 3-5 minutes. Grab a coffee ☕

### 6️⃣ Run the Application
```bash
python main.py
```

You should see:
```
==================================================
🚀 Voice-to-Text Application Starting
==================================================
Hotkey: F12
Whisper Model: base
Use LLM: False
==================================================

📌 Instructions:
1. Press and HOLD F12 to start recording
2. Release F12 when done speaking
3. Text will be automatically transcribed and injected

Press Ctrl+C to exit
```

## ✅ First Test

1. **Open Notepad**
   - Windows: Press `Win + R`, type `notepad`, press Enter

2. **Click in the text area**

3. **In the command prompt window (with the app running), test the hotkey**
   - Press and hold `F12`
   - Say: "Hello world"
   - Release `F12`

4. **You should see:**
   ```
   🎤 Recording started... (speak now)
   ⏹️  Recording stopped
   💾 Saving audio...
   🎯 Transcribing...
   ✨ Polishing text...
   📤 Injecting text...
   ✅ Done! Text inserted successfully
   ```

5. **In Notepad, you should see:** "Hello world"

**Congratulations!** Your app is working! 🎉

## ⚙️ Configuration (Optional)

To customize settings:

```bash
python settings.py
```

Choose options:
- Change hotkey (default F12)
- Change Whisper model (tiny/base/small/medium/large)
- Enable Claude API for better quality (requires API key)
- Test audio recording
- Test text injection

## 📍 Common Next Steps

### Want Better Accuracy?
In settings, switch to "small" or "medium" Whisper model (slower but more accurate)

### Want Smarter Text Cleaning?
1. Get free API key from https://console.anthropic.com/
2. Run `python settings.py`
3. Choose option to enable LLM
4. Paste your API key

### Want Different Hotkey?
Run `python settings.py` and choose option 1

### Want to Use in Apps?
The app works in:
- Email (Gmail, Outlook)
- Chat (Slack, Discord, Teams)
- Documents (Google Docs, Word)
- Code editors (VS Code, PyCharm)
- Browsers
- Any text field!

## ❌ If Something Doesn't Work

### Error: "No module named X"
```bash
pip install -r requirements.txt
```

### Error: "python: command not found"
- Python wasn't added to PATH during installation
- Reinstall Python and check "Add Python to PATH"

### Text isn't being injected
- Make sure you click in a text field BEFORE pressing F12
- Try different apps (start with Notepad)

### Audio not recording
```bash
python settings.py
# Choose option 6: Test audio recording
```

### Slow transcription
Switch to smaller model:
```bash
python settings.py
# Choose option 2: Change to "tiny" or "base"
```

## 🎯 Real-World Examples

### Example 1: Quick Email Response
```
1. Open Gmail, click Reply
2. Press F12
3. Say: "Thanks for the email. I'll review and get back to you tomorrow."
4. Release F12
5. Text appears perfectly formatted
6. Send!
```

### Example 2: Code Comments
```
1. Open VS Code
2. Click after your code
3. Press F12
4. Say: "function to calculate sum of all numbers in list"
5. Release F12
6. Appears as: "Function to calculate sum of all numbers in list"
7. Edit if needed
```

### Example 3: Taking Notes
```
1. Open Notepad
2. Press F12
3. Dictate your thoughts as you brainstorm
4. Release when done
5. All formatted and ready to save
```

## 📊 Performance Expectations

**First Run:**
- Whisper model download: 1-2 minutes
- Then: 5-30 seconds per transcription

**Subsequent Runs:**
- 3-10 seconds per transcription
- Depends on Whisper model size

**Latency by Model:**
- tiny: 2-5 seconds
- base: 5-15 seconds
- small: 15-30 seconds
- medium: 40-60 seconds
- large: 60-120 seconds

## 🎮 Keyboard Shortcuts

| Action | Hotkey |
|--------|--------|
| Start Recording | F12 (default) |
| Stop Recording | Release F12 |
| Stop App | Ctrl+C |

## 📁 Files Created on Your PC

Everything is stored in your user folder:
```
C:\Users\YourUsername\.voice_to_text\
├── config.json          (Your settings)
└── temp/                (Temporary audio files)
```

No data is shared anywhere unless you enable LLM (optional).

## 💡 Pro Tips

1. **Speak clearly** - Articulate words for better accuracy
2. **Use headset mic** - Better than laptop built-in
3. **Quiet environment** - Less background noise = higher accuracy
4. **Keep recordings short** - 30-60 seconds at a time
5. **Test in Notepad first** - Easiest app to debug
6. **Use F12** - Less likely to conflict with other apps

## 🔧 Updating

To update the app:
```bash
git pull  # If cloned from GitHub
pip install -r requirements.txt --upgrade
```

## ❓ FAQ

**Q: Do I need internet?**
A: No! Works completely offline with local Whisper.

**Q: Is my voice data saved?**
A: Only temporary audio files while processing. Deleted immediately after.

**Q: Can I use this for work?**
A: Yes! Privacy-focused, no cloud required.

**Q: Why is it slow on first run?**
A: Whisper model downloads 1.5GB. Only happens once.

**Q: Can I use a different hotkey?**
A: Yes! Run `python settings.py` and change it.

**Q: Does it work on other languages?**
A: Yes! 100+ languages. Change in settings.

## 🚀 Next Level (Optional)

### Build Standalone EXE
```bash
pip install pyinstaller
pyinstaller --onefile main.py
```

Creates a `.exe` file in `dist/` folder - can be shared with others!

### Add Custom Formatting
Edit `text_polish.py` to add custom rules for your use case.

### Use Better LLM
Edit `text_polish.py` to use different API (GPT-4, etc)

## 📞 Getting Help

If stuck:
1. Check error message carefully
2. Try test commands in `settings.py`
3. Check README.md for detailed info
4. Share error screenshot on GitHub issues

---

**You're all set!** 🎉

Run `python main.py` and start using voice-to-text on your Windows PC!

Questions? Check README.md for more details.
