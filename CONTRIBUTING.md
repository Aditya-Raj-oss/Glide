# Contributing to Glaido Windows Version

Thank you for your interest in contributing to Glaido! We welcome all kinds of contributions.

## 📋 Code of Conduct

Be respectful, inclusive, and constructive. We're building this for everyone.

## 🐛 Reporting Bugs

### Before Creating a Bug Report
- Check existing issues
- Read the documentation
- Try troubleshooting steps

### How to Report a Bug
1. Use a clear, descriptive title
2. Describe the exact steps to reproduce
3. Describe the behavior you observed
4. Describe what you expected
5. Include screenshots if helpful
6. Include your setup:
   - Windows version
   - Python version
   - Whisper model used

**Example:**
```
Title: Text injection fails in Discord

Steps:
1. Launch Glaido with `python main.py`
2. Open Discord and click in a message field
3. Press F12 and say "test message"
4. Release F12

Expected: Text appears in Discord
Actual: Text does not appear

Setup:
- Windows 11
- Python 3.11.0
- Whisper model: base
```

## 🎯 Suggesting Features

### Before Suggesting
- Check if feature already exists
- Search existing issues
- Check the roadmap

### How to Suggest
1. Use a clear title
2. Describe the feature
3. Explain why it's useful
4. Show examples if possible
5. Mention any similar features in other apps

**Example:**
```
Title: Add support for custom dictionaries

Description:
Many technical users need custom vocabulary (company names, technical terms)
that Whisper doesn't recognize well.

Use Case:
A developer using Glaido could define custom terms:
- "OAuth" instead of "OAuth"
- "FastAPI" instead of "Fast API"

This would improve accuracy for specialized users.
```

## 💻 Contributing Code

### Getting Started
1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/glaido-windows.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make changes
5. Test thoroughly
6. Commit and push
7. Create a Pull Request

### Code Style
- Follow PEP 8
- Use meaningful variable names
- Add comments for complex logic
- Keep functions focused and small

**Example:**
```python
# Good
def polish_with_regex(self, raw_text):
    """Remove filler words and fix grammar in transcribed text."""
    text = raw_text.strip()
    
    # Remove common filler words
    filler_words = r'\b(um|uh|like|you know)\b'
    text = re.sub(filler_words, '', text, flags=re.IGNORECASE)
    
    return text

# Avoid
def p(rt):
    """Process text."""
    return re.sub(r'\b(um|uh)\b', '', rt)
```

### Testing
- Test your changes thoroughly
- Test in multiple applications (Notepad, VS Code, etc.)
- Test edge cases
- Test error handling

### Commit Messages
Use clear, descriptive commit messages:

```
# Good
git commit -m "Add support for custom hotkeys"
git commit -m "Fix text injection in Firefox"
git commit -m "Improve Whisper model loading performance"

# Avoid
git commit -m "fixes"
git commit -m "changes"
git commit -m "update"
```

### Pull Request Process
1. Update documentation if needed
2. Add tests for new features
3. Write a clear PR description
4. Reference any related issues
5. Be responsive to feedback

**PR Template:**
```
## Description
What does this PR do?

## Why?
Why is this needed?

## Testing
How did you test this?

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] Changes are tested
- [ ] No new warnings
```

## 📚 Improving Documentation

Documentation improvements are very welcome!

### Areas to Improve
- Fix typos
- Clarify explanations
- Add examples
- Add troubleshooting steps
- Translate documentation

### How to Contribute
1. Fork the repository
2. Edit the relevant `.md` file
3. Preview changes locally
4. Create a Pull Request

## 🌍 Translations

Help translate Glaido to other languages!

**Current translations needed:**
- Spanish
- French
- German
- Portuguese
- Chinese
- Japanese

### How to Contribute Translations
1. Copy `START_HERE.md` to `START_HERE_[LANGUAGE_CODE].md`
2. Translate the content
3. Create a Pull Request

Example: `START_HERE_es.md` for Spanish

## 🔧 Setting Up Development Environment

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/glaido-windows.git
cd glaido-windows

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dev dependencies
pip install -r requirements.txt
pip install black flake8 pytest

# Format code
black *.py

# Check style
flake8 *.py

# Run tests (when available)
pytest
```

## 🏗️ Architecture Overview

### Key Components
- `main.py` - Application entry point
- `hotkey_listener.py` - Global hotkey handling
- `audio_capture.py` - Audio recording
- `speech_recognition.py` - Whisper integration
- `text_polish.py` - Text cleaning
- `text_injector.py` - Text injection

### How It Works
1. User presses hotkey (F12)
2. Audio is captured from microphone
3. Whisper transcribes audio to text
4. Text is polished (cleaned up)
5. Text is injected into active application

### Adding Features
1. Identify which module it belongs to
2. Add method to appropriate class
3. Update `main.py` if needed
4. Write tests
5. Update documentation

**Example: Adding support for new language**
```python
# In main.py or config.py
def change_language(self, lang_code):
    """Change the language for transcription."""
    self.config['language'] = lang_code
    self.stt = SpeechToText(language=lang_code)
```

## 🎯 Priority Areas for Contribution

### High Priority
- Performance optimization
- Bug fixes
- Testing improvements
- Documentation

### Medium Priority
- New features
- UI improvements
- Code refactoring
- Examples

### Low Priority
- Minor optimizations
- Code style improvements
- Comments

## 📞 Getting Help

- **Questions?** Open a GitHub Discussion
- **Stuck?** Ask in an issue
- **Want feedback?** Create a draft PR
- **Need help?** Message a maintainer

## 🙏 Thank You!

Contributors make this project possible. Your work is appreciated!

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Happy Contributing!** 🚀
