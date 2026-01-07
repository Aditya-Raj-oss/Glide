# ⚡ QUICK FIX - 5 MINUTES

## The Problem
Your app records but doesn't transcribe. Error: `FileNotFoundError`

**Why:** FFmpeg is missing (required by Whisper)

## The Solution (Do This Now)

### Step 1: Install FFmpeg (2 minutes)

**Choose ONE:**

**A. Using Chocolatey (Easiest)**
```powershell
# Run PowerShell as Administrator
choco install ffmpeg -y
```

**B. Using pip**
```bash
venv\Scripts\activate
pip install ffmpeg-python
```

**C. Manual** (if above don't work)
1. Download from: https://ffmpeg.org/download.html
2. Extract to: `C:\ffmpeg`
3. Add to Windows PATH (search "Environment Variables")

### Step 2: Replace 3 Files (1 minute)

**Delete these OLD files:**
- `audio_capture.py`
- `speech_recognition.py`
- `main.py`

**Rename these NEW files:**
- `audio_capture_fixed.py` → `audio_capture.py`
- `speech_recognition_fixed.py` → `speech_recognition.py`
- `main_fixed.py` → `main.py`

### Step 3: Reinstall Packages (1 minute)

```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4: Test (1 minute)

```bash
python main.py
```

Then:
1. Click in Notepad
2. Press F12
3. Say: "Test message"
4. **Text appears!** ✅

## What's New in Fixed Files

✅ **Sound animation** - Shows `[████░░░░]` while recording  
✅ **Works without FFmpeg errors** - Uses correct Whisper settings  
✅ **Better error messages** - Know what's happening  
✅ **Proper audio handling** - No more clipping or issues  

## Verify FFmpeg is Installed

```powershell
ffmpeg -version
```

Should show version info. If not, install using Step 1.

## Still Not Working?

Read: `FIX_INSTRUCTIONS.md` (detailed troubleshooting)

---

**That's it!** Your voice-to-text is now working! 🎤✨
