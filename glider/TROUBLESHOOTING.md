# 🔧 Troubleshooting Guide

## Installation Issues

### Error: "Python not found"

**Problem:**
```
'python' is not recognized as an internal or external command
```

**Cause:** Python is not installed or not added to PATH

**Solutions:**
1. **Install Python:**
   - Go to https://www.python.org/downloads/
   - Download Python 3.10 or higher
   - **IMPORTANT:** Check "Add Python to PATH" during installation
   - Restart your computer

2. **Check PATH manually:**
   ```bash
   python --version
   ```
   If it still doesn't work, python.exe wasn't added to PATH

3. **Reinstall Python:**
   - Uninstall Python from Control Panel
   - Reinstall and check "Add Python to PATH"
   - Restart computer

### Error: "Failed to create virtual environment"

**Problem:**
```
Error: Failed to create virtual environment
```

**Solutions:**
1. Delete existing `venv` folder:
   ```bash
   rmdir /s venv
   ```

2. Try creating again:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. If still failing, run Command Prompt as Administrator

### Error: "Failed to install dependencies"

**Problem:**
```
ERROR: Could not install packages due to an EnvironmentError
```

**Solutions:**
1. **Update pip:**
   ```bash
   python -m pip install --upgrade pip
   ```

2. **Clear pip cache:**
   ```bash
   pip cache purge
   ```

3. **Install dependencies one by one:**
   ```bash
   pip install openai-whisper
   pip install sounddevice
   pip install soundfile
   pip install pynput
   pip install pyautogui
   pip install pywin32
   pip install anthropic
   ```

4. **Check internet connection**
   - Make sure you have stable internet
   - Try running from a different location
   - Disable VPN if you have one

5. **Last resort:**
   ```bash
   # Delete everything and start fresh
   rmdir /s venv
   rmdir /s __pycache__
   del *.pyc
   
   # Then run setup.bat again
   ```

---

## Audio Issues

### No audio is being captured

**Problem:**
Glaido records but the audio file is empty or silent

**Diagnosis:**
```bash
python settings.py
# Choose option 6: Test audio recording
```

**Solutions:**

1. **Check microphone is working:**
   - Windows Settings → Sound → Input devices
   - Speak and check if input level moves
   - If nothing happens, microphone isn't working

2. **Select correct microphone:**
   - If you have multiple audio devices:
   ```bash
   python -c "import sounddevice; print(sounddevice.query_devices())"
   ```
   - Find your microphone's index
   - Note: Currently Glaido uses default device

3. **Check microphone permissions:**
   - Windows Settings → Privacy & Security → Microphone
   - Make sure Python has microphone access
   - Toggle off and on

4. **Update audio drivers:**
   - Right-click Sound in Windows Settings
   - Update audio drivers from manufacturer website
   - Restart computer

5. **Check microphone is plugged in:**
   - Plug/unplug USB microphone if wireless
   - Check cable connections
   - Try different USB port

### Microphone selected but no input

**Problem:**
Microphone is listed but no audio is captured

**Solutions:**
1. Check microphone isn't muted (hardware button or software)
2. Right-click speaker icon → Sound settings → volume levels
3. Reinstall audio drivers
4. Test microphone in Windows Voice Recorder first

### Background noise is too loud

**Problem:**
Transcription is inaccurate due to background noise

**Solutions:**
1. **Reduce noise:**
   - Close other applications
   - Silence notifications
   - Stop fans/ventilation
   - Move away from noise source
   - Close doors/windows

2. **Use better microphone:**
   - Headset microphones work better
   - USB microphones are more reliable
   - Avoid laptop built-in mics

3. **Speak closer to microphone:**
   - 6-12 inches is ideal
   - Louder speech overrides background noise

4. **Try noise suppression:**
   - Some audio devices have built-in noise cancellation
   - Check your microphone's settings

---

## Recording Issues

### Nothing happens when I press F12

**Problem:**
Hotkey is pressed but no recording starts

**Diagnosis:**
1. Check Glaido is running:
   ```bash
   python main.py
   ```
   Should show startup message

2. Check F12 isn't used elsewhere:
   - Some applications use F12 (browser dev tools, etc.)
   - Glaido listens globally but may be overridden

**Solutions:**
1. **Change hotkey:**
   ```bash
   python settings.py
   # Choose option 1: Change hotkey
   # Try F11 or F10
   ```

2. **Close applications using F12:**
   - Browsers: They use F12 for dev tools
   - Some games and specialized software use F12

3. **Run as Administrator:**
   - Some apps need elevated permissions
   - Right-click `run.bat` → "Run as administrator"

4. **Restart the app:**
   - Close Glaido
   - Run `python main.py` again
   - Wait for startup message
   - Try hotkey again

### Recording is very slow

**Problem:**
Takes too long to record audio after pressing F12

**Solutions:**
1. This is normal - app takes time to process
2. Speed depends on Whisper model size:
   - tiny: 2-5 seconds
   - base: 5-15 seconds
   - small: 15-30 seconds

3. To speed up:
   ```bash
   python settings.py
   # Choose option 2: Change model to "tiny"
   ```

