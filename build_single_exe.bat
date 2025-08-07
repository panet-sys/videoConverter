@echo off
chcp 65001 >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1

echo =====================================
echo   Building Single EXE Version
echo   with Embedded FFmpeg
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: クリーンアップ
if exist "dist" (
    echo Cleaning previous build...
    rmdir /s /q "dist" 2>nul
)

if exist "build" (
    echo Cleaning build cache...
    rmdir /s /q "build" 2>nul
)

:: Python環境の確認
python --version >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python first.
    pause
    exit /b 1
)

:: PyInstallerの確認・インストール
echo Checking PyInstaller...
python -c "import PyInstaller" >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        echo Please run: python -m pip install pyinstaller
        pause
        exit /b 1
    )
    echo PyInstaller installation completed.
) else (
    echo PyInstaller is already installed.
)

:: PyInstallerのパスを確認
where pyinstaller >"%TEMP%\video_converter_temp_%RANDOM%.tmp" 2>&1
if errorlevel 1 (
    echo PyInstaller command not found in PATH. Trying python -m PyInstaller...
    set "PYINSTALLER_CMD=python -m PyInstaller"
) else (
    echo PyInstaller command found in PATH.
    set "PYINSTALLER_CMD=pyinstaller"
)

:: 必要ファイルの確認
echo Checking required files...

if not exist "config\presets.json" (
    echo ERROR: presets.json not found at config\presets.json
    echo This file is required for the application to work properly
    pause
    exit /b 1
) else (
    echo ✓ presets.json found
)

if not exist "config\settings.json" (
    echo WARNING: settings.json not found at config\settings.json
    echo Default settings will be used
) else (
    echo ✓ settings.json found
)

if not exist "tools\ffmpeg\bin\ffmpeg.exe" (
    echo WARNING: FFmpeg not found at tools\ffmpeg\bin\ffmpeg.exe
    echo The built EXE will use download-on-demand FFmpeg
) else (
    echo ✓ ffmpeg.exe found
)

if not exist "tools\ffmpeg\bin\ffprobe.exe" (
    echo WARNING: FFprobe not found at tools\ffmpeg\bin\ffprobe.exe
    echo The built EXE will use download-on-demand FFmpeg
) else (
    echo ✓ ffprobe.exe found
)

:: ビルド実行
echo.
echo Building single EXE with embedded FFmpeg...
echo This may take several minutes...
echo.

%PYINSTALLER_CMD% main_app.spec

if errorlevel 1 (
    echo.
    echo ERROR: Build failed
    echo.
    echo Troubleshooting tips:
    echo 1. Install PyInstaller manually: python -m pip install pyinstaller
    echo 2. Make sure all Python dependencies are installed
    echo 3. Check that FFmpeg binaries exist in tools/ffmpeg/bin/
    echo 4. Try running: pip install --upgrade pyinstaller
    echo 5. If PATH issues, try: python -m PyInstaller main_app.spec
    echo 6. Check the build log above for specific errors
    echo.
    pause
    exit /b 1
)

:: ビルド結果の確認
if not exist "dist\VideoConverter.exe" (
    echo ERROR: VideoConverter.exe was not created
    pause
    exit /b 1
)

:: ライセンス情報とconfigフォルダのコピー
echo.
echo Copying additional files...
copy /y "LICENSE_FFMPEG.txt" "dist\" >nul 2>&1

echo Copying config directory...
if exist "config" (
    xcopy /s /e /y "config" "dist\config\" >nul 2>&1
    echo ✓ config directory copied to dist\config\
) else (
    echo WARNING: config directory not found
)

:: README作成
echo Creating README for distribution...
echo Video Converter - Single EXE Version > "dist\README.txt"
echo ====================================== >> "dist\README.txt"
echo. >> "dist\README.txt"
echo HOW TO USE: >> "dist\README.txt"
echo 1. Double-click VideoConverter.exe to start >> "dist\README.txt"
echo 2. The application will run in GUI mode >> "dist\README.txt"
echo 3. FFmpeg will be automatically extracted on first run >> "dist\README.txt"
echo. >> "dist\README.txt"
echo REQUIREMENTS: >> "dist\README.txt"
echo - Windows 7 or later >> "dist\README.txt"
echo - No Python installation required >> "dist\README.txt"
echo - No additional software required >> "dist\README.txt"
echo. >> "dist\README.txt"
echo FOLDERS: >> "dist\README.txt"
echo - config/: Settings and presets (included with EXE) >> "dist\README.txt"
echo   - presets.json: Default conversion presets >> "dist\README.txt"
echo   - settings.json: Application settings >> "dist\README.txt"
echo   - user-presets.json: Your custom presets >> "dist\README.txt"
echo - output/: Default output folder (auto-created on first run) >> "dist\README.txt"
echo - logs/: Log files (auto-created on first run) >> "dist\README.txt"
echo. >> "dist\README.txt"
echo LICENSE: >> "dist\README.txt"
echo This software includes FFmpeg under LGPL v2.1 >> "dist\README.txt"
echo See LICENSE_FFMPEG.txt for details >> "dist\README.txt"

:: ファイルサイズ確認
for %%F in ("dist\VideoConverter.exe") do (
    set /a size=%%~zF/1024/1024
    echo EXE Size: !size! MB
)

echo.
echo =====================================
echo   Build Completed Successfully!
echo =====================================
echo.
echo Single EXE created: dist\VideoConverter.exe
echo.
echo Distribution files:
echo - VideoConverter.exe    [Main Application]
echo - README.txt            [User Instructions]
echo - LICENSE_FFMPEG.txt    [FFmpeg License]
echo - config/               [Settings and Presets]
echo   - presets.json        [Default Presets]
echo   - settings.json       [App Settings]
echo   - user-presets.json   [User Presets]
echo.
echo The entire dist\ folder can be distributed as-is.
echo No installation required - just run VideoConverter.exe
echo.
echo IMPORTANT: Keep the config folder alongside VideoConverter.exe
echo            The EXE will read settings from the config folder
echo.

:: 起動テスト（オプション）
set /p test="Test the built EXE now? [Y/N]: "
if /i "%test%"=="Y" (
    echo Starting VideoConverter.exe...
    start "" "dist\VideoConverter.exe"
)

pause