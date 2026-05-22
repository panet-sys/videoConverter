@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

REM =====================================
REM  VideoConverter 安定版ビルドスクリプト
REM  tkinterdnd2対応 PyInstaller版
REM =====================================

echo.
echo =====================================
echo   VideoConverter Build System
echo   Stable EXE Build with tkinterdnd2
echo =====================================
echo.

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM ===== 環境チェック =====
echo [1/7] Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.7 or later.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python:
python --version

REM ===== 依存関係チェック =====
echo.
echo [2/7] Checking dependencies...

REM PyInstallerのチェック
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] PyInstaller not found. Installing...
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] Failed to install PyInstaller
        echo Try manually: python -m pip install pyinstaller
        pause
        exit /b 1
    )
    echo [OK] PyInstaller installed successfully
) else (
    echo [OK] PyInstaller already installed
)

REM tkinterdnd2のチェック
python -c "import tkinterdnd2" >nul 2>&1
if errorlevel 1 (
    echo [INSTALL] tkinterdnd2 not found. Installing...
    python -m pip install tkinterdnd2
    if errorlevel 1 (
        echo [ERROR] Failed to install tkinterdnd2
        echo Try manually: python -m pip install tkinterdnd2
        pause
        exit /b 1
    )
    echo [OK] tkinterdnd2 installed successfully
) else (
    echo [OK] tkinterdnd2 already installed
)

REM ===== 必須ファイルチェック =====
echo.
echo [3/7] Checking required files...

set "missing_files=0"

if not exist "main.py" (
    echo [ERROR] main.py not found
    set "missing_files=1"
) else (
    echo [OK] main.py found
)

if not exist "config\presets.json" (
    echo [ERROR] config\presets.json not found
    set "missing_files=1"
) else (
    echo [OK] config\presets.json found
)

if not exist "config\settings.json" (
    echo [WARN] config\settings.json not found - will use defaults
) else (
    echo [OK] config\settings.json found
)

if not exist "videoconverter.spec" (
    echo [ERROR] videoconverter.spec not found
    echo Please ensure the spec file exists in the project root
    set "missing_files=1"
) else (
    echo [OK] videoconverter.spec found
)

if "%missing_files%"=="1" (
    echo.
    echo [ERROR] Required files are missing. Cannot proceed with build.
    pause
    exit /b 1
)

REM ===== FFmpegチェック（警告のみ） =====
if not exist "tools\ffmpeg\bin\ffmpeg.exe" (
    echo [WARN] FFmpeg not found at tools\ffmpeg\bin\ffmpeg.exe
    echo        The built EXE will attempt to download FFmpeg on first run
) else (
    echo [OK] FFmpeg binary found
)

if not exist "tools\ffmpeg\bin\ffprobe.exe" (
    echo [WARN] FFprobe not found at tools\ffmpeg\bin\ffprobe.exe
) else (
    echo [OK] FFprobe binary found
)

REM ===== クリーンアップ =====
echo.
echo [4/7] Cleaning previous build artifacts...

if exist "dist" (
    echo Removing dist folder...
    rmdir /s /q "dist" >nul 2>&1
)

if exist "build" (
    echo Removing build folder...
    rmdir /s /q "build" >nul 2>&1
)

echo [OK] Cleanup completed

REM ===== ビルド実行 =====
echo.
echo [5/7] Building EXE with PyInstaller...
echo This may take 3-5 minutes. Please wait...
echo.

python -m PyInstaller videoconverter.spec

if errorlevel 1 (
    echo.
    echo =====================================
    echo   BUILD FAILED
    echo =====================================
    echo.
    echo Possible causes:
    echo 1. PyInstaller installation issue
    echo    Fix: python -m pip install --upgrade pyinstaller
    echo.
    echo 2. tkinterdnd2 not properly installed
    echo    Fix: python -m pip install --force-reinstall tkinterdnd2
    echo.
    echo 3. Spec file configuration issue
    echo    Check: videoconverter.spec
    echo.
    echo 4. Antivirus blocking the build
    echo    Try: Temporarily disable antivirus
    echo.
    pause
    exit /b 1
)

