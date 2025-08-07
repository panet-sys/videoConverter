@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Portable Video Converter - Execution Script

set "SCRIPT_DIR=%~dp0"

:: Try dist\VideoConverter with embedded Python first (build_portable.bat with embedded Python)
if exist "%SCRIPT_DIR%dist\VideoConverter\python-portable\python.exe" (
    echo Starting from dist\VideoConverter with embedded Python...
    cd /d "%SCRIPT_DIR%dist\VideoConverter"
    set "PATH=%~dp0python-portable;%PATH%"
    set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
    "python-portable\python.exe" "main.py"
    pause
    goto :end
)

:: Try dist\VideoConverter with venv (build_portable.bat fallback)
if exist "%SCRIPT_DIR%dist\VideoConverter\venv\Scripts\python.exe" (
    echo Starting from dist\VideoConverter with venv...
    cd /d "%SCRIPT_DIR%dist\VideoConverter"
    "venv\Scripts\python.exe" "main.py"
    pause
    goto :end
)

:: Try current directory with embedded Python
if exist "%SCRIPT_DIR%python-portable\python.exe" (
    echo Starting from current directory with embedded Python...
    set "PATH=%SCRIPT_DIR%python-portable;%PATH%"
    set "PYTHONPATH=%SCRIPT_DIR%src;%PYTHONPATH%"
    "%SCRIPT_DIR%python-portable\python.exe" "%SCRIPT_DIR%main.py"
    pause
    goto :end
)

:: Try current directory with venv (direct build_portable.bat)
if exist "%SCRIPT_DIR%venv\Scripts\python.exe" (
    echo Starting from current directory with venv...
    "%SCRIPT_DIR%venv\Scripts\python.exe" "%SCRIPT_DIR%main.py"
    pause
    goto :end
)

:: Try python-portable (embedded version)
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHONW_EXE=%PYTHON_DIR%\pythonw.exe"

if not exist "%PYTHON_EXE%" (
    echo Python environment not found.
    echo Please run initial setup.
    echo.
    echo Run setup_portable.bat? [Y/N]
    set /p choice=
    if /i "%choice%"=="Y" (
        call "%SCRIPT_DIR%setup_portable.bat"
        if errorlevel 1 exit /b 1
    ) else (
        echo Setup was cancelled.
        pause
        exit /b 1
    )
)

:: Set Python path to environment variables
set "PATH=%PYTHON_DIR%;%PYTHON_DIR%\Scripts;%PATH%"
set "PYTHONPATH=%SCRIPT_DIR%src;%PYTHONPATH%"

:: Start application with console output
echo Starting Video Converter...
"%PYTHON_EXE%" "%SCRIPT_DIR%main.py"

if errorlevel 1 (
    echo.
    echo An error occurred.
    pause
)

:end
