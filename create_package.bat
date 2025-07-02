@echo off
chcp 65001 >nul
:: Create Portable Distribution Package

echo =====================================
echo   Creating Distribution Package
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
set "DIST_DIR=%SCRIPT_DIR%dist"
set "VERSION=1.0.0"
set "PACKAGE_NAME=VideoConverter-v%VERSION%-Portable"

cd /d "%SCRIPT_DIR%"

:: Check if dist folder exists
if not exist "%DIST_DIR%" (
    echo Error: dist folder not found.
    echo Please build the EXE first using build_exe.bat
    pause
    exit /b 1
)

:: Check if VideoConverter.exe exists
if not exist "%DIST_DIR%\VideoConverter.exe" (
    echo Error: VideoConverter.exe not found in dist folder.
    echo Please build the EXE first using build_exe.bat
    pause
    exit /b 1
)

:: Create package directory
if exist "%PACKAGE_NAME%" (
    echo Removing old package directory...
    rmdir /s /q "%PACKAGE_NAME%"
)

echo Creating package directory...
mkdir "%PACKAGE_NAME%"

:: Copy all files from dist
echo Copying files...
xcopy "%DIST_DIR%\*" "%PACKAGE_NAME%\" /E /I /Y >nul

:: Copy additional documentation
copy "README.md" "%PACKAGE_NAME%\README_Original.md" >nul
copy "MANUAL_SETUP.md" "%PACKAGE_NAME%\" >nul

:: Create version info file
echo Video Converter - Portable Edition > "%PACKAGE_NAME%\VERSION.txt"
echo Version: %VERSION% >> "%PACKAGE_NAME%\VERSION.txt"
echo Build Date: %DATE% >> "%PACKAGE_NAME%\VERSION.txt"
echo. >> "%PACKAGE_NAME%\VERSION.txt"
echo This is a portable version that requires no installation. >> "%PACKAGE_NAME%\VERSION.txt"
echo Simply run VideoConverter.exe to start the application. >> "%PACKAGE_NAME%\VERSION.txt"

:: Create zip package
if exist "%PACKAGE_NAME%.zip" (
    echo Removing old zip file...
    del "%PACKAGE_NAME%.zip"
)

echo Creating zip package...
powershell -Command "Compress-Archive -Path '%PACKAGE_NAME%' -DestinationPath '%PACKAGE_NAME%.zip'"

if exist "%PACKAGE_NAME%.zip" (
    echo.
    echo =====================================
    echo   Package Created Successfully!
    echo =====================================
    echo.
    echo Package: %PACKAGE_NAME%.zip
    echo Size: 
    for %%A in ("%PACKAGE_NAME%.zip") do echo   %%~zA bytes
    echo.
    echo Ready for distribution!
    echo.
) else (
    echo.
    echo Error: Failed to create zip package.
)

pause
