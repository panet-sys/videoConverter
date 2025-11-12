@echo off
:: Simple Portable Setup - ASCII only to avoid encoding issues

set "SCRIPT_DIR=%~dp0"
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHON_VERSION=3.11.9"
set "PYTHON_ZIP_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
set "PYTHON_ZIP=%SCRIPT_DIR%python-embed.zip"

echo =====================================
echo  Video Converter Portable Setup
echo =====================================

if exist "%PYTHON_EXE%" (
    echo Python embedded version already exists.
    echo Setup completed.
    pause
    exit /b 0
)

echo.
echo Downloading Python %PYTHON_VERSION% embedded version...
echo This may take a few minutes...
echo.

powershell -NoProfile -ExecutionPolicy Bypass -Command "try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PYTHON_ZIP_URL%' -OutFile '%PYTHON_ZIP%' -UseBasicParsing; Write-Host 'Download completed'; } catch { Write-Error $_.Exception.Message; exit 1 }"

if not exist "%PYTHON_ZIP%" (
    echo ERROR: Download failed
    echo Please check your internet connection
    pause
    exit /b 1
)

echo.
echo Extracting Python embedded version...

if not exist "%PYTHON_DIR%" mkdir "%PYTHON_DIR%"

powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Expand-Archive -Path '%PYTHON_ZIP%' -DestinationPath '%PYTHON_DIR%' -Force; Write-Host 'Extraction completed'; } catch { Write-Error $_.Exception.Message; exit 1 }"

del "%PYTHON_ZIP%" 2>nul

if not exist "%PYTHON_EXE%" (
    echo ERROR: Setup failed
    echo Python executable not found
    pause
    exit /b 1
)

echo.
echo Configuring Python environment...
echo import site >> "%PYTHON_DIR%\python311._pth"

echo.
echo =====================================
echo  Setup Completed Successfully!
echo =====================================
echo.
echo You can now run the application using:
echo   launch.bat  (recommended)
echo   run_cui.bat (direct execution)
echo.
pause
