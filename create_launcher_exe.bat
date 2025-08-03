@echo off
chcp 65001 >nul

set "PORTABLE_DIR=dist\VideoConverter_Portable"

:: 呼び出し元の確認（引数で制御）
if "%1"=="auto" (
    set "AUTO_MODE=1"
) else (
    set "AUTO_MODE=0"
    echo =====================================
    echo   Creating Launcher EXE Only
    echo =====================================
    echo.
)

if not exist "%PORTABLE_DIR%" (
    echo Error: Portable directory not found. Run build_portable.bat first.
    if "%AUTO_MODE%"=="0" pause
    exit /b 1
)

echo Checking PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo FAILED: Could not install PyInstaller
        if "%AUTO_MODE%"=="0" pause
        exit /b 1
    )
    echo PyInstaller installed successfully.
)

echo Building launcher executable...
python -m PyInstaller launcher.spec --clean --distpath "%PORTABLE_DIR%" --workpath build_launcher

if exist "%PORTABLE_DIR%\VideoConverter.exe" (
    echo SUCCESS: VideoConverter.exe created
    if "%AUTO_MODE%"=="0" (
        echo File location: %PORTABLE_DIR%\VideoConverter.exe
        dir "%PORTABLE_DIR%\VideoConverter.exe"
    )
) else (
    echo FAILED: VideoConverter.exe was not created
    echo Checking for issues...
    if exist "build_launcher" (
        echo Build directory found, checking contents...
        dir build_launcher
    ) else (
        echo Build directory not found - PyInstaller may have failed
    )
    echo.
    echo Users can still use launch.bat or launch_nogui.bat to start the application.
)

if exist "build_launcher" (
    rmdir /s /q "build_launcher" >nul 2>&1
)

if "%AUTO_MODE%"=="0" (
    echo.
    pause
)