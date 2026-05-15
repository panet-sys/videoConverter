@echo off
setlocal enabledelayedexpansion

set "REPO_URL=https://github.com/panet-yusa/videoConverter.git"
set "BASE_DIR=%~dp0"
if "%BASE_DIR:~-1%"=="\" set "BASE_DIR=%BASE_DIR:~0,-1%"

set "VENV_PYTHON=%BASE_DIR%\.venv\Scripts\python.exe"
set "VENV_PIP=%BASE_DIR%\.venv\Scripts\pip.exe"
set "FFMPEG_BIN=%BASE_DIR%\tools\ffmpeg\bin\ffmpeg.exe"

echo ===============================================
echo   Video Converter - Install / Update
echo ===============================================
echo.

REM -----------------------------------------------
REM [1/5] Git
REM -----------------------------------------------
echo [1/5] Checking Git...
where git >nul 2>&1
if errorlevel 1 (
    echo   Git not found. Installing via winget...
    where winget >nul 2>&1
    if errorlevel 1 (
        echo.
        echo [ERROR] winget is not available.
        echo   Please install Git manually:
        echo   https://git-scm.com/download/win
        echo.
        pause
        exit /b 1
    )
    winget install --id Git.Git --source winget --accept-package-agreements --accept-source-agreements
    if errorlevel 1 (
        echo [ERROR] Git installation failed.
        pause
        exit /b 1
    )
    set "PATH=%PATH%;C:\Program Files\Git\cmd"
    where git >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Git installed but not recognized in this session.
        echo   Please restart your PC and re-run this file.
        pause
        exit /b 1
    )
)
echo   OK
echo.

REM -----------------------------------------------
REM [2/5] Clone or pull
REM -----------------------------------------------
echo [2/5] Fetching latest source...
if exist "%BASE_DIR%\.git" (
    echo   Updating existing repository...
    pushd "%BASE_DIR%"
    git pull --ff-only
    if errorlevel 1 (
        echo [ERROR] git pull failed.
        popd
        pause
        exit /b 1
    )
    popd
) else (
    echo   Cloning from repository...
    set "TMP_CLONE=%TEMP%\vidconv_%RANDOM%%RANDOM%"
    git clone --depth 1 %REPO_URL% "!TMP_CLONE!"
    if errorlevel 1 (
        echo [ERROR] git clone failed. Check your internet connection.
        pause
        exit /b 1
    )
    echo   Moving files into place...
    robocopy "!TMP_CLONE!" "%BASE_DIR%" /E /MOVE /NFL /NDL /NJH /NJS /NC /NS /NP >nul
    rmdir /s /q "!TMP_CLONE!" 2>nul
)
echo   OK
echo.

REM -----------------------------------------------
REM [3/5] Python 3.11
REM -----------------------------------------------
echo [3/5] Checking Python 3.11...

set "PYTHON_EXE="

REM Try py launcher first
where py >nul 2>&1
if not errorlevel 1 (
    py -3.11 --version >nul 2>&1
    if not errorlevel 1 (
        for /f "delims=" %%p in ('py -3.11 -c "import sys; print(sys.executable)"') do set "PYTHON_EXE=%%p"
    )
)

REM Fall back to python in PATH
if not defined PYTHON_EXE (
    where python >nul 2>&1
    if not errorlevel 1 (
        python --version 2>&1 | findstr /r "Python 3\.11\." >nul
        if not errorlevel 1 set "PYTHON_EXE=python"
    )
)

if not defined PYTHON_EXE (
    echo   Python 3.11 not found. Installing via winget...
    where winget >nul 2>&1
    if errorlevel 1 (
        echo.
        echo [ERROR] winget is not available.
        echo   Please install Python 3.11 manually:
        echo   https://www.python.org/downloads/release/python-3119/
        echo.
        pause
        exit /b 1
    )
    winget install --id Python.Python.3.11 --source winget --accept-package-agreements --accept-source-agreements
    if errorlevel 1 (
        echo [ERROR] Python installation failed.
        pause
        exit /b 1
    )
    REM Refresh PATH in current session
    for /f "delims=" %%p in ('powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable(\"Path\",\"Machine\")+\";\"+ [Environment]::GetEnvironmentVariable(\"Path\",\"User\")"') do set "PATH=%%p"
    where py >nul 2>&1
    if not errorlevel 1 (
        py -3.11 --version >nul 2>&1
        if not errorlevel 1 (
            for /f "delims=" %%p in ('py -3.11 -c "import sys; print(sys.executable)"') do set "PYTHON_EXE=%%p"
        )
    )
    if not defined PYTHON_EXE (
        echo [ERROR] Python 3.11 installed but not recognized in this session.
        echo   Please restart your PC and re-run this file.
        pause
        exit /b 1
    )
)

echo   OK: %PYTHON_EXE%
echo.

REM -----------------------------------------------
REM [4/5] Virtual environment + dependencies
REM -----------------------------------------------
echo [4/5] Setting up virtual environment...

if exist "%VENV_PYTHON%" (
    echo   .venv already exists. Checking dependencies...
) else (
    "%PYTHON_EXE%" -m venv "%BASE_DIR%\.venv"
    if not exist "%VENV_PYTHON%" (
        echo [ERROR] Failed to create .venv.
        pause
        exit /b 1
    )
    echo   .venv created.
)

echo   Installing dependencies...
"%VENV_PIP%" install tkinterdnd2 --no-warn-script-location --quiet
if errorlevel 1 (
    echo [ERROR] pip install failed.
    pause
    exit /b 1
)
"%VENV_PYTHON%" -c "import tkinterdnd2" 2>nul
if errorlevel 1 (
    echo [ERROR] Dependency check failed.
    echo   Delete the .venv folder and re-run this file.
    pause
    exit /b 1
)
echo   OK
echo.

REM -----------------------------------------------
REM [5/5] FFmpeg
REM -----------------------------------------------
echo [5/5] Downloading FFmpeg (approx. 90MB)...

set "TOOLS_DIR=%BASE_DIR%\tools"
set "FFMPEG_ZIP=%TOOLS_DIR%\ffmpeg.zip"
set "FFMPEG_URL=https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

if exist "%FFMPEG_BIN%" (
    echo   Already installed. Skipping.
    goto :done
)

if not exist "%TOOLS_DIR%" mkdir "%TOOLS_DIR%"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%FFMPEG_URL%' -OutFile '%FFMPEG_ZIP%' -UseBasicParsing"

if not exist "%FFMPEG_ZIP%" (
    echo [ERROR] FFmpeg download failed. Check your internet connection.
    pause
    exit /b 1
)

echo   Extracting...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "Expand-Archive -Path '%FFMPEG_ZIP%' -DestinationPath '%TOOLS_DIR%' -Force"
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$d=Get-ChildItem '%TOOLS_DIR%' -Directory|Where-Object{$_.Name -like 'ffmpeg-*'}|Select-Object -First 1; if($d){Rename-Item $d.FullName 'ffmpeg'}"
del "%FFMPEG_ZIP%" 2>nul

if not exist "%FFMPEG_BIN%" (
    echo [ERROR] FFmpeg extraction failed.
    pause
    exit /b 1
)
echo   OK

:done
echo.
echo ===============================================
echo   Setup Complete!
echo ===============================================
echo.
echo Double-click start_win.bat to start the app.
echo.
pause