4. Trade-off: Smaller models are faster but less accurate

---

## Transcription Issues

### Very inaccurate transcription

**Problem:**
Transcribed text is completely wrong

**Causes & Solutions:**

1. **Speak more clearly:**
   - Articulate each word
   - Don't rush
   - Speak at normal pace

2. **Reduce background noise:**
   - Close other apps
   - Turn off notifications
   - Move away from noise
   - Use headset microphone

3. **Use larger Whisper model:**
   ```bash
   python settings.py
   # Choose option 2: Change to "small" or "medium"
   # More accurate but slower
   ```

4. **Whisper has accent issues:**
   - Some accents are harder
   - Try speaking slightly differently
   - Use larger model for better results

5. **Technical terms aren't recognized:**
   - Whisper doesn't know technical vocabulary
   - You may need to spell out or rephrase
   - Claude API (LLM) helps with this if enabled

### Missing words in transcription

**Problem:**
Some words you said aren't in the transcribed text

**Solutions:**

1. **Speak clearly and loudly:**
   - Mumbled words may be lost
   - Quiet words at end of sentence may be cut off
   - Speak at consistent volume

2. **Reduce background noise:**
   - Whisper needs clear audio to catch all words
   - Close doors, windows
   - Stop background music/TV

3. **Check microphone positioning:**
   - Microphone should be at mouth level
   - Too far away or too close affects quality
   - 6-12 inches is ideal

4. **Use larger model:**
   ```bash
   python settings.py
   # Choose option 2: Select "medium" or "large"
   ```

### Filler words not removed

**Problem:**
Text still contains "um", "like", "uh" after polishing

**Causes & Solutions:**

1. **Check polishing is enabled:**
   - Open `main.py` and check:
   ```python
   self.polisher = TextPolisher(use_llm=False)  # Should be enabled
   ```

2. **Add more filler words:**
   - Edit `text_polish.py`
   - Find the `filler_words` list
   - Add words that aren't being removed

3. **Use Claude API for better polishing:**
   ```bash
   python settings.py
   # Choose option 3: Enable LLM
   # Requires API key from https://console.anthropic.com/
   ```

---

## Text Injection Issues

### Text isn't being injected

**Problem:**
Text is transcribed correctly but doesn't appear in the application

**Diagnosis:**
1. Check text IS being transcribed:
   - Look at console output when recording
   - Should show "✅ Polished:" message

2. Test text injection:
   ```bash
   python settings.py
   # Choose option 7: Test text injection
   ```

**Solutions:**

1. **Make sure you clicked in text field first:**
   - Click in the application's text field BEFORE pressing F12
   - Glaido injects into whichever field has focus

2. **Test in Notepad first:**
   - Notepad is most compatible
   - If it works in Notepad but not elsewhere, it's app-specific

3. **Try different applications:**
   - Gmail ✅ Works
   - Slack ✅ Works
   - VS Code ✅ Works
   - Microsoft Word ✅ Works
   - Some security-restricted apps ❌ May block injection

4. **Run as Administrator:**
   - Some apps need elevated permissions
   - Right-click `run.bat` → "Run as administrator"

5. **Check clipboard method:**
   - Current version uses clipboard paste (Ctrl+V)
   - If Ctrl+V is disabled in app, injection fails
   - Try different app

6. **Add delay:**
   - Some slow apps need more time
   - Edit `text_injector.py`:
   ```python
   def inject_via_clipboard(self, text):
       time.sleep(1)  # Increase from 0.3
   ```

7. **Security restrictions:**
   - Some apps (certain browsers, banking apps) intentionally block text injection
   - This is by design for security
   - No workaround available

### Text appears in wrong place

**Problem:**
Text is injected but in the wrong application or location

**Solutions:**

1. **Click in correct field:**
   - Make sure target field has focus (cursor visible)
   - Sometimes focus is lost between F12 press and injection
   - Try clicking again before recording

2. **Close other applications:**
   - If multiple windows are open, wrong one might get focus
   - Close unnecessary apps
   - Arrange windows so target is visible

3. **Add delay before injection:**
   - Some apps are slow to gain focus
   - Edit `main.py`:
   ```python
   time.sleep(1)  # Add before injection
   ```

### Text appears with wrong formatting

**Problem:**
Text appears but with extra spaces, missing punctuation, etc.

**Solutions:**

1. **This is normal for some apps:**
   - Some apps have their own text processing
   - Try different app

2. **Check polishing:**
   - Look at console output
   - "✅ Polished:" message shows what will be injected
   - If it's wrong there, issue is in text_polish.py

3. **Edit text_polish.py:**
   - Add custom rules for your use case
   - Examples included in the file

---

## Performance Issues

### Application is very slow

**Problem:**
Glaido takes a long time to process audio

**Analysis:**
```
Time breakdown:
- Recording: ⏱️ (you control this)
- Transcription: 5-60 seconds (depends on Whisper model)
- Polishing: 1-5 seconds (regex) or 5-10 seconds (Claude API)
- Injection: <1 second
```

**Solutions:**

