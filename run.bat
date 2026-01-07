@echo off
REM ============================================================
REM Glide - Voice-to-Text Overlay - Run Script
REM ============================================================

cd /d "%~dp0"

echo.
echo ============================================================
echo  Glide - Voice-to-Text Overlay
echo  Brand: Glide
echo ============================================================
echo.

REM Activate Glide virtual environment
call venv\Scripts\activate.bat

if errorlevel 1 (
    echo [ERROR] Glide virtual environment not found
    echo Please run setup_glide.bat first
    pause
    exit /b 1
)

REM Run the application
python main.py

pause
