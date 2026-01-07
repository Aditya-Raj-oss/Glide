# Glide Architecture Overview

This document describes the high‑level architecture of Glide so that future
contributors (including your future self) can quickly understand how the
pieces fit together.

## 1. Major Components

Glide is split into four main layers:

1. **Input & Control**
   - `hotkey_listener.py` – global hotkey handling using `pynput`.
   - `audio_capture.py` – microphone recording to a temporary WAV file.

2. **Speech & Text Processing**
   - `speech_recognition.py` – wraps OpenAI Whisper to transcribe audio.
   - `text_polish.py` – optional cleanup pass for the raw transcript.

3. **Output / System Integration**
   - `text_injector.py` – uses the clipboard plus `Ctrl+V` to paste text into
     the currently active window.
   - `glide_overlay.py` – small always‑on‑top Tkinter window with pill +
     waveform animation to indicate recording/processing state.
   - `glide_tray.py` – system tray icon and menu (start/stop listening, quit).

4. **Application Orchestration**
   - `main.py` – `VoiceToTextApp` class that wires everything together:
     - responds to hotkey events;
     - starts/stops recording;
     - runs transcription and polishing in a background thread;
     - triggers text injection and overlay state transitions.
   - `config.py` – loads/saves user settings under `~/.glide_unknown`.

## 2. Typical Flow

1. User presses and holds the hotkey (default `F8`).
2. `hotkey_listener.py` notifies `VoiceToTextApp.handle_hotkey()`.
3. `VoiceToTextApp.start_recording()`:
   - starts `AudioRecorder.start_recording()`;
   - shows the overlay via `RecordingOverlay.start()`.
4. User releases the hotkey.
5. `VoiceToTextApp.stop_recording()`:
   - keeps the overlay visible while processing;
   - starts a background thread that runs `process_audio()`.
6. `process_audio()`:
   - stops and saves audio to a temp WAV file;
   - calls `SpeechToText.transcribe()` to get raw text;
   - passes text through `TextPolisher` (regex / optional LLM);
   - logs the pair (raw + polished) under `~/.glide_unknown/user_memory.jsonl`;
   - uses `TextInjector.inject_via_clipboard()` to paste text into the active
     window.
7. When processing is done, the overlay is stopped and the temp audio file is
   deleted.

## 3. Configuration & Persistence

- `config.py` stores settings in `~/.glide_unknown/config.json`.
- Settings include: hotkey, Whisper model, language, LLM options, etc.
- User transcription history is stored as JSON lines in
  `~/.glide_unknown/user_memory.jsonl` for potential future features.

## 4. Packaging

- `Glide.spec` defines a PyInstaller build that creates a `Glide.exe` with:
  - bundled Python runtime;
  - all required modules and resources.
- `dist/Glide.exe` can be distributed to non‑technical Windows users who
  should not need Python installed separately.

## 5. Archived / Legacy Content

The `glider/` directory contains older Glaido‑Windows documentation,
troubleshooting guides, and experimental code. It is **not** required for the
current Glide runtime, but may be useful as historical reference or for
understanding past design decisions.

## 6. Design Goals

- **Minimal friction** for end users – one hotkey, one overlay, works in any
  Windows text box.
- **Local processing** – Whisper runs on the user’s machine by default.
- **Clear layering** – input, processing, integration, and orchestration kept
  in separate modules.
- **Low coupling** – speech recognition and text polishing are independent of
  UI and system‑integration code, so they can be swapped or improved later.
