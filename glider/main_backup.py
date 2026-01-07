# main.py
import os
import sys
import time
import threading
from pathlib import Path

from hotkey_listener import HotkeyListener
from audio_capture import AudioRecorder
from speech_recognition import SpeechToText
from text_polish import TextPolisher
from text_injector import TextInjector
from config import load_config, get_config, set_config

class VoiceToTextApp:
    def __init__(self):
        # Load configuration
        self.config = load_config()
        
        # Initialize components
        self.recorder = AudioRecorder(temp_dir=Path.home() / ".voice_to_text" / "temp")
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
        
        # Hotkey listener
        self.hotkey_listener = HotkeyListener(
            hotkey=self.config.get("hotkey", "f12"),
            callback=self.handle_hotkey
        )
    
    def handle_hotkey(self, action):
        """Handle hotkey pressed/released"""
        if action == 'start_recording':
            self.start_recording()
        elif action == 'stop_recording':
            self.stop_recording()
    
    def start_recording(self):
        """Start recording audio"""
        if self.is_recording or self.processing:
            return
        
        self.is_recording = True
        print("\n🎤 Recording started... (speak now)")
        
        # Start recording
        self.recorder.start_recording()
    
    def stop_recording(self):
        """Stop recording and process audio"""
        if not self.is_recording:
            return
        
        self.is_recording = False
        print("⏹️  Recording stopped")
        
        # Process in background thread to avoid blocking hotkey listener
        thread = threading.Thread(target=self.process_audio, daemon=True)
        thread.start()
    
    def process_audio(self):
        """Process recorded audio (transcribe, polish, inject)"""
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
            print(f"📝 Raw text: {raw_text[:100]}..." if len(raw_text) > 100 else f"📝 Raw text: {raw_text}")
            
            # Step 3: Polish
            print("✨ Polishing text...")
            polished_text = self.polisher.polish(raw_text)
            print(f"✅ Polished: {polished_text[:100]}..." if len(polished_text) > 100 else f"✅ Polished: {polished_text}")
            
            # Step 4: Get active window info
            window_info = self.injector.get_active_window_info()
            print(f"🪟 Target window: {window_info['title']}")
            
            # Step 5: Inject text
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
    
    def run(self):
        """Main application loop"""
        print("\n" + "="*50)
        print("🚀 Voice-to-Text Application Starting")
        print("="*50)
        print(f"Hotkey: {self.config.get('hotkey', 'F12').upper()}")
        print(f"Whisper Model: {self.config.get('whisper_model', 'base')}")
        print(f"Use LLM: {self.config.get('use_llm', False)}")
        print("="*50)
        print("\n📌 Instructions:")
        print(f"1. Press and HOLD {self.config.get('hotkey', 'F12').upper()} to start recording")
        print(f"2. Release {self.config.get('hotkey', 'F12').upper()} when done speaking")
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
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n🛑 Application shutting down...")
            self.hotkey_listener.stop()
            print("Goodbye! 👋")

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
