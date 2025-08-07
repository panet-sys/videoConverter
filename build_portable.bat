@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1

echo =====================================
echo   Building Portable Python Environment
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

if exist "dist" (
    echo Cleaning previous build...
    rmdir /s /q "dist"
)

set "PORTABLE_DIR=dist\VideoConverter"
set "PYTHON_DIR=%PORTABLE_DIR%\python"
set "VENV_DIR=%PORTABLE_DIR%\venv"

echo Creating portable directory structure...
mkdir "%PORTABLE_DIR%"
mkdir "%PORTABLE_DIR%\config"
mkdir "%PORTABLE_DIR%\input"
mkdir "%PORTABLE_DIR%\output"

python --version >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python first.
    pause
    exit /b 1
)

echo Python version:
python --version

echo Downloading and setting up embedded Python...
set "PYTHON_VERSION=3.11.9"
set "PYTHON_ZIP_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
set "PYTHON_ZIP=%PORTABLE_DIR%\python-embed.zip"

echo DEBUG: PORTABLE_DIR=%PORTABLE_DIR%
echo DEBUG: PYTHON_ZIP=%PYTHON_ZIP%

echo # Download embedded Python > "%TEMP%\download_python.ps1"
echo try { >> "%TEMP%\download_python.ps1"
echo     [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 >> "%TEMP%\download_python.ps1"
echo     Invoke-WebRequest -Uri '%PYTHON_ZIP_URL%' -OutFile '%PYTHON_ZIP%' -UseBasicParsing >> "%TEMP%\download_python.ps1"
echo     Write-Host 'Download completed' >> "%TEMP%\download_python.ps1"
echo } catch { >> "%TEMP%\download_python.ps1"
echo     Write-Error $_.Exception.Message >> "%TEMP%\download_python.ps1"
echo     exit 1 >> "%TEMP%\download_python.ps1"
echo } >> "%TEMP%\download_python.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\download_python.ps1"
del "%TEMP%\download_python.ps1" 2>nul

if not exist "%PYTHON_ZIP%" (
    echo ERROR: Failed to download embedded Python
    echo Falling back to venv creation...
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"

    if not exist "%VENV_DIR%\Scripts\python.exe" (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
    
    echo Installing required packages...
    call "%VENV_DIR%\Scripts\activate.bat"
    python -m pip install --upgrade pip
    if exist "requirements.txt" (
        pip install -r requirements.txt
    ) else (
        echo No additional packages needed - using built-in modules only.
    )
) else (
    echo Extracting embedded Python...
    set "PYTHON_EMBED_DIR=%PORTABLE_DIR%\python-portable"
    echo DEBUG: PYTHON_EMBED_DIR=%PYTHON_EMBED_DIR%
    mkdir "%PYTHON_EMBED_DIR%"
    
    echo # Extract embedded Python > "%TEMP%\extract_python.ps1"
    echo try { >> "%TEMP%\extract_python.ps1"
    echo     Expand-Archive -Path '%PYTHON_ZIP%' -DestinationPath '%PYTHON_EMBED_DIR%' -Force >> "%TEMP%\extract_python.ps1"
    echo     Write-Host 'Extraction completed' >> "%TEMP%\extract_python.ps1"
    echo } catch { >> "%TEMP%\extract_python.ps1"
    echo     Write-Error $_.Exception.Message >> "%TEMP%\extract_python.ps1"
    echo     exit 1 >> "%TEMP%\extract_python.ps1"
    echo } >> "%TEMP%\extract_python.ps1"
    powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\extract_python.ps1"
    del "%TEMP%\extract_python.ps1" 2>nul
    
    del "%PYTHON_ZIP%"
    
    echo Configuring embedded Python environment...
    echo import site >> "%PYTHON_EMBED_DIR%\python311._pth"
    
    if not exist "%PYTHON_EMBED_DIR%\python.exe" (
        echo ERROR: Embedded Python setup failed, falling back to venv
        echo Creating virtual environment...
        python -m venv "%VENV_DIR%"
        call "%VENV_DIR%\Scripts\activate.bat"
        python -m pip install --upgrade pip
        if exist "requirements.txt" (
            pip install -r requirements.txt
        ) else (
            echo No additional packages needed - using built-in modules only.
        )
    ) else (
        echo Embedded Python setup completed successfully!
        echo No additional packages needed - using built-in modules only.
    )
)

echo Copying application files...
xcopy /s /e /y "src" "%PORTABLE_DIR%\src\"
copy /y "main.py" "%PORTABLE_DIR%\"
copy /y "main.pyw" "%PORTABLE_DIR%\"

xcopy /s /e /y "config" "%PORTABLE_DIR%\config\"

if exist "tools" (
    echo Copying tools...
    xcopy /s /e /y "tools" "%PORTABLE_DIR%\tools\"
)

echo Creating launcher scripts...

if exist "%PORTABLE_DIR%\python-portable\python.exe" (
    echo Creating launchers for embedded Python...
    echo @echo off > "%PORTABLE_DIR%\launch.bat"
    echo chcp 65001 ^>%%TEMP%%\video_converter_temp_%%RANDOM%%.tmp 2^>^&1 >> "%PORTABLE_DIR%\launch.bat"
    echo. >> "%PORTABLE_DIR%\launch.bat"
    echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\launch.bat"
    echo set "PATH=%%~dp0python-portable;%%PATH%%" >> "%PORTABLE_DIR%\launch.bat"
    echo set "PYTHONPATH=%%~dp0src;%%PYTHONPATH%%" >> "%PORTABLE_DIR%\launch.bat"
    echo python-portable\python.exe main.py >> "%PORTABLE_DIR%\launch.bat"
    echo pause >> "%PORTABLE_DIR%\launch.bat"

    echo @echo off > "%PORTABLE_DIR%\launch_nogui.bat"
    echo chcp 65001 ^>%%TEMP%%\video_converter_temp_%%RANDOM%%.tmp 2^>^&1 >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo. >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo set "PATH=%%~dp0python-portable;%%PATH%%" >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo set "PYTHONPATH=%%~dp0src;%%PYTHONPATH%%" >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo if exist python-portable\pythonw.exe ^( >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo     start "" python-portable\pythonw.exe main.pyw >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo ^) else ^( >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo     start "" python-portable\python.exe main.py --gui >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo ^) >> "%PORTABLE_DIR%\launch_nogui.bat"
) else (
    echo Creating launchers for venv...
    echo @echo off > "%PORTABLE_DIR%\launch.bat"
    echo chcp 65001 ^>%%TEMP%%\video_converter_temp_%%RANDOM%%.tmp 2^>^&1 >> "%PORTABLE_DIR%\launch.bat"
    echo. >> "%PORTABLE_DIR%\launch.bat"
    echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\launch.bat"
    echo call venv\Scripts\activate.bat >> "%PORTABLE_DIR%\launch.bat"
    echo python main.py >> "%PORTABLE_DIR%\launch.bat"
    echo pause >> "%PORTABLE_DIR%\launch.bat"

    echo @echo off > "%PORTABLE_DIR%\launch_nogui.bat"
    echo chcp 65001 ^>%%TEMP%%\video_converter_temp_%%RANDOM%%.tmp 2^>^&1 >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo. >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo call venv\Scripts\activate.bat >> "%PORTABLE_DIR%\launch_nogui.bat"
    echo start "" pythonw main.pyw >> "%PORTABLE_DIR%\launch_nogui.bat"
)

echo @echo off > "%PORTABLE_DIR%\setup.bat"
echo chcp 65001 ^>%%TEMP%%\video_converter_temp_%%RANDOM%%.tmp 2^>^&1 >> "%PORTABLE_DIR%\setup.bat"
echo. >> "%PORTABLE_DIR%\setup.bat"
echo echo ===================================== >> "%PORTABLE_DIR%\setup.bat"
echo echo   Video Converter Portable Setup >> "%PORTABLE_DIR%\setup.bat"
echo echo ===================================== >> "%PORTABLE_DIR%\setup.bat"
echo echo. >> "%PORTABLE_DIR%\setup.bat"
echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\setup.bat"
echo. >> "%PORTABLE_DIR%\setup.bat"
echo echo Checking virtual environment... >> "%PORTABLE_DIR%\setup.bat"
echo if not exist "venv\Scripts\python.exe" ^( >> "%PORTABLE_DIR%\setup.bat"
echo     echo Error: Virtual environment not found. >> "%PORTABLE_DIR%\setup.bat"
echo     echo Please run build_portable.bat to create the environment. >> "%PORTABLE_DIR%\setup.bat"
echo     pause >> "%PORTABLE_DIR%\setup.bat"
echo     exit /b 1 >> "%PORTABLE_DIR%\setup.bat"
echo ^) >> "%PORTABLE_DIR%\setup.bat"
echo. >> "%PORTABLE_DIR%\setup.bat"
echo echo Setup completed successfully! >> "%PORTABLE_DIR%\setup.bat"
echo echo You can now run launch.bat to start the application. >> "%PORTABLE_DIR%\setup.bat"
echo pause >> "%PORTABLE_DIR%\setup.bat"

echo Creating README...
echo Video Converter Portable > "%PORTABLE_DIR%\README.txt"
echo ========================= >> "%PORTABLE_DIR%\README.txt"
echo. >> "%PORTABLE_DIR%\README.txt"
echo This is a portable version of Video Converter. >> "%PORTABLE_DIR%\README.txt"
echo No installation required - everything is included! >> "%PORTABLE_DIR%\README.txt"
echo. >> "%PORTABLE_DIR%\README.txt"
echo HOW TO START: >> "%PORTABLE_DIR%\README.txt"
echo 1. Double-click VideoConverter.exe ^(if available^) >> "%PORTABLE_DIR%\README.txt"
echo 2. Or double-click VideoConverter_Simple.bat >> "%PORTABLE_DIR%\README.txt"
echo 3. Or use launch.bat / launch_nogui.bat >> "%PORTABLE_DIR%\README.txt"
echo. >> "%PORTABLE_DIR%\README.txt"
echo Launcher Files: >> "%PORTABLE_DIR%\README.txt"
echo - VideoConverter.exe: PyInstaller EXE ^(preferred, if available^) >> "%PORTABLE_DIR%\README.txt"
echo - VideoConverter_Simple.bat: Simple batch launcher ^(always works^) >> "%PORTABLE_DIR%\README.txt"
echo - launch.bat: Alternative launcher with console window >> "%PORTABLE_DIR%\README.txt"
echo - launch_nogui.bat: Alternative launcher without console >> "%PORTABLE_DIR%\README.txt"
echo - simple_launcher.py: Python-based simple launcher >> "%PORTABLE_DIR%\README.txt"
echo - setup.bat: Check and verify the setup >> "%PORTABLE_DIR%\README.txt"
echo. >> "%PORTABLE_DIR%\README.txt"
echo Folders: >> "%PORTABLE_DIR%\README.txt"
echo - venv/: Python virtual environment >> "%PORTABLE_DIR%\README.txt"
echo - src/: Application source code >> "%PORTABLE_DIR%\README.txt"
echo - tools/: FFmpeg and other tools >> "%PORTABLE_DIR%\README.txt"
echo - config/: Configuration files >> "%PORTABLE_DIR%\README.txt"
echo - input/: Default input folder >> "%PORTABLE_DIR%\README.txt"
echo - output/: Default output folder >> "%PORTABLE_DIR%\README.txt"

echo.
echo Creating EXE launcher for easy user access...
echo If the standard build fails, we'll try alternative methods...
call create_launcher_exe.bat auto
if not exist "%PORTABLE_DIR%\VideoConverter.exe" (
    echo.
    echo Standard onefile build failed, trying onedir build...
    call create_launcher_exe_onedir.bat auto
)

echo.
echo Creating simple launcher alternatives...
call create_simple_exe.bat auto >nul

echo EXE creation process completed.

deactivate

echo.
echo =====================================
echo   Build Completed Successfully!
echo =====================================
echo.
echo Portable application created in: %PORTABLE_DIR%
echo.
echo For End Users:
echo - Double-click VideoConverter.exe to start ^(Recommended^)
echo.
echo For Advanced Users:
echo - launch.bat: Start with console window
echo - launch_nogui.bat: Start without console window
echo - setup.bat: Verify environment setup
echo.
echo The entire folder can be copied to any Windows computer
echo and will run without requiring Python installation.
echo.

echo Cleaning up temporary files...
if exist "%PORTABLE_DIR%\nul" (
    del /q "%PORTABLE_DIR%\nul" >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
    echo Removed nul file created by cross-platform execution
)

pause