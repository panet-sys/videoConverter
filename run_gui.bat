@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Portable Video Converter - GUI Mode Launcher (No Console Window)

set "SCRIPT_DIR=%~dp0"
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHONW_EXE=%PYTHON_DIR%\pythonw.exe"

:: Check for Python embedded version
if not exist "%PYTHON_EXE%" (
    echo Python embedded version not found.
    echo Running initial setup...
    call "%SCRIPT_DIR%setup_portable.bat"
    if errorlevel 1 exit /b 1
)

:: Set Python path to environment variables
set "PATH=%PYTHON_DIR%;%PYTHON_DIR%\Scripts;%PATH%"
set "PYTHONPATH=%SCRIPT_DIR%src;%PYTHONPATH%"

:: Launch application without console window
if exist "%PYTHONW_EXE%" (
    :: Use pythonw.exe for GUI mode (no console)
    start "" "%PYTHONW_EXE%" "%SCRIPT_DIR%main.py"
) else if exist "%SCRIPT_DIR%main.pyw" (
    :: Use .pyw file (Windows GUI mode)
    start "" "%SCRIPT_DIR%main.pyw"
) else (
    :: Fallback: use python.exe with GUI flag
    set "GUI_MODE=1"
    start "" "%PYTHON_EXE%" "%SCRIPT_DIR%main.py" --gui
)
