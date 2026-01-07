# hotkey_listener.py
from pynput import keyboard
import threading
import time

class HotkeyListener:
    def __init__(self, hotkey="f12", callback=None):
        self.hotkey = hotkey.lower()
        self.callback = callback
        self.listener = None
        self.is_pressed = False
        self.listener_thread = None
        
        # Map string hotkey names to pynput keys
        self.key_map = {
            'f1': keyboard.Key.f1,
            'f2': keyboard.Key.f2,
            'f3': keyboard.Key.f3,
            'f4': keyboard.Key.f4,
            'f5': keyboard.Key.f5,
            'f6': keyboard.Key.f6,
            'f7': keyboard.Key.f7,
            'f8': keyboard.Key.f8,
            'f9': keyboard.Key.f9,
            'f10': keyboard.Key.f10,
            'f11': keyboard.Key.f11,
            'f12': keyboard.Key.f12,
            'esc': keyboard.Key.esc,
            'ctrl': keyboard.Key.ctrl,
            'shift': keyboard.Key.shift,
            'alt': keyboard.Key.alt,
            'space': keyboard.Key.space,
            'enter': keyboard.Key.enter,
        }
    
    def on_press(self, key):
        """Called when a key is pressed"""
        try:
            # Compare with configured hotkey
            key_str = str(key).lower()
            
            # Handle function keys and special keys
            if hasattr(key, 'name'):
                key_name = key.name.lower()
                if key_name == self.hotkey:
                    if not self.is_pressed:
                        self.is_pressed = True
                        if self.callback:
                            self.callback('start_recording')
        except Exception as e:
            print(f"Error in on_press: {e}")
    
    def on_release(self, key):
        """Called when a key is released"""
        try:
            if hasattr(key, 'name'):
                key_name = key.name.lower()
                if key_name == self.hotkey:
                    if self.is_pressed:
                        self.is_pressed = False
                        if self.callback:
                            self.callback('stop_recording')
        except Exception as e:
            print(f"Error in on_release: {e}")
    
    def start(self):
        """Start listening for hotkeys"""
        print(f"🎧 Hotkey listener started (listening for: {self.hotkey})")
        
        def listen():
            with keyboard.Listener(
                on_press=self.on_press,
                on_release=self.on_release
            ) as self.listener:
                self.listener.join()
        
        self.listener_thread = threading.Thread(target=listen, daemon=True)
        self.listener_thread.start()
    
    def stop(self):
        """Stop listening for hotkeys"""
        if self.listener:
            self.listener.stop()
            print("🛑 Hotkey listener stopped")

if __name__ == "__main__":
    def handle_hotkey(action):
        if action == 'start_recording':
            print("🎤 Recording started")
        elif action == 'stop_recording':
            print("⏹️  Recording stopped")
    
    listener = HotkeyListener(hotkey="f12", callback=handle_hotkey)
    listener.start()
    
    print("Press F12 to test (Press Ctrl+C to exit)")
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        listener.stop()
        print("Done!")
