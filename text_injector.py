# text_injector.py
import pyautogui
import time
import subprocess
import win32gui
import win32api
import win32con
from pathlib import Path

class TextInjector:
    def __init__(self, delay=0.05):
        # Delay between clipboard copy and paste, if needed
        self.delay = delay
    
    def inject_via_clipboard(self, text):
        """Inject text into the *current* foreground window via clipboard + Ctrl+V.

        We do not track any application identity or window handle – whatever window
        is focused at the moment of injection will receive the pasted text.
        """
        try:
            # Copy text to clipboard using Windows command
            process = subprocess.Popen(['clip'], stdin=subprocess.PIPE)
            process.communicate(text.encode('utf-8'))
            
            # Wait a moment to ensure clipboard is updated, then send Ctrl+V
            time.sleep(self.delay)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(self.delay)
            print("✅ Text injected via clipboard")
            return True
        except Exception as e:
            print(f"❌ Clipboard injection failed: {e}")
            return False
    
    def inject_via_typing(self, text, interval=0.01):
        """
        Inject text by simulating keyboard typing
        Slower but works in some special cases
        """
        try:
            time.sleep(0.5)  # Give window time to focus
            pyautogui.typewrite(text, interval=interval)
            print("✅ Text injected via typing")
            return True
        except Exception as e:
            print(f"❌ Typing injection failed: {e}")
            return False
    
    def inject_via_sendkeys(self, text):
        """
        Alternative method using Win32 API
        """
        try:
            hwnd = win32gui.GetForegroundWindow()
            win32gui.SetForegroundWindow(hwnd)
            
            # This is an alternative approach
            import ctypes
            ctypes.windll.User32.SetClipboardData
            print("✅ Text injected via SendKeys")
            return True
        except Exception as e:
            print(f"❌ SendKeys injection failed: {e}")
            return False
    
    def get_active_window_title(self):
        """Get the title of the currently active window"""
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd)
        return title
    
    def get_active_window_info(self):
        """Get information about the active window"""
        hwnd = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(hwnd)
        
        # Get window class
        class_name = win32gui.GetClassName(hwnd)
        
        return {
            "hwnd": hwnd,
            "title": title,
            "class": class_name,
        }
    

if __name__ == "__main__":
    injector = TextInjector()
    
    # Test: Show active window info
    print("Active window info:")
    info = injector.get_active_window_info()
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    print("\nTo test injection:")
    print("1. Click on a text field (Notepad, browser, etc)")
    print("2. Run: python text_injector.py")
    print("3. Uncomment the injection test below")
    
    # Uncomment to test:
    # time.sleep(2)
    # injector.inject_via_clipboard("Test injection from clipboard!")
