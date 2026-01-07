# audio_capture.py
import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
from pathlib import Path
import time

class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1, temp_dir=None):
        self.sample_rate = sample_rate
        self.channels = channels
        self.audio_data = None
        self.stream = None
        self.recording = False
        self.temp_dir = Path(temp_dir) if temp_dir else Path.home() / ".voice_to_text" / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
    def start_recording(self):
        """Start recording audio in background"""
        self.recording = True
        self.audio_data = []
        
        def audio_callback(indata, frames, time, status):
            if status:
                print(f"Audio status: {status}")
            self.audio_data.append(indata.copy())
        
        self.stream = sd.InputStream(
            callback=audio_callback,
            samplerate=self.sample_rate,
            channels=self.channels,
            blocksize=2048
        )
        self.stream.start()
    
    def stop_recording(self, filename="temp.wav"):
        """Stop recording and save to file"""
        if not self.recording:
            return None
        
        self.recording = False
        self.stream.stop()
        self.stream.close()
        
        if self.audio_data:
            audio = np.concatenate(self.audio_data, axis=0)
            filepath = self.temp_dir / filename
            sf.write(filepath, audio, self.sample_rate)
            return str(filepath)
        return None
    
    def record_blocking(self, duration=10, filename="temp.wav"):
        """Blocking recording for a fixed duration"""
        print(f"Recording for {duration} seconds...")
        audio = sd.rec(int(self.sample_rate * duration), 
                      samplerate=self.sample_rate, 
                      channels=self.channels)
        sd.wait()
        
        filepath = self.temp_dir / filename
        sf.write(filepath, audio, self.sample_rate)
        return str(filepath)

if __name__ == "__main__":
    recorder = AudioRecorder()
    print("Testing audio recorder...")
    
    # Test blocking recording
    filepath = recorder.record_blocking(duration=5)
    print(f"Audio saved to: {filepath}")
    
    # Verify file exists
    if Path(filepath).exists():
        print(f"✅ File size: {Path(filepath).stat().st_size} bytes")
