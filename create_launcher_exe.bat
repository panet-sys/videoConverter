@echo off
chcp 65001 >nul

set "PORTABLE_DIR=dist\VideoConverter"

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
echo Command: python -m PyInstaller launcher.spec --clean --distpath "%PORTABLE_DIR%" --workpath build_launcher

python -m PyInstaller launcher.spec --clean --distpath "%PORTABLE_DIR%" --workpath build_launcher --log-level DEBUG

if exist "%PORTABLE_DIR%\VideoConverter.exe" (
    echo SUCCESS: VideoConverter.exe created
    if "%AUTO_MODE%"=="0" (
        echo File location: %PORTABLE_DIR%\VideoConverter.exe
        dir "%PORTABLE_DIR%\VideoConverter.exe"
    )
) else (
    echo FAILED: VideoConverter.exe was not created
    echo.
    echo Checking for issues...
    echo 1. Build directory contents:
    if exist "build_launcher" (
        dir /s build_launcher
    ) else (
        echo Build directory not found - PyInstaller may have failed completely
    )
    echo.
    echo 2. Dist directory contents:
    if exist "%PORTABLE_DIR%" (
        dir "%PORTABLE_DIR%"
    ) else (
        echo Dist directory not found
    )
    echo.
    echo 3. Checking launcher.py exists:
    if exist "launcher.py" (
        echo launcher.py found
    ) else (
        echo ERROR: launcher.py not found in current directory!
        dir *.py
    )
    echo.
    echo 4. Checking launcher.spec exists:
    if exist "launcher.spec" (
        echo launcher.spec found
    ) else (
        echo ERROR: launcher.spec not found!
        dir *.spec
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