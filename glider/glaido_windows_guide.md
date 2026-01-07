# Building a Glaido-Like Voice-to-Text Application for Windows

## Architecture Overview

Glaido's architecture consists of three core components:

1. **Speech Recognition Engine** - Converts audio to text
2. **Text Processing/Polishing AI** - Cleans up and formats the transcription
3. **Hotkey System** - Captures audio globally and injects text into active application

---

## Do You Need an LLM?

**Short answer:** Not necessarily. Glaido likely uses a combination of:
- **Speech-to-Text (STT)**: Specialized model (not a general LLM)
- **Text Polishing**: Could use either lightweight rules OR a small LLM
- **Injection System**: Simple automation, no AI needed

### What Each Component Does:

**Speech Recognition** (the heavy lifting)
- Converts audio → raw text
- Examples: Whisper (OpenAI), Azure Speech Services, Google Cloud Speech
- These are NOT general LLMs; they're specialized for audio

**Text Polishing** (the smart part)
- Removes "um," "like," "uh"
- Fixes grammar and punctuation
- Handles code syntax
- Could be: regex rules + heuristics OR a small LLM like GPT-3.5

**Text Injection** (the automation)
- Takes cleaned text and types it into the active window
- Uses Windows API or pyautogui
- No AI needed

---

## Recommended Tech Stack for Windows

### Option 1: Free/Self-Hosted (Recommended for Learning)

```
Frontend/Hotkey Handler: Python + pynput
Speech Recognition: OpenAI Whisper (local or API)
Text Processing: LLM API (Claude/GPT-4o Mini) OR regex-based rules
Text Injection: pyautogui or Windows clipboard
```

**Pros:**
- Full control, completely free with Whisper
- Privacy (can run locally)
- Fast to build

**Cons:**
- Requires API key if you use LLM (Claude/OpenAI)
- Local Whisper is slower than commercial solutions
- Need to handle audio capture yourself

---

### Option 2: Cloud-Based (Faster, Better Accuracy)

```
Frontend/Hotkey Handler: Python + pynput
Speech Recognition: Azure Speech Services OR Google Cloud Speech
Text Processing: Azure OpenAI OR Claude API
Text Injection: pyautogui
```

**Pros:**
- Better accuracy
- Real-time capabilities
- Professional quality

**Cons:**
- Monthly costs ($20-100 depending on usage)
- Privacy considerations (data sent to cloud)
- API rate limits

---

## Step-by-Step Build Plan

### Phase 1: MVP (2-3 weeks)

**Goal: Get basic voice-to-text working**

#### 1.1 Create a Hotkey Listener
```python
# hotkey_listener.py
import pynput
from pynput.keyboard import Key, Listener
import threading

class HotkeyListener:
    def __init__(self, callback):
        self.callback = callback
        self.recording = False
        
    def on_press(self, key):
        try:
            if key == Key.f12:  # Use F12 as hotkey
                if not self.recording:
                    self.recording = True
                    self.callback('start_recording')
        except AttributeError:
            pass
    
    def on_release(self, key):
        try:
            if key == Key.f12:
                if self.recording:
                    self.recording = False
                    self.callback('stop_recording')
        except AttributeError:
            pass
    
    def start(self):
        listener = Listener(on_press=self.on_press, on_release=self.on_release)
        listener.start()

# Usage
def handle_hotkey(action):
    print(f"Hotkey action: {action}")

listener = HotkeyListener(handle_hotkey)
listener.start()
```

#### 1.2 Capture Audio
```python
# audio_capture.py
import sounddevice as sd
import numpy as np
import threading

class AudioRecorder:
    def __init__(self, duration=10, sr=16000):
        self.sr = sr
        self.duration = duration
        self.audio_data = None
        
    def record(self):
        """Record audio until called stop()"""
        self.audio_data = sd.rec(int(self.sr * self.duration), 
                                 samplerate=self.sr, 
                                 channels=1)
        sd.wait()
        return self.audio_data
    
    def save(self, filename):
        import soundfile as sf
        sf.write(filename, self.audio_data, self.sr)

# Usage
recorder = AudioRecorder()
audio = recorder.record()
recorder.save("output.wav")
```

#### 1.3 Convert Speech to Text (Use Whisper)
```python
# speech_recognition.py
import openai
import os

class SpeechToText:
    def __init__(self, model="base"):
        # For local: install openai-whisper via pip
        # For API: use OpenAI API
        self.model = model
    
    def transcribe_local(self, audio_file):
        """Use local Whisper model (free, slower)"""
        import whisper
        model = whisper.load_model(self.model)
        result = model.transcribe(audio_file)
        return result["text"]
    
    def transcribe_api(self, audio_file):
        """Use OpenAI API (faster, costs ~$0.02 per minute)"""
        with open(audio_file, "rb") as f:
            transcript = openai.Audio.transcribe(
                model="whisper-1",
                file=f
            )
        return transcript["text"]

# Usage
stt = SpeechToText()
text = stt.transcribe_api("output.wav")
print(text)
```

