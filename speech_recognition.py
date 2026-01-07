# speech_recognition.py
"""Speech recognition for Glide (standalone experiment).

Compared to the original project, this version:
- Prefers a slightly larger model by default for better clarity ("small").
- Uses more deterministic decoding (temperature 0) and beam search.
- Disables cross-segment conditioning to reduce error accumulation.
These are similar ideas to what high-quality cloud STT systems do internally:
focus on a stronger model + careful decoding rather than just the defaults.
"""

import os
from pathlib import Path

import whisper


class SpeechToText:
    def __init__(self, model_size="small", language="en"):
        # Use a slightly larger default model in Glide for clarity experiments
        self.model_size = model_size
        self.language = language
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load Whisper model (downloads on first use)."""
        print(f"[Glide] Loading Whisper model: {self.model_size}")
        self.model = whisper.load_model(self.model_size)
        print("[Glide] ✅ Model loaded")
    
    def transcribe(self, audio_file, verbose=False):
        """Transcribe audio file to text.

        On Windows laptops the Whisper beam search settings (beam_size/best_of)
        can be quite CPU-heavy. By default we now run in a "fast" greedy mode
        that is much lighter. If you want maximum accuracy and don't mind the
        extra load, set the environment variable GLIDE_WHISPER_MODE=accurate.
        """
        if not os.path.exists(audio_file):
            raise FileNotFoundError(f"Audio file not found: {audio_file}")
        
        print(f"[Glide] Transcribing {audio_file}...")
        
        mode = os.getenv("GLIDE_WHISPER_MODE", "fast").lower()
        use_beam = mode == "accurate"

        kwargs = {
            "language": self.language,
            "verbose": verbose,
            "temperature": 0.0,
            # Reduces error accumulation across segments.
            "condition_on_previous_text": False,
        }
        if use_beam:
            # Higher accuracy, more CPU.
            kwargs.update(beam_size=5, best_of=3)

        result = self.model.transcribe(audio_file, **kwargs)
        return result["text"]
    
    def transcribe_with_confidence(self, audio_file):
        """Transcribe and return basic metadata (for future use)."""
        result = self.model.transcribe(
            audio_file,
            language=self.language,
            temperature=0.0,
            beam_size=5,
            best_of=3,
            condition_on_previous_text=False,
        )
        
        return {
            "text": result.get("text", ""),
            "language": result.get("language", self.language),
        }

if __name__ == "__main__":
    stt = SpeechToText()
    print("✅ Speech recognition module ready")
    print("\nAvailable models: tiny, base, small, medium, large")
    print("Larger models = better accuracy but slower")
