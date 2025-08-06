@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Portable Video Converter - Execution Script

set "SCRIPT_DIR=%~dp0"
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHONW_EXE=%PYTHON_DIR%\pythonw.exe"

:: Check for Python embedded version
if not exist "%PYTHON_EXE%" (
    echo Python embedded version not found.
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

:: Check if pythonw.exe exists (for GUI mode)
if exist "%PYTHONW_EXE%" (
    set "PYTHON_EXEC=%PYTHONW_EXE%"
    set "GUI_MODE=1"
) else (
    set "PYTHON_EXEC=%PYTHON_EXE%"
    set "GUI_MODE=0"
)

:: Set Python path to environment variables
set "PATH=%PYTHON_DIR%;%PYTHON_DIR%\Scripts;%PATH%"
set "PYTHONPATH=%SCRIPT_DIR%src;%PYTHONPATH%"

:: Set GUI mode environment variable
set "GUI_MODE=%GUI_MODE%"

:: Start application
if "%GUI_MODE%"=="1" (
    echo Starting Video Converter in GUI mode...
    start "" "%PYTHON_EXEC%" "%SCRIPT_DIR%main.py"
) else (
    echo Starting Video Converter...
    "%PYTHON_EXEC%" "%SCRIPT_DIR%main.py"
    
    if errorlevel 1 (
        echo.
        echo An error occurred.
        pause
    )
)
