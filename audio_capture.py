# audio_capture.py
import sounddevice as sd
import soundfile as sf
import numpy as np
import sys
from pathlib import Path
import time

class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1, temp_dir=None):
        self.sample_rate = sample_rate
        self.channels = channels
        self.audio_data = None
        self.stream = None
        self.recording = False
        # Use Glide-specific temp directory so experiments are isolated
        self.temp_dir = Path(temp_dir) if temp_dir else Path.home() / ".glide_unknown" / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
    def show_sound_animation(self, level):
        """Display sound level animation with visual bars."""
        # Create visual bars based on audio level (0-1 range)
        bar_length = int(level * 30)  # Scale to 30 chars max
        filled = "█" * bar_length
        empty = "░" * (30 - bar_length)
        bar = f"[{filled}{empty}]"
        percentage = int(level * 100)
        
        # Show animation line
        sys.stdout.write(f"\r🎤 Recording... {bar} {percentage:3d}%")
        sys.stdout.flush()
    
    def start_recording(self):
        """Start recording audio in background with visual feedback"""
        self.recording = True
        self.audio_data = []
        
        print("\n🎤 Recording started... (speak now)")
        print("Watch the sound levels below:")
        
        max_level = 0
        callback_counter = 0  # throttle console updates to reduce CPU
        
        def audio_callback(indata, frames, time_info, status):
            nonlocal max_level, callback_counter
            if status:
                # Don't print status messages during recording
                pass
            
            # Copy audio data
            data = indata.copy()
            self.audio_data.append(data)
            
            # Calculate RMS (root mean square) for sound level
            if len(data) > 0:
                rms = np.sqrt(np.mean(data**2))
                # Normalize to 0-1 range (adjust multiplier if needed)
                level = min(1.0, rms * 5)
                max_level = max(max_level, level)

                # Update the terminal animation only every other callback to
                # cut console I/O in half (significant on Windows consoles).
                callback_counter += 1
                if callback_counter % 2 == 0:
                    self.show_sound_animation(level)
        
        try:
            self.stream = sd.InputStream(
                callback=audio_callback,
                samplerate=self.sample_rate,
                channels=self.channels,
                blocksize=2048,
                device=None  # Use default device
            )
            self.stream.start()
        except Exception as e:
            print(f"\n❌ Error starting recording: {e}")
            self.recording = False
            return False
        
        return True
    
    def stop_recording(self, filename="temp.wav"):
        """Stop recording and save to file"""
        if not self.recording:
            return None
        
        self.recording = False
        
        try:
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None
            
            print("\n")  # New line after animation
            print("⏹️  Recording stopped")
            
            if self.audio_data and len(self.audio_data) > 0:
                # Concatenate all audio chunks
                audio = np.concatenate(self.audio_data, axis=0)
                
                # Normalize audio to prevent clipping
                max_val = np.max(np.abs(audio))
                if max_val > 0:
                    audio = audio / max_val * 0.95  # 95% to avoid clipping
                
                # Save to file
                filepath = self.temp_dir / filename
                print("💾 Saving audio...")
                sf.write(filepath, audio, self.sample_rate)
                print(f"✅ Audio saved: {filepath}")
                
                self.audio_data = None  # Clear memory
                return str(filepath)
            else:
                print("❌ No audio data recorded")
                return None
                
        except Exception as e:
            print(f"\n❌ Error stopping recording: {e}")
            return None
    
    def record_blocking(self, duration=10, filename="temp.wav", show_animation=True):
        """Blocking recording for a fixed duration with animation"""
        print(f"\n🎤 Recording for {duration} seconds...")
        print("Watch the sound levels below:")
        
        # Record in chunks to show animation
        chunk_size = int(self.sample_rate * 0.1)  # 100ms chunks
        total_frames = int(self.sample_rate * duration)
        audio_chunks = []
        
        try:
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                blocksize=chunk_size,
                device=None
            )
            stream.start()
            
            frames_recorded = 0
            while frames_recorded < total_frames:
                data = stream.read(chunk_size)[0]
                audio_chunks.append(data)
                frames_recorded += len(data)
                
                if show_animation:
                    # Show progress
                    progress = frames_recorded / total_frames
                    bar_length = int(progress * 30)
                    filled = "█" * bar_length
                    empty = "░" * (30 - bar_length)
                    
                    # Calculate level for this chunk
                    if len(data) > 0:
                        rms = np.sqrt(np.mean(data**2))
                        level = min(1.0, rms * 5)
                        level_display = int(level * 100)
                    else:
                        level_display = 0
                    
                    sys.stdout.write(f"\r🎤 Recording [{filled}{empty}] {progress*100:.0f}% ({level_display:3d}%)")
                    sys.stdout.flush()
            
            stream.stop()
            stream.close()
            
            print("\n")  # New line
            
            if audio_chunks:
                audio = np.concatenate(audio_chunks, axis=0)
                
                # Normalize
                max_val = np.max(np.abs(audio))
                if max_val > 0:
                    audio = audio / max_val * 0.95
                
                filepath = self.temp_dir / filename
                print("💾 Saving audio...")
                sf.write(filepath, audio, self.sample_rate)
                print(f"✅ Audio saved: {filepath}")
                return str(filepath)
            else:
                print("❌ No audio recorded")
                return None
                
        except Exception as e:
            print(f"\n❌ Recording error: {e}")
            return None

if __name__ == "__main__":
    recorder = AudioRecorder()
    print("Testing audio recorder...")
    
    # Test blocking recording
    filepath = recorder.record_blocking(duration=5)
    if filepath:
        print(f"✅ Audio saved to: {filepath}")
        
        # Verify file exists
        if Path(filepath).exists():
            size_kb = Path(filepath).stat().st_size / 1024
            print(f"✅ File size: {size_kb:.2f} KB")
