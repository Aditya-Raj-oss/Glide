@echo off
REM ============================================================
REM Build standalone Glide.exe using PyInstaller
REM ============================================================

cd /d "%~dp0"

echo.
echo [1/3] Activating Glide virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

echo.
echo [2/3] Installing PyInstaller (if needed)...
python -m pip install --upgrade pip
python -m pip install pyinstaller

echo.
echo [3/3] Building Glide.exe with PyInstaller...
pyinstaller --noconsole --onefile --icon "Icon\Glide logo.ico" --name Glide main.py

if errorlevel 1 (
    echo.
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo Build complete.
echo Output: dist\Glide.exe
pause
