@echo off
REM ============================================================
REM Glide - Standalone Setup Script (experimental project: stamp=unknown)
REM ============================================================

cd /d "%~dp0"

echo.
echo [1/3] Creating virtual environment for Glide...
python -m venv venv

if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)

echo.
echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate venv.
    pause
    exit /b 1
)

echo.
echo [3/3] Installing Glide dependencies...
python -m pip install --upgrade pip
REM Core runtime deps
python -m pip install openai-whisper torch pynput sounddevice soundfile numpy pywin32 pyautogui
REM UI deps
python -m pip install pystray pillow

echo.
echo ✅ Glide setup complete.
echo To run Glide, use:
echo   venv\Scripts\python.exe main.py
pause