#### 1.4 Polish Text with LLM (OPTIONAL for MVP)
```python
# text_polish.py
from anthropic import Anthropic

class TextPolisher:
    def __init__(self, use_llm=True):
        self.use_llm = use_llm
        if use_llm:
            self.client = Anthropic()
    
    def polish_with_llm(self, raw_text):
        """Use Claude to clean up text"""
        message = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": f"""Clean up this transcribed speech. Remove filler words (um, uh, like, you know), fix grammar, add proper punctuation. Keep the meaning and tone. Output ONLY the cleaned text, nothing else.

Raw speech: "{raw_text}"

Cleaned text:"""
                }
            ]
        )
        return message.content[0].text.strip()
    
    def polish_with_regex(self, raw_text):
        """Simple regex-based cleaning (no LLM needed)"""
        import re
        
        # Remove common filler words
        text = re.sub(r'\b(um|uh|ah|like|you know|basically|literally)\b', '', raw_text, flags=re.IGNORECASE)
        
        # Fix spacing
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Capitalize first letter
        text = text[0].upper() + text[1:] if text else text
        
        return text

# Usage
polisher = TextPolisher(use_llm=False)  # Start with regex for MVP
cleaned = polisher.polish_with_regex("um i think like we should maybe um do the thing")
print(cleaned)  # "I think we should maybe do the thing"
```

#### 1.5 Inject Text into Active Window
```python
# text_injector.py
import pyautogui
import time
import win32gui
import win32api
import win32con

class TextInjector:
    def __init__(self, delay=0.05):
        self.delay = delay  # Delay between keypresses (adjust for stability)
    
    def inject_via_clipboard(self, text):
        """Fastest and most reliable method for Windows"""
        import subprocess
        
        # Copy to clipboard
        process = subprocess.Popen(['clip'], stdin=subprocess.PIPE)
        process.communicate(text.encode('utf-8'))
        
        # Paste
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)
    
    def inject_via_typing(self, text):
        """Slower but works everywhere"""
        time.sleep(0.5)  # Give window time to focus
        pyautogui.typewrite(text, interval=self.delay)
    
    def get_active_window(self):
        """Get the currently active window"""
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd)
        return title

# Usage
injector = TextInjector()
injector.inject_via_clipboard("Here is my polished text")
```

#### 1.6 Main Application Loop
```python
# main.py
from hotkey_listener import HotkeyListener
from audio_capture import AudioRecorder
from speech_recognition import SpeechToText
from text_polish import TextPolisher
from text_injector import TextInjector
import threading
import os

class VoiceToTextApp:
    def __init__(self):
        self.recorder = AudioRecorder(duration=30)
        self.stt = SpeechToText()
        self.polisher = TextPolisher(use_llm=False)  # Start with regex
        self.injector = TextInjector()
        self.is_recording = False
        
    def handle_hotkey(self, action):
        if action == 'start_recording':
            self.is_recording = True
            print("🎤 Recording...")
        elif action == 'stop_recording':
            self.is_recording = False
            self.process_audio()
    
    def process_audio(self):
        """Process recorded audio in background"""
        def process():
            print("⏳ Processing...")
            
            # 1. Transcribe
            self.recorder.save("temp.wav")
            raw_text = self.stt.transcribe_local("temp.wav")
            print(f"Raw: {raw_text}")
            
            # 2. Polish
            polished = self.polisher.polish_with_regex(raw_text)
            print(f"Polished: {polished}")
            
            # 3. Inject
            self.injector.inject_via_clipboard(polished)
            print("✅ Text inserted!")
            
            # Cleanup
            os.remove("temp.wav")
        
        threading.Thread(target=process, daemon=True).start()
    
    def run(self):
        print("🚀 Voice-to-Text App Starting")
        print("Press F12 to start/stop recording")
        
        hotkey = HotkeyListener(self.handle_hotkey)
        hotkey.start()
        
        try:
            input("Press Enter to quit...\n")
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    app = VoiceToTextApp()
    app.run()
```

---

### Phase 2: Enhanced Features (Weeks 4-6)

1. **Add LLM Polishing**
   - Replace regex with Claude API
   - Better grammar and contextual understanding

2. **GUI Interface**
   - Create Windows system tray icon
   - Show recording status
   - Settings panel

3. **Custom Formatting**
   - Code syntax detection
   - camelCase/snake_case handling
   - Custom templates (email, code comment, etc.)

4. **Configuration**
   - Save API keys securely
   - Choose hotkey
   - Language selection

```python
# gui.py (using PyQt5)
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt

class SettingsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Voice-to-Text Settings")
        layout = QVBoxLayout()
        
        label = QLabel("API Key (for Claude):")
        self.api_key_input = QLineEdit()
        layout.addWidget(label)
        layout.addWidget(self.api_key_input)
        
        save_button = QPushButton("Save Settings")
        save_button.clicked.connect(self.save_settings)
        layout.addWidget(save_button)
        
        self.setLayout(layout)
    
    def save_settings(self):
        # Save to config file
        pass
```

