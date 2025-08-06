@echo off
chcp 65001 >nul

set "PORTABLE_DIR=dist\VideoConverter"

:: 呼び出し元の確認（引数で制御）
if "%1"=="auto" (
    set "AUTO_MODE=1"
) else (
    set "AUTO_MODE=0"
    echo =====================================
    echo   Creating Launcher EXE (onedir)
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

echo Building launcher executable (onedir format)...
echo Command: python -m PyInstaller launcher_onedir.spec --clean --distpath "%PORTABLE_DIR%_temp" --workpath build_launcher_onedir

python -m PyInstaller launcher_onedir.spec --clean --distpath "%PORTABLE_DIR%_temp" --workpath build_launcher_onedir --log-level INFO

if exist "%PORTABLE_DIR%_temp\VideoConverter\VideoConverter.exe" (
    echo SUCCESS: VideoConverter.exe created (onedir format)
    
    :: onedirの内容をポータブルディレクトリにコピー
    xcopy /s /e /y "%PORTABLE_DIR%_temp\VideoConverter" "%PORTABLE_DIR%\VideoConverterEXE\"
    
    :: メインのEXEへのショートカット的なバッチファイルを作成
    echo @echo off > "%PORTABLE_DIR%\VideoConverter.bat"
    echo cd /d "%%~dp0" >> "%PORTABLE_DIR%\VideoConverter.bat"
    echo start "" "VideoConverterEXE\VideoConverter.exe" >> "%PORTABLE_DIR%\VideoConverter.bat"
    
    echo Created onedir EXE in VideoConverterEXE folder
    echo Created VideoConverter.bat as launcher
    
    if "%AUTO_MODE%"=="0" (
        dir "%PORTABLE_DIR%\VideoConverterEXE\VideoConverter.exe"
    )
    
    :: 一時ディレクトリを削除
    rmdir /s /q "%PORTABLE_DIR%_temp" >nul 2>&1
    
) else (
    echo FAILED: VideoConverter.exe was not created (onedir format)
    echo.
    echo Checking for issues...
    echo 1. Build directory contents:
    if exist "build_launcher_onedir" (
        dir /s build_launcher_onedir
    ) else (
        echo Build directory not found - PyInstaller may have failed completely
    )
    echo.
    echo 2. Temp dist directory contents:
    if exist "%PORTABLE_DIR%_temp" (
        dir "%PORTABLE_DIR%_temp"
    ) else (
        echo Temp dist directory not found
    )
    
    :: クリーンアップ
    if exist "%PORTABLE_DIR%_temp" (
        rmdir /s /q "%PORTABLE_DIR%_temp" >nul 2>&1
    )
)

if exist "build_launcher_onedir" (
    rmdir /s /q "build_launcher_onedir" >nul 2>&1
)

if "%AUTO_MODE%"=="0" (
    echo.
    pause
)