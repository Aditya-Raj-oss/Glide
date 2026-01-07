# main.py
"""
Glaido Windows Version - Voice-to-Text Application
With Animated Soundwave Recording Indicator
"""

import os
import sys
import time
import threading
import json
from datetime import datetime
from pathlib import Path

from hotkey_listener import HotkeyListener
from audio_capture import AudioRecorder
from speech_recognition import SpeechToText
from text_polish import TextPolisher
from text_injector import TextInjector
from config import load_config, get_config, set_config

# Non-Qt UI: status overlay + pystray tray icon
# We now use the pure Tkinter overlay from glide_overlay.RecordingOverlay,
# which closely matches the Exact design but works reliably in the EXE.
from glide_overlay import RecordingOverlay
from glide_tray import TrayController

class VoiceToTextApp:
    def __init__(self):
        # Load configuration
        self.config = load_config()
        
        # Initialize non-Qt UI components
        self.overlay = RecordingOverlay()
        self.tray = TrayController(app_ref=self)
        self.tray.start()
        
        # Initialize components (Glide-specific temp dir)
        self.recorder = AudioRecorder(temp_dir=Path.home() / ".glide_unknown" / "temp")
        self.stt = SpeechToText(
            model_size=self.config.get("whisper_model", "base"),
            language=self.config.get("language", "en")
        )
        
        api_key = self.config.get("api_key", "")
        self.polisher = TextPolisher(
            use_llm=self.config.get("use_llm", False),
            api_key=api_key if api_key else None
        )
        
        self.injector = TextInjector()
        
        # State
        self.is_recording = False
        self.processing = False
        
        # Hotkey listener (default F8 for Glide experiments)
        self.hotkey_listener = HotkeyListener(
            hotkey=self.config.get("hotkey", "f8"),
            callback=self.handle_hotkey
        )
        self.listening_enabled = True
    
    def handle_hotkey(self, action):
        """Handle hotkey pressed/released"""
        if not self.listening_enabled:
            return
        if action == 'start_recording':
            self.start_recording()
        elif action == 'stop_recording':
            self.stop_recording()

    # Methods used by tray/settings UI
    def start_hotkey_listener(self):
        self.listening_enabled = True
        # Listener thread is already running; just enable reactions
        print("[INFO] Hotkey listening enabled")

    def stop_hotkey_listener(self):
        self.listening_enabled = False
        print("[INFO] Hotkey listening disabled")

    def update_from_settings(self, hotkey: str, whisper_model: str, use_llm: bool):
        """Apply settings changed from the SettingsWindow."""
        # Update in-memory config snapshot
        self.config["hotkey"] = hotkey
        self.config["whisper_model"] = whisper_model
        self.config["use_llm"] = use_llm

        # Update hotkey listener
        self.hotkey_listener.hotkey = hotkey

        # Note: for whisper model / LLM toggle we keep it simple and
        # apply on next full restart of the app (to avoid reloading models
        # while they may be in use).
        print("[INFO] Settings updated. For model changes, restart the app to reload models.")

    def shutdown(self):
        """Gracefully shut down from tray."""
        print("\n🛑 Application shutting down from tray...")
        try:
            if self.hotkey_listener:
                self.hotkey_listener.stop()
        finally:
            sys.exit(0)
    
    def start_recording(self):
        """Start recording audio"""
        if self.is_recording or self.processing:
            return
        
        self.is_recording = True
        print("\n🎤 Recording started... (speak now)")
        
        # Show overlay animation (best-effort; never block recording)
        try:
            if self.overlay is None:
                self.overlay = RecordingOverlay()
            self.overlay.start()
        except Exception as e:
            print(f"[Glide][WARN] Overlay error: {e}")
        
        # Start recording
        self.recorder.start_recording()
    
    def stop_recording(self):
        """Stop recording and begin processing the captured audio."""
        if not self.is_recording:
            return

        self.is_recording = False
        print("⏹️  Recording stopped")

        # IMPORTANT:
        # We deliberately KEEP the overlay visible here so the user
        # sees continuous feedback while their speech is being processed.
        # The overlay will be stopped at the end of `process_audio`.
        try:
            if self.overlay is None:
                # Best-effort: if the overlay failed to start during
                # recording, create and start it now so the user still
                # gets a visual "processing" indicator.
                self.overlay = RecordingOverlay()
                self.overlay.start()
        except Exception as e:
            print(f"[Glide][WARN] Overlay transition error: {e}")

        # Process in background thread to avoid blocking hotkey listener
        thread = threading.Thread(target=self.process_audio, daemon=True)
        thread.start()
    
    def process_audio(self):
        """Process recorded audio (transcribe, polish, inject)."""
        if self.processing:
            return

        self.processing = True

        try:
            # Step 1: Save audio
            print("💾 Saving audio...")
            audio_file = self.recorder.stop_recording("temp.wav")

            if not audio_file:
                print("❌ No audio recorded")
                return

            # Step 2: Transcribe
            print("🎯 Transcribing...")
            raw_text = self.stt.transcribe(audio_file)
            print(
                f"📝 Raw text: {raw_text[:100]}..." if len(raw_text) > 100 else f"📝 Raw text: {raw_text}"
            )

            # Step 3: Polish (use long-text aware method when available)
            print("✨ Polishing text...")
            if hasattr(self.polisher, "polish_long"):
                polished_text = self.polisher.polish_long(raw_text)
            else:
                polished_text = self.polisher.polish(raw_text)
            print(
                f"✅ Polished: {polished_text[:100]}..."
                if len(polished_text) > 100
                else f"✅ Polished: {polished_text}"
            )

            # Step 4: Log this pair to a simple RAG file for future learning (Glide-specific)
            try:
                log_dir = Path.home() / ".glide_unknown"
                log_dir.mkdir(exist_ok=True)
                log_file = log_dir / "user_memory.jsonl"
                record = {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "raw_text": raw_text,
                    "polished_text": polished_text,
                }
                with log_file.open("a", encoding="utf-8") as f:
                    json.dump(record, f, ensure_ascii=False)
                    f.write("\n")
            except Exception as log_err:
                print(f"[WARN] Failed to write user memory log: {log_err}")

            # Step 5: Get active window info (for logging only)
            window_info = self.injector.get_active_window_info()
            print(f"🪟 Target window: {window_info['title']}")

            # Step 6: Inject text
            print("📤 Injecting text...")
            success = self.injector.inject_via_clipboard(polished_text)

            if success:
                print("✅ Done! Text inserted successfully\n")
            else:
                print("❌ Failed to inject text\n")

            # Cleanup
            if os.path.exists(audio_file):
                os.remove(audio_file)

        except Exception as e:
            print(f"❌ Error processing audio: {e}")
            import traceback
            traceback.print_exc()

        finally:
            self.processing = False

            # When all processing is finished, hide the overlay so the
            # user knows Glide is fully done.
            try:
                if self.overlay:
                    self.overlay.stop()
            except Exception as e:
                print(f"[Glide][WARN] Overlay stop error after processing: {e}")
            finally:
                # Force recreation next time to avoid stale Tk state
                self.overlay = None
    
    def run(self):
        """Main application loop"""
        print("\n" + "="*50)
        print("🚀 Voice-to-Text Application Starting")
        print("="*50)
        print(f"Hotkey: {self.config.get('hotkey', 'F8').upper()}")
        print(f"Whisper Model: {self.config.get('whisper_model', 'base')}")
        print(f"Use LLM: {self.config.get('use_llm', False)}")
        print("="*50)
        print("\n📌 Instructions:")
        print(f"1. Press and HOLD {self.config.get('hotkey', 'F8').upper()} to start recording")
        print(f"2. Release {self.config.get('hotkey', 'F8').upper()} when done speaking")
        print("3. Text will be automatically transcribed and injected")
        
        print("\n💡 Tips:")
        print("- Click in a text field before pressing the hotkey")
        print("- Speak clearly for better accuracy")
        print("- The app works in any text field (email, chat, code, etc)")
        print("\nPress Ctrl+C to exit\n")
        
        # Start hotkey listener
        self.hotkey_listener.start()
        
        # Keep app running
        try:
            # Just keep the main thread alive; tray + overlay run in background threads
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n🛑 Application shutting down...")
            self.hotkey_listener.stop()
            print("Goodbye! 👋")
            sys.exit(0)

def main():
    """Entry point"""
    try:
        app = VoiceToTextApp()
        app.run()
    except KeyboardInterrupt:
        print("\nShutdown by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
