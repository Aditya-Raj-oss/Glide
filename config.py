# config.py
import json
import os
from pathlib import Path

# Glide-specific config directory (standalone from Glaido)
CONFIG_DIR = Path.home() / ".glide_unknown"
CONFIG_FILE = CONFIG_DIR / "config.json"

# Default configuration
DEFAULT_CONFIG = {
    "project_stamp": "unknown",
    "hotkey": "f8",
    "use_llm": False,
    # LLM configuration
    # provider: "none", "ollama", "lmstudio", or "anthropic"
    "llm_provider": "ollama",
    # model name depends on provider, e.g. "phi3:mini" or "llama3" for Ollama
    "llm_model": "phi3:mini",
    # endpoint for LM Studio / OpenAI-compatible servers
    "llm_endpoint": "http://localhost:1234/v1/chat/completions",
    # Whisper / STT
    "whisper_model": "base",
    "recording_duration": 30,
    "use_clipboard": True,
    "language": "en",
    "api_key": "",
    # Windows autostart (handled via registry helper)
    "auto_start": False,
    # Optional Qt UI (tray icon + soundwave). Disabled by default because
    # missing Qt platform plugins can crash the app. Enable only if your
    # PyQt5 / Qt installation is working.
    "enable_qt_ui": False,
}

def load_config():
    """Load configuration from file"""
    CONFIG_DIR.mkdir(exist_ok=True)
    
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    else:
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

def save_config(config):
    """Save configuration to file"""
    CONFIG_DIR.mkdir(exist_ok=True)
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def get_config(key, default=None):
    """Get specific config value"""
    config = load_config()
    return config.get(key, default)

def set_config(key, value):
    """Set specific config value"""
    config = load_config()
    config[key] = value
    save_config(config)
