@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
:: Portable Video Converter - Initial Setup Script
:: This script automatically downloads and configures Python embedded version

echo =====================================
echo  Video Converter - Portable Setup
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
set "PYTHON_DIR=%SCRIPT_DIR%python-portable"
set "PYTHON_EXE=%PYTHON_DIR%\python.exe"
set "PYTHON_VERSION=3.11.9"
set "PYTHON_ZIP_URL=https://www.python.org/ftp/python/%PYTHON_VERSION%/python-%PYTHON_VERSION%-embed-amd64.zip"
set "PYTHON_ZIP=%SCRIPT_DIR%python-embed.zip"
set "GET_PIP_URL=https://bootstrap.pypa.io/get-pip.py"
set "GET_PIP_FILE=%SCRIPT_DIR%get-pip.py"

:: Check if Python portable version already exists
if exist "%PYTHON_EXE%" (
    echo Python embedded version is already installed.
    goto :check_dependencies
)

echo Downloading Python embedded version...
echo URL: %PYTHON_ZIP_URL%

:: Download Python embedded version using PowerShell
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PYTHON_ZIP_URL%' -OutFile '%PYTHON_ZIP%'}"

if not exist "%PYTHON_ZIP%" (
    echo Error: Failed to download Python embedded version.
    echo Please download manually: %PYTHON_ZIP_URL%
    pause
    exit /b 1
)

echo Extracting Python embedded version...
if not exist "%PYTHON_DIR%" mkdir "%PYTHON_DIR%"

:: Extract ZIP file using PowerShell
powershell -Command "Expand-Archive -Path '%PYTHON_ZIP%' -DestinationPath '%PYTHON_DIR%' -Force"

:: Delete ZIP file
del "%PYTHON_ZIP%"

if not exist "%PYTHON_EXE%" (
    echo Error: Failed to extract Python embedded version.
    pause
    exit /b 1
)

echo Python embedded version setup completed!

:: Configure pth file to enable library paths
echo import site >> "%PYTHON_DIR%\python%PYTHON_VERSION:~0,4%._pth"

:: get-pip.pyをダウンロード
echo Downloading pip...
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%GET_PIP_URL%' -OutFile '%GET_PIP_FILE%'}"

if exist "%GET_PIP_FILE%" (
    echo Installing pip...
    "%PYTHON_EXE%" "%GET_PIP_FILE%" --no-warn-script-location
    del "%GET_PIP_FILE%"
)

:check_dependencies
echo.
echo Checking dependencies...

:: Install required libraries (currently none needed as we only use standard library)
echo All dependencies are satisfied.

echo.
echo =====================================
echo  Setup Complete!
echo =====================================
echo.
echo To start the tool, run run_cui.bat
echo.
pause
