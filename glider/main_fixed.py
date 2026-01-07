# main.py
import threading
import sys
from pathlib import Path

# Import our modules
from hotkey_listener import HotkeyListener
from audio_capture_fixed import AudioRecorder
from speech_recognition_fixed import SpeechToText
from text_polish import TextPolisher
from text_injector import TextInjector
from config import ConfigManager

class VoiceToTextApp:
    """Main Voice-to-Text Application"""
    
    def __init__(self):
        """Initialize the application"""
        # Load configuration
        self.config = ConfigManager()
        config_data = self.config.load_config()
        
        # Initialize components
        try:
            self.audio_recorder = AudioRecorder()
            print("✅ Audio recorder initialized")
        except Exception as e:
            print(f"❌ Failed to initialize audio recorder: {e}")
            sys.exit(1)
        
        try:
            model = config_data.get('whisper_model', 'base')
            self.stt = SpeechToText(model_name=model, device="cpu")
        except Exception as e:
            print(f"❌ Failed to load Whisper model: {e}")
            sys.exit(1)
        
        # Initialize polisher
        use_llm = config_data.get('use_llm', False)
        self.polisher = TextPolisher(use_llm=use_llm)
        print("✅ Text polisher initialized")
        
        # Initialize text injector
        self.injector = TextInjector()
        print("✅ Text injector initialized")
        
        # Hotkey setup
        hotkey = config_data.get('hotkey', 'f12')
        self.hotkey_listener = HotkeyListener(hotkey)
        self.hotkey_listener.on_press(self.on_hotkey_press)
        self.hotkey_listener.on_release(self.on_hotkey_release)
        print(f"✅ Hotkey listener initialized (hotkey: {hotkey})")
        
        # State
        self.is_recording = False
        self.record_thread = None
    
    def on_hotkey_press(self):
        """Called when hotkey is pressed"""
        if not self.is_recording:
            self.is_recording = True
            
            # Start recording in a background thread
            self.record_thread = threading.Thread(target=self.handle_recording)
            self.record_thread.daemon = True
            self.record_thread.start()
    
    def on_hotkey_release(self):
        """Called when hotkey is released"""
        if self.is_recording:
            self.is_recording = False
            # Wait briefly for thread to finish
            if self.record_thread:
                self.record_thread.join(timeout=2)
    
    def handle_recording(self):
        """Handle audio recording, transcription, and text injection"""
        try:
            # Start recording
            if not self.audio_recorder.start_recording():
                print("❌ Failed to start recording")
                return
            
            # Keep recording until hotkey is released
            while self.is_recording:
                import time
                time.sleep(0.1)
            
            # Stop recording and get audio file
            audio_file = self.audio_recorder.stop_recording()
            if not audio_file:
                print("❌ Failed to save audio")
                return
            
            # Transcribe audio
            try:
                raw_text = self.stt.transcribe(audio_file)
            except Exception as e:
                print(f"❌ Transcription failed: {e}")
                return
            
            if not raw_text:
                print("⚠️  No speech detected")
                return
            
            # Polish text
            polished_text = self.polisher.polish(raw_text)
            print(f"✨ Polished: {polished_text}")
            
            # Inject text
            if self.injector.inject(polished_text):
                print(f"✅ Text injected successfully!")
            else:
                print("⚠️  Could not inject text (make sure a text field is focused)")
            
        except Exception as e:
            print(f"❌ Error in recording: {e}")
    
    def run(self):
        """Start the application"""
        print("\n" + "=" * 50)
        print("🎤 Voice-to-Text Application")
        print("=" * 50)
        
        config_data = self.config.load_config()
        print(f"Hotkey: {config_data.get('hotkey', 'F12').upper()}")
        print(f"Whisper Model: {config_data.get('whisper_model', 'base')}")
        print(f"Use LLM: {config_data.get('use_llm', False)}")
        print("=" * 50)
        
        print("\n📌 Instructions:")
        print("1. Click in a text field (email, chat, code editor)")
        print("2. Press and HOLD F12 (or your configured hotkey)")
        print("3. Speak naturally")
        print("4. Release F12 when done")
        print("5. Text appears automatically!")
        
        print("\n💡 Tips:")
        print("- The app works in ANY text field")
        print("- Filler words are automatically removed")
        print("- Works in Gmail, Slack, VS Code, Discord, etc.")
        
        print("\nPress Ctrl+C to exit\n")
        
        # Start hotkey listener
        self.hotkey_listener.start()
        
        try:
            # Keep the app running
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n👋 Shutting down...")
            self.hotkey_listener.stop()
            print("✅ Goodbye!")

if __name__ == "__main__":
    app = VoiceToTextApp()
    app.run()
