@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Portable Video Converter - GUI Mode Launcher (No Console Window)

set "SCRIPT_DIR=%~dp0"

:: Try dist\VideoConverter with embedded Python first (build_portable.bat with embedded Python)
if exist "%SCRIPT_DIR%dist\VideoConverter\python-portable\python.exe" (
    echo Starting from dist\VideoConverter with embedded Python...
    cd /d "%SCRIPT_DIR%dist\VideoConverter"
    set "GUI_MODE=1"
    if exist "python-portable\pythonw.exe" (
        start "" "python-portable\pythonw.exe" "main.pyw"
    ) else (
        start "" "python-portable\python.exe" "main.py" --gui
    )
    goto :end
)

:: Try dist\VideoConverter with venv (build_portable.bat fallback)
if exist "%SCRIPT_DIR%dist\VideoConverter\venv\Scripts\pythonw.exe" (
    echo Starting from dist\VideoConverter with venv...
    cd /d "%SCRIPT_DIR%dist\VideoConverter"
    set "GUI_MODE=1"
    start "" "venv\Scripts\pythonw.exe" "main.pyw"
    goto :end
)

:: Try current directory with embedded Python
if exist "%SCRIPT_DIR%python-portable\python.exe" (
    echo Starting from current directory with embedded Python...
    set "GUI_MODE=1"
    set "PATH=%SCRIPT_DIR%python-portable;%PATH%"
    set "PYTHONPATH=%SCRIPT_DIR%src;%PYTHONPATH%"
    if exist "%SCRIPT_DIR%python-portable\pythonw.exe" (
        start "" "%SCRIPT_DIR%python-portable\pythonw.exe" "%SCRIPT_DIR%main.pyw"
    ) else (
        start "" "%SCRIPT_DIR%python-portable\python.exe" "%SCRIPT_DIR%main.py" --gui
    )
    goto :end
)

:: Try current directory with venv (direct build_portable.bat)
if exist "%SCRIPT_DIR%venv\Scripts\pythonw.exe" (
    echo Starting from current directory with venv...
    set "GUI_MODE=1"
    start "" "%SCRIPT_DIR%venv\Scripts\pythonw.exe" "%SCRIPT_DIR%main.pyw"
    goto :end
)

:: Try python-portable (embedded version)
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHONW_EXE=%PYTHON_DIR%\pythonw.exe"

if not exist "%PYTHON_EXE%" (
    echo Python environment not found.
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
    set "GUI_MODE=1"
    start "" "%PYTHONW_EXE%" "%SCRIPT_DIR%main.py"
) else if exist "%SCRIPT_DIR%main.pyw" (
    :: Use .pyw file (Windows GUI mode)
    start "" "%SCRIPT_DIR%main.pyw"
) else (
    :: Fallback: use python.exe with GUI flag
    set "GUI_MODE=1"
    start "" "%PYTHON_EXE%" "%SCRIPT_DIR%main.py" --gui
)

:end
