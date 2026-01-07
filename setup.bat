@echo off
REM ============================================================
REM Glaido Windows Version - Automated Setup Script
REM ============================================================
REM This script automatically:
REM 1. Checks if Python is installed
REM 2. Creates virtual environment
REM 3. Installs all dependencies
REM 4. Downloads Whisper model
REM 5. Creates shortcuts
REM ============================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ============================================================
echo  ^|  Glaido Windows Version - Setup
echo  ^|  Voice-to-Text for Any Application
echo ============================================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Important: Check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

REM Get Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python !PYTHON_VERSION! found

echo.
echo ============================================================
echo Step 1: Creating Virtual Environment
echo ============================================================
if exist "venv" (
    echo [SKIP] Virtual environment already exists
) else (
    echo Creating new virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

echo.
echo ============================================================
echo Step 2: Activating Virtual Environment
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
echo Step 3: Installing Dependencies
echo ============================================================
echo This may take 3-5 minutes...
echo.
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    echo Please run this script again or check your internet connection
    pause
    exit /b 1
)
echo [OK] All dependencies installed

echo.
echo ============================================================
echo Step 4: Downloading Whisper Model
echo ============================================================
echo This downloads a 1.5GB model (only needed once)...
echo.
python -c "import whisper; whisper.load_model('base')"
if errorlevel 1 (
    echo [WARNING] Whisper model download may have issues
    echo Don't worry, it will download on first use
    echo.
) else (
    echo [OK] Whisper model downloaded
)

echo.
echo ============================================================
echo Step 5: Creating Shortcuts
echo ============================================================

REM Create shortcut to run the app
echo Creating desktop shortcut...
powershell -Command ^
  "$WshShell = New-Object -ComObject WScript.Shell; " ^
  "$Shortcut = $WshShell.CreateShortcut(\"%USERPROFILE%\Desktop\Glaido.lnk\"); " ^
  "$Shortcut.TargetPath = \"%cd%\run.bat\"; " ^
  "$Shortcut.WorkingDirectory = \"%cd%\"; " ^
  "$Shortcut.IconLocation = \"%SYSTEMROOT%\System32\imageres.dll,3\"; " ^
  "$Shortcut.Save()"

if errorlevel 1 (
    echo [WARNING] Could not create desktop shortcut
) else (
    echo [OK] Desktop shortcut created
)

echo.
echo ============================================================
echo ✅ SETUP COMPLETE!
echo ============================================================
echo.
echo You can now:
echo.
echo Option 1: Double-click "Glaido" on your Desktop
echo Option 2: Run this command:
echo   run.bat
echo Option 3: Run directly:
echo   python main.py
echo.
echo Press any key to launch Glaido now...
echo.
pause

REM Launch the app
call venv\Scripts\activate.bat
python main.py

endlocal
