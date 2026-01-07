# 🔧 MANUAL FIX: Whisper Error - Step by Step

If `fix_error.bat` doesn't work, follow these steps manually.

---

## 📋 Option A: Simple Manual Fix (5 minutes)

### Step 1: Open Command Prompt

1. Press `Win + R`
2. Type: `cmd`
3. Press Enter

### Step 2: Navigate to Your Folder

```bash
cd D:\A,I toolsor projects\glaido-windows\glaido-windows
```

(Replace with your actual path)

### Step 3: Delete Old Virtual Environment

```bash
rmdir /s /q venv
```

When asked "Are you sure (Y/N)?", type `Y` and press Enter.

### Step 4: Create Fresh Environment

```bash
python -m venv venv
```

Wait for completion (takes ~1 minute).

### Step 5: Activate It

```bash
venv\Scripts\activate
```

You should now see `(venv)` at the start of your command prompt.

### Step 6: Update Pip

```bash
python -m pip install --upgrade pip
```

### Step 7: Install Dependencies

```bash
pip install -r requirements.txt --no-cache-dir
```

Wait for completion (takes 3-5 minutes).

### Step 8: Test It

```bash
python -c "import whisper; print('SUCCESS: Whisper is installed!')"
```

If you see "SUCCESS", continue to Step 9.

### Step 9: Run the App

```bash
python main.py
```

**Done!** 🎉

---

## 📋 Option B: Install Packages One by One (If Option A Fails)

If Option A has issues, try this:

```bash
# Step 1: Activate virtual environment
venv\Scripts\activate

# Step 2: Update pip
python -m pip install --upgrade pip

# Step 3: Install torch (required for Whisper)
pip install torch>=2.0.0 --no-cache-dir

# Step 4: Install torchaudio
pip install torchaudio>=2.0.0 --no-cache-dir

# Step 5: Install Whisper
pip install openai-whisper --no-cache-dir

# Step 6: Install audio packages
pip install sounddevice --no-cache-dir
pip install soundfile --no-cache-dir

# Step 7: Install input/output packages
pip install pynput --no-cache-dir
pip install pyautogui --no-cache-dir
pip install pywin32 --no-cache-dir

# Step 8: Install API packages
pip install anthropic --no-cache-dir

# Step 9: Install utilities
pip install python-dotenv numpy --no-cache-dir

# Step 10: Test
python -c "import whisper; print('SUCCESS')"

# Step 11: Run
python main.py
```

---

## 📋 Option C: Download Pre-Built Whisper (Advanced)

If you're having torch/whisper issues:

```bash
# Step 1: Clear everything
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate

# Step 2: Install CPU-only torch (no GPU needed)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

# Step 3: Install Whisper
pip install openai-whisper --no-cache-dir

# Step 4: Install other packages
pip install sounddevice soundfile pynput pyautogui pywin32 anthropic --no-cache-dir

# Step 5: Test and run
python -c "import whisper; print('SUCCESS')"
python main.py
```

---

## 🧹 Option D: Nuclear Reset (Last Resort)

If nothing else works:

```bash
# Delete absolutely everything
rmdir /s /q venv
rmdir /s /q __pycache__
del *.pyc 2>nul

# Start completely fresh
python -m venv venv
venv\Scripts\activate

# Install in correct order
python -m pip install --upgrade pip setuptools wheel

# Install dependencies fresh
pip install torch>=2.0.0 --no-cache-dir --force-reinstall
pip install torchaudio>=2.0.0 --no-cache-dir --force-reinstall
pip install openai-whisper --no-cache-dir --force-reinstall
pip install sounddevice soundfile --no-cache-dir --force-reinstall
pip install pynput pyautogui --no-cache-dir --force-reinstall
pip install pywin32 --no-cache-dir --force-reinstall
pip install anthropic python-dotenv numpy --no-cache-dir --force-reinstall

# Verify
python -c "import whisper; print('SUCCESS')"

# Run
python main.py
```

---

## ✅ Verification Commands

Run these to verify each step works:

```bash
# Activate first
venv\Scripts\activate

# Test imports
python -c "import torch; print('✅ Torch OK')"
python -c "import torchaudio; print('✅ Torchaudio OK')"
python -c "import whisper; print('✅ Whisper OK')"
python -c "import sounddevice; print('✅ Sounddevice OK')"
python -c "import pynput; print('✅ Pynput OK')"
python -c "import pyautogui; print('✅ Pyautogui OK')"
python -c "import anthropic; print('✅ Anthropic OK')"

# Test all at once
python -c "import whisper, torch, sounddevice, pynput, pyautogui, anthropic; print('✅✅✅ ALL OK!')"
```

---

## 🎯 Which Option Should I Choose?

| Situation | Try This |
|-----------|----------|
| First time, no errors yet | Run `fix_error.bat` |
| Got Whisper error | Option A (simple) |
| Option A didn't work | Option B (one-by-one) |
| Still have torch issues | Option C (CPU-only) |
| Nothing else worked | Option D (nuclear reset) |

---

## 📊 Common Errors & Solutions

### Error: "Python is not recognized"
```bash
# Solution: Add Python to PATH
# 1. Uninstall Python
# 2. Reinstall and check "Add Python to PATH"
# 3. Restart computer
```

### Error: "pip: command not found"
```bash
# Solution: Use python -m pip
python -m pip install --upgrade pip
python -m pip install -r requirements.txt --no-cache-dir
```

### Error: "No module named '_multiprocessing'"
```bash
# Solution: Use CPU-only torch
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### Error: "Permission denied"
```bash
# Solution: Run as Administrator
# 1. Right-click Command Prompt
# 2. Click "Run as administrator"
# 3. Run the commands again
```

### Error: "Virtual environment not created"
```bash
# Solution: Ensure python is in PATH and disk has space
# 1. Check Python: python --version
# 2. Check disk: enough space? (needs 2GB minimum)
# 3. Try again: python -m venv venv
```

---

## 🆘 Still Stuck?

1. **Try Option A first** (Simple manual fix)
2. **If that fails, try Option B** (One by one installation)
3. **If torch issues, try Option C** (CPU-only)
4. **Last resort, try Option D** (Nuclear reset)

If NONE of these work:

1. Uninstall and reinstall Python 3.13 (not 3.14)
2. Follow Option A with Python 3.13
3. Run setup.bat
4. It should work!

---

## ✨ After Successful Fix

Once everything is installed:

```bash
# You can now run
python main.py

# Or use the launcher
run.bat

# Or use the automated fix script
fix_error.bat

# All will work!
```

---

## 💡 Pro Tips

- Always use `--no-cache-dir` when pip has issues
- Always update pip before installing other packages
- Always activate venv before installing anything
- Always test imports before running main.py
- Always have 2GB+ free disk space

---

## 🎯 Quick Summary

**TL;DR:**
1. Delete venv folder
2. Run `fix_error.bat` OR follow Option A
3. Done!

**That's it!** 🚀

---

## 📞 If Still Not Working

Try these in this order:
1. Restart your computer
2. Run Command Prompt as Administrator
3. Update Windows
4. Reinstall Python (check "Add to PATH")
5. Try Option D (nuclear reset)
6. Reinstall with Python 3.13 instead of 3.14

---

**You can do this!** 💪

The fix is simple, just follow one of the options above.
