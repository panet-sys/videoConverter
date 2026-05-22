@echo off
:: =============================================
::  Video Converter - Debug Launch (Windows)
::  Use this to check error logs
:: =============================================

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "PYTHON_EXE=%VENV_DIR%\Scripts\python.exe"

if not exist "%PYTHON_EXE%" (
    echo =============================================
    echo   Setup required
    echo =============================================
    echo.
    echo Please run install_win.bat first.
    echo.
    pause
    exit /b 1
)

echo =============================================
echo   Video Converter - Debug Mode
echo =============================================
echo.

"%PYTHON_EXE%" "%SCRIPT_DIR%main.py"

echo.
if errorlevel 1 (
    echo An error occurred. Check the log above.
) else (
    echo Application closed.
)
echo.
pause