---

### Phase 3: Production Features (Weeks 7+)

1. **Performance Optimization**
   - Background Whisper loading
   - GPU acceleration
   - Caching

2. **Advanced Formatting**
   - Context awareness
   - Multiple language support
   - Custom dictionaries

3. **Analytics**
   - Track time saved
   - Usage patterns
   - Performance metrics

4. **Distribution**
   - Exe installer (PyInstaller)
   - Auto-updates
   - Telemetry (optional)

---

## LLM Cost Analysis

### Option A: No LLM (Regex-based)
```
Monthly Cost: $0
Speed: Instant
Accuracy: 70%
```

### Option B: Claude API for Polishing
```
Cost per minute of speech: ~$0.002
1 hour of usage: ~$0.12
1000 hours/month: ~$120
Monthly estimate: $10-20 for light usage
```

### Option C: Azure Speech Services
```
Base speech recognition: $1 per hour
Pro: Better accuracy than Whisper
Con: More expensive
```

### Option D: Local Everything (Recommended)
```
Whisper (local) + Regex polishing
Cost: $0
Speed: Slower but acceptable
Quality: Good enough for most tasks
```

---

## Installation & Dependencies

### Step 1: Install Python 3.10+
```bash
# From python.org or Windows Store
```

### Step 2: Create Virtual Environment
```bash
python -m venv voice_to_text
voice_to_text\Scripts\activate
```

### Step 3: Install Required Packages
```bash
# For MVP
pip install openai-whisper
pip install sounddevice
pip install soundfile
pip install pynput
pip install pyautogui
pip install pywin32
pip install anthropic

# For GUI (Phase 2)
pip install PyQt5

# For distribution
pip install pyinstaller
```

### Step 4: Download Whisper Model
```bash
# Downloads ~1.5GB to your PC
whisper --model base --language en --task transcribe test.mp3
```

---

## Development Roadmap (3-Month Plan)

### Month 1: MVP
- [x] Hotkey capture (F12)
- [x] Audio recording
- [x] Local Whisper transcription
- [x] Regex text cleaning
- [x] Clipboard text injection
- [ ] Testing across apps

**Deliverable:** Working CLI app that records on F12, transcribes, cleans, and injects text

### Month 2: Enhanced Version
- [ ] LLM integration (Claude)
- [ ] Windows system tray icon
- [ ] Settings GUI
- [ ] Custom hotkey selection
- [ ] Performance optimization
- [ ] Support for 10+ apps

**Deliverable:** GUI app with configurable settings and better text quality

### Month 3: Polish & Distribution
- [ ] Bug fixes from beta testing
- [ ] Performance optimization
- [ ] Create installer (.exe)
- [ ] Auto-update system
- [ ] User documentation
- [ ] Code syntax support

**Deliverable:** Polished, distributable application

---

## Cost Breakdown

| Phase | Component | Cost | Notes |
|-------|-----------|------|-------|
| MVP | Whisper (local) | $0 | One-time download |
| MVP | API keys | $0-5 | Start free tier |
| Phase 2 | Claude API (optional) | $10-20/month | Only if using LLM polishing |
| Phase 3 | Distribution tools | $0 | PyInstaller is free |
| **Total** | | **$10-25/month** | Mainly API costs |

---

## Potential Issues & Solutions

### Issue 1: Slow Transcription
**Problem:** Whisper takes 10-30 seconds to process
**Solutions:**
- Use Azure/Google Cloud Speech (faster, costs money)
- Run on GPU (requires CUDA)
- Pre-warm the model on startup

### Issue 2: Inaccurate Transcription
**Problem:** Background noise, accents, technical terms
**Solutions:**
- Use better microphone
- Add noise suppression
- Use larger Whisper model (medium/large)
- Create custom vocabulary

### Issue 3: Text Not Injecting
**Problem:** Works in some apps, not others
**Solutions:**
- Try clipboard method (most reliable)
- Check app permissions
- Add delays between operations
- Test in each app individually

### Issue 4: Privacy Concerns
**Problem:** Data sent to cloud APIs
**Solutions:**
- Use local Whisper only
- Use self-hosted LLM (Ollama)
- Enable local processing option

---

## Learning Resources

- **Whisper:** https://github.com/openai/whisper
- **pynput:** https://pynput.readthedocs.io/
- **PyAutogui:** https://pyautogui.readthedocs.io/
- **Claude API:** https://docs.anthropic.com/
- **Windows API:** https://docs.microsoft.com/en-us/windows/win32/

---

## Next Steps

1. **Clone or create a repository** on GitHub
2. **Start with Phase 1 code** above
3. **Test with a simple app** (Notepad)
4. **Gradually add features** from Phase 2
5. **Get feedback** from beta testers
6. **Optimize and polish** for Phase 3

**Estimated total development time:** 8-12 weeks for a fully functional desktop app

Would you like me to explain any specific component in more detail?