REM ===== ビルド結果確認 =====
echo.
echo [6/7] Verifying build output...

if not exist "dist\VideoConverter.exe" (
    echo [ERROR] VideoConverter.exe was not created
    echo Check the PyInstaller log above for errors
    pause
    exit /b 1
)

echo [OK] VideoConverter.exe created successfully

REM ファイルサイズ表示
for %%F in ("dist\VideoConverter.exe") do (
    set /a size_mb=%%~zF/1024/1024
    echo [INFO] EXE size: !size_mb! MB
)

REM ===== 配布用ファイルのコピー =====
echo.
echo [7/7] Preparing distribution files...

REM configフォルダのコピー
echo Copying config directory...
if exist "config" (
    xcopy /s /e /y /i "config" "dist\config\" >nul 2>&1
    if exist "dist\config\presets.json" (
        echo [OK] config\presets.json copied
    )
    if exist "dist\config\settings.json" (
        echo [OK] config\settings.json copied
    )
) else (
    echo [WARN] config directory not found
)

REM logsフォルダ削除（含めない）
if exist "dist\config\logs" (
    rmdir /s /q "dist\config\logs" >nul 2>&1
)

REM ライセンスファイルのコピー
if exist "LICENSE_FFMPEG.txt" (
    copy /y "LICENSE_FFMPEG.txt" "dist\" >nul 2>&1
    echo [OK] LICENSE_FFMPEG.txt copied
)

REM README作成
echo Creating README.txt...
(
echo VideoConverter - Portable EXE Version
echo ======================================
echo.
echo 使い方:
echo 1. VideoConverter.exe をダブルクリックして起動
echo 2. 動画ファイルをドラッグ＆ドロップ
echo 3. プリセットを選択して変換開始
echo.
echo 必要要件:
echo - Windows 7 以降
echo - Python インストール不要
echo - インターネット接続（FFmpeg自動ダウンロード時のみ）
echo.
echo フォルダ構成:
echo - VideoConverter.exe    メインアプリケーション
echo - config\               設定ファイル
echo   - presets.json        デフォルトプリセット
echo   - settings.json       アプリケーション設定
echo   - user-presets.json   ユーザーカスタムプリセット（自動作成）
echo   - logs\               ログファイル（自動作成）
echo.
echo FFmpegについて:
echo - 初回起動時に自動ダウンロードされます
echo - または tools\ffmpeg\bin\ に手動配置できます
echo.
echo ライセンス:
echo - このアプリケーション: MIT License
echo - FFmpeg: LGPL v2.1 ^(LICENSE_FFMPEG.txt参照^)
echo.
echo トラブルシューティング:
echo - エラーが発生した場合は config\logs\ のログを確認
echo - FFmpegが見つからない場合は再起動してみる
echo - それでも問題が解決しない場合は開発者に連絡
) > "dist\README.txt"

echo [OK] README.txt created

REM ===== ビルド完了 =====
echo.
echo =====================================
echo   BUILD COMPLETED SUCCESSFULLY!
echo =====================================
echo.
echo 配布ファイル: dist\VideoConverter.exe
echo.
echo 配布物一覧:
echo - VideoConverter.exe     [必須] メインアプリケーション
echo - config\                [必須] 設定ファイル
echo - README.txt             [推奨] 使用方法
echo - LICENSE_FFMPEG.txt     [推奨] ライセンス情報
echo.
echo 注意事項:
echo - VideoConverter.exe と config フォルダは同じ場所に配置してください
echo - FFmpegバイナリは初回実行時に自動ダウンロードされます
echo - または tools\ffmpeg\bin\ に手動で配置することも可能です
echo.

REM ===== 起動テスト（オプション） =====
set /p test_run="ビルドしたEXEをテスト起動しますか? [Y/N]: "
if /i "%test_run%"=="Y" (
    echo.
    echo Starting VideoConverter.exe...
    start "" "dist\VideoConverter.exe"
    echo.
    echo テスト起動しました。
    echo 正常に動作することを確認してください。
)

echo.
pause
