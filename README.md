# Glide
Voice-to-Text for Windows – Type 5× faster by speaking

Glide is a small Windows companion app that lets you **hold a hotkey, speak,
and have your words typed into any text field** (email, docs, chat, code,
etc.). It runs in the background, shows a modern pill-shaped overlay while
listening, and pastes the transcribed text where your cursor is.

## Features

- 🎙️ **Global hotkey dictation** – press and hold (default `F8`), speak, release.
- 🪟 **Works in any Windows app** – browsers, editors, chat apps, terminals.
- 🔊 **Smooth overlay animation** – pill + waveform while recording/processing.
- 🧠 **Whisper-based speech recognition** – local model, runs on your machine.
- ✨ **Text polishing** – optional cleanup to remove filler words and fix basics.
- 📋 **Clipboard-based injection** – robust, doesn’t depend on app integrations.
- 🧾 **Simple config file** – JSON-based settings in your home directory.

## Project Structure (core files)

- `main.py` – main entry point, orchestrates hotkey → record → transcribe → paste.
- `audio_capture.py` – records microphone audio to a temporary WAV file.
- `speech_recognition.py` – Whisper wrapper with Windows-friendly defaults.
- `text_polish.py` – cleans up raw transcripts (regex and optional LLM backends).
- `text_injector.py` – pastes text into the active window via clipboard + Ctrl+V.
- `glide_overlay.py` – Tkinter pill overlay and waveform animation.
- `glide_tray.py` – system tray icon using `pystray`.
- `hotkey_listener.py` – global hotkey listener using `pynput`.
- `config.py` – loads/saves JSON config under `~/.glide_unknown/config.json`.
- `Glide.spec` – PyInstaller spec for building a `Glide.exe`.
- `requirements.txt` – Python dependencies.
- `glider/` – archived docs, legacy experiments, and troubleshooting notes.

## Installation (developer / power user)

Requirements:
- Windows 10/11
- Python 3.10+ (64-bit) added to PATH
- A working microphone

```powershell
cd "D:\A,I toolsor projects\Glide"  # or wherever you cloned the repo

python -m venv venv
venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt

# Run Glide
python main.py
```

Then:
1. Click in any text field (Notepad, browser, VS Code, etc.).
2. Press and **hold** your configured hotkey (default `F8`).
3. Speak clearly.
4. Release the hotkey.
5. Glide transcribes, polishes, and pastes the text into the active window.

## Building a standalone `Glide.exe` (optional)

If you want a single-file Windows app using PyInstaller:

```powershell
venv\Scripts\activate
pyinstaller Glide.spec
```

The built executable will be under `dist/Glide.exe`.

## Licensing

Glide’s **source code** is provided under a custom **Non-Commercial License**:

- ✅ Free for **personal**, **educational**, and other **non-commercial** use.
- ❌ **Commercial use is not allowed** without a separate commercial license.

See the `LICENSE` file for full terms.

If you are a company or wish to bundle Glide in a paid product or service,
please contact the author to discuss commercial licensing.

## Archived docs and experiments

The `glider/` folder contains older Glaido/Glaido-Windows documentation,
troubleshooting guides, experimental overlays, and migration notes. These are
kept for reference but are **not required** for running the current Glide app.
