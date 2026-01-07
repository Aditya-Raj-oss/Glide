# speech_recognition.py
import whisper
import os
from pathlib import Path

class SpeechToText:
    """Converts audio files to text using OpenAI Whisper."""
    
    def __init__(self, model_name="base", language=None, device="cpu"):
        """
        Initialize Whisper model.
        
        Args:
            model_name: Size of model (tiny, base, small, medium, large)
            language: Language code (e.g., 'en', 'es', 'fr')
            device: 'cpu' or 'cuda' for GPU
        """
        self.model_name = model_name
        self.language = language
        self.device = device
        
        print(f"🎧 Loading Whisper model: {model_name}")
        try:
            self.model = whisper.load_model(model_name, device=device)
            print("✅ Model loaded")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            raise
    
    def transcribe(self, audio_file, verbose=False):
        """
        Transcribe audio file to text.
        
        Args:
            audio_file: Path to audio file (.wav, .mp3, .m4a, etc.)
            verbose: Print transcription progress
            
        Returns:
            Transcribed text string
        """
        try:
            if not os.path.exists(audio_file):
                raise FileNotFoundError(f"Audio file not found: {audio_file}")
            
            print(f"🎯 Transcribing...")
            
            # Transcribe using Whisper
            result = self.model.transcribe(
                audio_file,
                language=self.language,
                verbose=False,
                fp16=False  # Force FP32 (important for CPU)
            )
            
            # Extract text from result
            text = result.get("text", "").strip()
            
            if not text:
                print("⚠️  No speech detected in audio")
                return ""
            
            print(f"✅ Transcribed: {text}")
            return text
            
        except FileNotFoundError as e:
            print(f"❌ File error: {e}")
            raise
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            raise
    
    def transcribe_with_timestamps(self, audio_file):
        """
        Transcribe audio and include timestamps.
        Returns list of segments with timing information.
        """
        try:
            result = self.model.transcribe(
                audio_file,
                language=self.language,
                verbose=False,
                fp16=False
            )
            
            segments = result.get("segments", [])
            return segments
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return []
    
    def change_model(self, model_name):
        """Change to a different Whisper model."""
        try:
            print(f"📦 Switching to {model_name} model...")
            self.model_name = model_name
            self.model = whisper.load_model(model_name, device=self.device)
            print(f"✅ Model switched to {model_name}")
        except Exception as e:
            print(f"❌ Error changing model: {e}")

if __name__ == "__main__":
    # Test speech recognition
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python speech_recognition.py <audio_file> [model_name]")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    model_name = sys.argv[2] if len(sys.argv) > 2 else "base"
    
    stt = SpeechToText(model_name=model_name)
    text = stt.transcribe(audio_file)
    print(f"\nResult: {text}")
