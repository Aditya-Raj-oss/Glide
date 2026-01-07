# settings.py
import os
from config import load_config, save_config

def show_menu():
    """Display settings menu"""
    config = load_config()
    
    print("\n" + "="*50)
    print("⚙️  Settings Menu")
    print("="*50)
    print("\nCurrent Configuration:")
    print(f"1. Hotkey: {config.get('hotkey', 'f12').upper()}")
    print(f"2. Whisper Model: {config.get('whisper_model', 'base')}")
    print(f"3. Use LLM: {config.get('use_llm', False)}")
    print(f"4. Language: {config.get('language', 'en')}")
    print(f"5. API Key: {'Set' if config.get('api_key') else 'Not set'}")
    print("\n6. Test audio recording")
    print("7. Test text injection")
    print("0. Back to main\n")

def change_hotkey():
    """Change hotkey"""
    config = load_config()
    
    print("\nAvailable hotkeys:")
    print("F1-F12, ESC, or any standard key")
    print(f"Current: {config.get('hotkey', 'f12').upper()}")
    
    new_hotkey = input("Enter new hotkey (default: f12): ").strip().lower() or "f12"
    
    if new_hotkey in ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12']:
        config['hotkey'] = new_hotkey
        save_config(config)
        print(f"✅ Hotkey changed to: {new_hotkey.upper()}")
    else:
        print("❌ Invalid hotkey")

def change_whisper_model():
    """Change Whisper model"""
    config = load_config()
    
    print("\nAvailable models:")
    print("- tiny (39M, fastest, ~1s per 10s audio)")
    print("- base (140M, good balance, ~4s per 10s audio)")
    print("- small (244M, better accuracy, ~15s per 10s audio)")
    print("- medium (769M, high accuracy, ~40s per 10s audio)")
    print("- large (2.9GB, best accuracy, ~60s per 10s audio)")
    print(f"\nCurrent: {config.get('whisper_model', 'base')}")
    
    model = input("Enter model (default: base): ").strip().lower() or "base"
    
    if model in ['tiny', 'base', 'small', 'medium', 'large']:
        config['whisper_model'] = model
        save_config(config)
        print(f"✅ Model changed to: {model}")
        print("⏳ Model will be downloaded on next use...")
    else:
        print("❌ Invalid model")

def toggle_llm():
    """Toggle LLM usage"""
    config = load_config()
    current = config.get('use_llm', False)
    
    print(f"\nCurrent LLM setting: {'Enabled' if current else 'Disabled'}")
    print("Using LLM will improve text quality but requires API key")
    
    choice = input("Enable LLM? (y/n): ").strip().lower()
    
    if choice == 'y':
        config['use_llm'] = True
        api_key = input("Enter Anthropic API key: ").strip()
        if api_key:
            config['api_key'] = api_key
            save_config(config)
            print("✅ LLM enabled with API key")
        else:
            print("❌ No API key provided")
    elif choice == 'n':
        config['use_llm'] = False
        save_config(config)
        print("✅ LLM disabled (using regex-based polishing)")

def test_audio_recording():
    """Test audio recording"""
    from audio_capture import AudioRecorder
    
    print("\nTesting audio recording...")
    print("Recording for 3 seconds...")
    
    recorder = AudioRecorder()
    filepath = recorder.record_blocking(duration=3)
    
    import os
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print(f"✅ Audio test successful!")
        print(f"   File: {filepath}")
        print(f"   Size: {size} bytes")
    else:
        print("❌ Audio test failed")

def test_text_injection():
    """Test text injection"""
    import time
    from text_injector import TextInjector
    
    print("\nText Injection Test")
    print("1. Click in a text field (e.g., Notepad)")
    print("2. Wait 3 seconds...")
    
    time.sleep(3)
    
    injector = TextInjector()
    test_text = "This is a test from Voice-to-Text! ✅"
    
    success = injector.inject_via_clipboard(test_text)
    
    if success:
        print("✅ Text injection successful!")
    else:
        print("❌ Text injection failed")

def main():
    """Settings menu loop"""
    while True:
        show_menu()
        choice = input("Enter choice: ").strip()
        
        if choice == '0':
            break
        elif choice == '1':
            change_hotkey()
        elif choice == '2':
            change_whisper_model()
        elif choice == '3':
            toggle_llm()
        elif choice == '4':
            print("Language settings - TODO")
        elif choice == '5':
            toggle_llm()  # For now, API key is set with LLM toggle
        elif choice == '6':
            test_audio_recording()
        elif choice == '7':
            test_text_injection()
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main()
