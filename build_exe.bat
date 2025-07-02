@echo off
chcp 65001 >nul
:: Video Converter - EXE Build Script

echo =====================================
echo   Building Portable EXE Version
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: Check if PyInstaller is available
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    if errorlevel 1 (
        echo Failed to install PyInstaller.
        pause
        exit /b 1
    )
)

:: Clean previous build
if exist "dist" (
    echo Cleaning previous build...
    rmdir /s /q "dist"
)
if exist "build" (
    rmdir /s /q "build"
)

:: Build executable
echo Building executable...
echo This may take several minutes...
python -m PyInstaller build_exe.spec --clean

if errorlevel 1 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

:: Check if build was successful
if exist "dist\VideoConverter.exe" (
    echo.
    echo =====================================
    echo   Build Successful!
    echo =====================================
    echo.
    echo Executable created: dist\VideoConverter.exe
    echo.
    echo You can now distribute the 'dist' folder
    echo as a portable application.
    echo.
    
    :: Create a launcher for the exe
    echo @echo off > dist\launch_exe.bat
    echo :: Video Converter EXE Launcher >> dist\launch_exe.bat
    echo start "" "%%~dp0VideoConverter.exe" >> dist\launch_exe.bat
    
    echo Launcher created: dist\launch_exe.bat
    echo.
    
) else (
    echo.
    echo Build completed but executable not found.
    echo Please check the build output for errors.
)

pause
