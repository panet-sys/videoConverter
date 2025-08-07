@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Video Converter - One-Click Launcher
:: Double-click this file to start

echo =====================================
echo     Video Converter - Starting...
echo =====================================
echo.
echo Choose launch mode:
echo [1] GUI Mode (No Console Window) - Recommended
echo [2] Console Mode (With Debug Output)
echo [3] Auto Setup and Launch GUI
echo.
set /p mode="Select mode (1-3): "

set "SCRIPT_DIR=%~dp0"

if "%mode%"=="1" goto :gui_mode
if "%mode%"=="2" goto :console_mode
if "%mode%"=="3" goto :auto_setup
goto :gui_mode

:gui_mode
echo Starting GUI mode...
call "%SCRIPT_DIR%run_gui.bat"
goto :end

:console_mode
echo Starting console mode...
call "%SCRIPT_DIR%run_cui.bat"
goto :end

:auto_setup
echo Auto setup mode...
if exist "%SCRIPT_DIR%dist\VideoConverter\python-portable\python.exe" (
    echo Portable version found in dist. Starting GUI mode...
    call "%SCRIPT_DIR%run_gui.bat"
) else if exist "%SCRIPT_DIR%python-portable\python.exe" (
    echo Portable version found. Starting GUI mode...
    call "%SCRIPT_DIR%run_gui.bat"
) else (
    echo Setting up portable version...
    call "%SCRIPT_DIR%setup_portable.bat"
    if not errorlevel 1 (
        echo Setup complete! Starting GUI mode...
        call "%SCRIPT_DIR%run_gui.bat"
    ) else (
        echo Setup failed. Trying system Python...
        python "%SCRIPT_DIR%main.py" --gui
    )
)
goto :end

:end
echo.
echo Application closed.
pause