1. **Use smaller Whisper model:**
   ```bash
   python settings.py
   # Option 2: Change to "tiny"
   # Trade-off: Less accurate
   ```

2. **Disable Claude API if enabled:**
   ```bash
   python settings.py
   # Option 3: Disable LLM
   # Will be faster (only regex polishing)
   ```

3. **Close other applications:**
   - Free up system resources
   - More RAM = faster processing

4. **Use SSD instead of HDD:**
   - If possible, keep Glaido on fast storage
   - Models load faster from SSD

### High CPU/RAM usage

**Problem:**
Glaido uses a lot of system resources

**Causes & Solutions:**

1. **Whisper model in memory:**
   - Large models (medium, large) use lots of RAM
   - Switch to smaller model:
   ```bash
   python settings.py
   # Option 2: Change to "tiny" or "base"
   ```

2. **Close other applications:**
   - Free up RAM for Glaido
   - Close browsers, IDEs, etc.

3. **Run on GPU (Advanced):**
   - If you have NVIDIA GPU:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
   - Whisper will use GPU (much faster)

---

## API Issues

### Claude API errors

**Problem:**
When LLM polishing is enabled:
```
API Error: Invalid API key
API Error: Rate limit exceeded
```

**Solutions:**

1. **Check API key:**
   - Get key from https://console.anthropic.com/
   - Copy exactly (no extra spaces)
   - Go to https://console.anthropic.com/account/api-keys

2. **Add credits:**
   - Claude API requires active credits
   - Add payment method in Anthropic console
   - Free tier might have limited usage

3. **Rate limiting:**
   - If you hit rate limits:
   ```
   Too many requests, please slow down
   ```
   - Don't record too many messages rapidly
   - Wait a few seconds between recordings

4. **Invalid API key:**
   ```bash
   python settings.py
   # Option 3: Re-enter API key
   ```

5. **Check internet connection:**
   - Claude API requires internet
   - Check you're connected
   - Disable VPN if issues persist

---

## Windows-Specific Issues

### Windows Defender or Antivirus blocks it

**Problem:**
Windows or antivirus software blocks Glaido

**Solutions:**

1. **Whitelist Glaido:**
   - Windows Defender → Virus & threat protection
   - Manage settings → Add exclusions
   - Add the Glaido folder

2. **Temporarily disable antivirus:**
   - For testing only
   - Re-enable after testing
   - If Glaido works, add to whitelist

3. **Run as Administrator:**
   - Right-click `run.bat` → "Run as administrator"

### Multiple monitor issues

**Problem:**
Text goes to wrong monitor or window

**Solutions:**

1. **Click in target application first:**
   - Make sure the right window has focus
   - Click in the text field

2. **Current limitation:**
   - Glaido injects into window with focus
   - If focus switches between monitors, wrong monitor gets text

3. **Workaround:**
   - Keep target application on primary monitor
   - Or keep it in focus until injection completes

---

## General Troubleshooting

### Glaido works sometimes but not always

**Problem:**
Works on first run, then stops working

**Solutions:**

1. **Restart the app:**
   ```bash
   # Close current instance (Ctrl+C)
   python main.py
   ```

2. **Check for errors:**
   - Look at console output
   - Error messages help diagnose issues
   - Share error with support

3. **Restart computer:**
   - Sometimes fixes permission issues
   - Gives everything a fresh start

### Strange behavior or crashes

**Problem:**
App crashes or behaves unexpectedly

**Debug Steps:**
1. Note exact steps to reproduce
2. Check console output for errors
3. Try with different application
4. Try with different Whisper model
5. Try with LLM disabled
6. Check Windows Event Viewer for system errors

### How to get help

1. **Check this guide** - Most issues are covered
2. **Search GitHub issues** - Problem might be solved already
3. **Check documentation** - README.md has more info
4. **Open GitHub Issue:**
   - Describe the problem clearly
   - Include your setup (Windows version, Python version)
   - Include steps to reproduce
   - Include error messages/screenshots

---

## Performance Optimization

### Make Glaido faster

1. **Use smaller model:**
   ```bash
   python settings.py
   # Change to "tiny" (fastest)
   ```

2. **Disable LLM:**
   ```bash
   python settings.py
   # Disable Claude API
   ```

3. **Keep computer fast:**
   - Close unnecessary apps
   - Clear startup programs
   - Update Windows
   - Update drivers

4. **Use GPU (Advanced):**
   - NVIDIA GPUs significantly speed up Whisper
   - See earlier section for setup

---

## Still Having Issues?

### Where to get help:
- 📖 **Documentation:** README.md, START_HERE.md
- 🐛 **GitHub Issues:** Open an issue
- 💬 **GitHub Discussions:** Ask a question
- 🔍 **Search:** Maybe someone had same issue

### When reporting issues:
1. Clear title describing the problem
2. Steps to reproduce
3. Expected vs actual behavior
4. Your setup (Windows, Python, Whisper model)
5. Error messages/screenshots
6. Anything you tried

---

**Happy troubleshooting!** 🔧

Most issues are solvable - don't give up! 💪
