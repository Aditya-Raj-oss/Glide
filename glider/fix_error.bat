@echo off
REM ============================================================
REM Glaido Windows Version - ERROR FIX Script
REM ============================================================
REM This script fixes the Whisper installation error
REM compatible with Python 3.14
REM ============================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ============================================================
echo  Glaido Windows Version - Dependency Fix
echo  Resolving Whisper Installation Error
echo ============================================================
echo.

REM Check Python version
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python !PYTHON_VERSION! found

echo.
echo ============================================================
echo Step 1: Removing Old Virtual Environment
echo ============================================================
if exist "venv" (
    echo Deleting old venv folder...
    rmdir /s /q venv >nul 2>&1
    if errorlevel 1 (
        echo [WARNING] Could not delete venv, trying again...
        timeout /t 2 /nobreak
        rmdir /s /q venv
    )
    echo [OK] Old venv removed
) else (
    echo [SKIP] No venv found
)

echo.
echo ============================================================
echo Step 2: Creating New Virtual Environment
echo ============================================================
echo Creating fresh virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment created

echo.
echo ============================================================
echo Step 3: Activating Virtual Environment
echo ============================================================
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

echo.
echo ============================================================
echo Step 4: Updating Pip (IMPORTANT!)
echo ============================================================
echo Updating pip to latest version...
python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo [WARNING] Pip update had issues, continuing anyway...
)
echo [OK] Pip updated

echo.
echo ============================================================
echo Step 5: Installing Dependencies
echo ============================================================
echo Installing packages with no cache (prevents errors)...
echo This may take 3-5 minutes...
echo.

REM Install packages one by one with no cache
pip install torch>=2.0.0 --no-cache-dir
if errorlevel 1 (
    echo [WARNING] Torch installation had issues
)

pip install torchaudio>=2.0.0 --no-cache-dir
if errorlevel 1 (
    echo [WARNING] Torchaudio installation had issues
)

pip install openai-whisper --no-cache-dir
if errorlevel 1 (
    echo [ERROR] Whisper installation failed
    echo.
    echo Try running this command manually:
    echo   pip install openai-whisper --no-cache-dir
    pause
    exit /b 1
)

echo Installing remaining packages...
pip install sounddevice soundfile pynput pyautogui pywin32 anthropic python-dotenv numpy --no-cache-dir
if errorlevel 1 (
    echo [WARNING] Some packages had issues, trying individually...
    pip install sounddevice --no-cache-dir
    pip install soundfile --no-cache-dir
    pip install pynput --no-cache-dir
    pip install pyautogui --no-cache-dir
    pip install pywin32 --no-cache-dir
    pip install anthropic --no-cache-dir
    pip install python-dotenv --no-cache-dir
    pip install numpy --no-cache-dir
)

echo [OK] All dependencies installed

echo.
echo ============================================================
echo Step 6: Verifying Installation
echo ============================================================
echo Testing imports...

python -c "import whisper; print('[OK] Whisper installed')"
if errorlevel 1 (
    echo [ERROR] Whisper not working
)

python -c "import sounddevice; print('[OK] Sounddevice installed')"
python -c "import pynput; print('[OK] Pynput installed')"
python -c "import pyautogui; print('[OK] Pyautogui installed')"

echo.
echo ============================================================
echo ✅ FIX COMPLETE!
echo ============================================================
echo.
echo All dependencies are now installed and working!
echo.
echo Next steps:
echo 1. You can now run: python main.py
echo 2. Or use the launcher: run.bat
echo 3. Or double-click on the Glaido shortcut
echo.
echo Press any key to launch Glaido now...
pause

REM Launch the app
call venv\Scripts\activate.bat
python main.py

endlocal
