@echo off
:: =============================================
::  Video Converter - Windows Setup
::  Double-click this file to run setup
::
::  Requires: Python 3.11 (https://www.python.org/)
:: =============================================

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "VENV_PYTHON=%VENV_DIR%\Scripts\python.exe"
set "VENV_PIP=%VENV_DIR%\Scripts\pip.exe"

echo =============================================
echo   Video Converter - Windows Setup
echo =============================================
echo.

if exist "%VENV_PYTHON%" (
    echo [OK] Setup already completed.
    echo.
    echo Run start_win.bat to start the application.
    echo.
    pause
    exit /b 0
)

:: --- Check Python installation ---
echo [1/3] Checking Python installation...

python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Python not found.
    echo.
    echo Please install Python 3.11 from:
    echo   https://www.python.org/downloads/release/python-3119/
    echo.
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do set "PY_VER=%%v"
echo [OK] Found Python %PY_VER%

for /f "tokens=1,2 delims=." %%a in ("%PY_VER%") do (
    set "PY_MAJOR=%%a"
    set "PY_MINOR=%%b"
)

if not "%PY_MAJOR%"=="3" goto :version_warning
if not "%PY_MINOR%"=="11" goto :version_warning
goto :version_ok

:version_warning
echo.
echo [WARNING] Python 3.11 is recommended, but %PY_VER% was found.
echo           The application may not work correctly.
echo.
set /p cont="Continue anyway? [Y/N]: "
if /i not "%cont%"=="Y" (
    echo Setup cancelled.
    pause
    exit /b 1
)

:version_ok
echo.

:: --- Create virtual environment ---
echo [2/3] Creating virtual environment (.venv)...

python -m venv "%VENV_DIR%"

if not exist "%VENV_PYTHON%" (
    echo.
    echo [ERROR] Failed to create virtual environment.
    echo.
    pause
    exit /b 1
)

echo [OK] Virtual environment created.
echo.

:: --- Install dependencies ---
echo [3/4] Installing dependencies (tkinterdnd2)...

"%VENV_PIP%" install tkinterdnd2 --no-warn-script-location --quiet

"%VENV_PYTHON%" -c "import tkinterdnd2" 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Dependency installation failed.
    echo Delete the .venv folder and run this script again.
    echo.
    pause
    exit /b 1
)

echo [OK] Dependencies installed.
echo.

:: --- Download FFmpeg ---
echo [4/4] Downloading FFmpeg (approx. 90MB)...

set "TOOLS_DIR=%SCRIPT_DIR%tools"
set "FFMPEG_BIN=%TOOLS_DIR%\ffmpeg\bin\ffmpeg.exe"
set "FFMPEG_ZIP=%TOOLS_DIR%\ffmpeg.zip"
set "FFMPEG_URL=https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

if exist "%FFMPEG_BIN%" (
    echo [OK] FFmpeg already installed.
    goto :setup_complete
)

if not exist "%TOOLS_DIR%" mkdir "%TOOLS_DIR%"

powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%FFMPEG_URL%' -OutFile '%FFMPEG_ZIP%' -UseBasicParsing"

if not exist "%FFMPEG_ZIP%" (
    echo.
    echo [ERROR] FFmpeg download failed. Check your internet connection.
    echo.
    pause
    exit /b 1
)

echo Extracting FFmpeg...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Path '%FFMPEG_ZIP%' -DestinationPath '%TOOLS_DIR%' -Force"

powershell -NoProfile -ExecutionPolicy Bypass -Command "$item = Get-ChildItem '%TOOLS_DIR%' -Directory | Where-Object { $_.Name -like 'ffmpeg-*' } | Select-Object -First 1; if ($item) { Rename-Item $item.FullName 'ffmpeg' }"

del "%FFMPEG_ZIP%" 2>nul

if not exist "%FFMPEG_BIN%" (
    echo.
    echo [ERROR] FFmpeg extraction failed.
    echo.
    pause
    exit /b 1
)

echo [OK] FFmpeg installed.

:setup_complete
echo.
echo =============================================
echo   Setup Complete!
echo =============================================
echo.
echo Run start_win.bat to start the application.
echo.
pause
