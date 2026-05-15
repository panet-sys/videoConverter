@echo off
:: =============================================
::  Video Converter - Launch (Windows)
::  Double-click this file to start
:: =============================================

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "PYTHONW_EXE=%VENV_DIR%\Scripts\pythonw.exe"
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

set "GUI_MODE=1"

if exist "%PYTHONW_EXE%" (
    start "" "%PYTHONW_EXE%" "%SCRIPT_DIR%main.py"
) else (
    start "" "%PYTHON_EXE%" "%SCRIPT_DIR%main.py" --gui
)
