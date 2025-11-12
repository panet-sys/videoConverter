#!/bin/bash
# =====================================
#  VideoConverter 安定版ビルドスクリプト (macOS版)
#  tkinterdnd2対応 PyInstaller版
# =====================================

echo ""
echo "====================================="
echo "  VideoConverter Build System"
echo "  Stable App Bundle with tkinterdnd2"
echo "  for macOS (Intel/Apple Silicon)"
echo "====================================="
echo ""

# スクリプトのディレクトリに移動
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# ===== 環境チェック =====
echo "[1/7] Checking Python environment..."
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 not found. Please install Python 3.7 or later."
    echo "Download: https://www.python.org/downloads/"
    echo "Or use Homebrew: brew install python3"
    exit 1
fi

echo "[OK] Python:"
python3 --version

# ===== 依存関係チェック =====
echo ""
echo "[2/7] Checking dependencies..."

# PyInstallerのチェック
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "[INSTALL] PyInstaller not found. Installing..."
    python3 -m pip install pyinstaller
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install PyInstaller"
        echo "Try manually: python3 -m pip install pyinstaller"
        exit 1
    fi
    echo "[OK] PyInstaller installed successfully"
else
    echo "[OK] PyInstaller already installed"
fi

# tkinterdnd2のチェック
if ! python3 -c "import tkinterdnd2" 2>/dev/null; then
    echo "[INSTALL] tkinterdnd2 not found. Installing..."
    python3 -m pip install tkinterdnd2
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install tkinterdnd2"
        echo "Try manually: python3 -m pip install tkinterdnd2"
        exit 1
    fi
    echo "[OK] tkinterdnd2 installed successfully"
else
    echo "[OK] tkinterdnd2 already installed"
fi

# ===== 必須ファイルチェック =====
echo ""
echo "[3/7] Checking required files..."

missing_files=0

if [ ! -f "main.py" ]; then
    echo "[ERROR] main.py not found"
    missing_files=1
else
    echo "[OK] main.py found"
fi

if [ ! -f "config/presets.json" ]; then
    echo "[ERROR] config/presets.json not found"
    missing_files=1
else
    echo "[OK] config/presets.json found"
fi

if [ ! -f "config/settings.json" ]; then
    echo "[WARN] config/settings.json not found - will use defaults"
else
    echo "[OK] config/settings.json found"
fi

# macOS用のspecファイルをチェック
if [ -f "videoconverter_mac.spec" ]; then
    SPEC_FILE="videoconverter_mac.spec"
    echo "[OK] videoconverter_mac.spec found (using macOS-specific spec)"
elif [ -f "videoconverter.spec" ]; then
    SPEC_FILE="videoconverter.spec"
    echo "[OK] videoconverter.spec found"
else
    echo "[ERROR] No spec file found"
    echo "Please ensure videoconverter.spec or videoconverter_mac.spec exists"
    missing_files=1
fi

if [ $missing_files -eq 1 ]; then
    echo ""
    echo "[ERROR] Required files are missing. Cannot proceed with build."
    exit 1
fi

# ===== FFmpegチェック（警告のみ） =====
if [ ! -f "tools/ffmpeg/bin/ffmpeg" ]; then
    echo "[WARN] FFmpeg not found at tools/ffmpeg/bin/ffmpeg"
    echo "       The built app will attempt to download FFmpeg on first run"
else
    echo "[OK] FFmpeg binary found"
fi

if [ ! -f "tools/ffmpeg/bin/ffprobe" ]; then
    echo "[WARN] FFprobe not found at tools/ffmpeg/bin/ffprobe"
else
    echo "[OK] FFprobe binary found"
fi

# ===== クリーンアップ =====
echo ""
echo "[4/7] Cleaning previous build artifacts..."

if [ -d "dist" ]; then
    echo "Removing dist folder..."
    rm -rf "dist"
fi

if [ -d "build" ]; then
    echo "Removing build folder..."
    rm -rf "build"
fi

echo "[OK] Cleanup completed"

# ===== ビルド実行 =====
echo ""
echo "[5/7] Building App Bundle with PyInstaller..."
echo "This may take 3-5 minutes. Please wait..."
echo ""

python3 -m PyInstaller "$SPEC_FILE"

if [ $? -ne 0 ]; then
    echo ""
    echo "====================================="
    echo "  BUILD FAILED"
    echo "====================================="
    echo ""
    echo "Possible causes:"
    echo "1. PyInstaller installation issue"
    echo "   Fix: python3 -m pip install --upgrade pyinstaller"
    echo ""
    echo "2. tkinterdnd2 not properly installed"
    echo "   Fix: python3 -m pip install --force-reinstall tkinterdnd2"
    echo ""
    echo "3. Spec file configuration issue"
    echo "   Check: $SPEC_FILE"
    echo ""
    echo "4. Missing dependencies"
    echo "   Try: pip3 install -r requirements.txt"
    echo ""
    exit 1
fi

# ===== ビルド結果確認 =====
echo ""
echo "[6/7] Verifying build output..."

if [ -d "dist/VideoConverter.app" ]; then
    echo "[OK] VideoConverter.app created successfully"
    APP_SIZE=$(du -sh "dist/VideoConverter.app" | cut -f1)
    echo "[INFO] App size: $APP_SIZE"
elif [ -f "dist/VideoConverter" ]; then
    echo "[OK] VideoConverter (single file) created successfully"
    APP_SIZE=$(du -sh "dist/VideoConverter" | cut -f1)
    echo "[INFO] Binary size: $APP_SIZE"
else
    echo "[ERROR] VideoConverter was not created"
    echo "Check the PyInstaller log above for errors"
    exit 1
fi

# ===== 配布用ファイルのコピー =====
echo ""
echo "[7/7] Preparing distribution files..."

# Appバンドルが作成された場合
if [ -d "dist/VideoConverter.app" ]; then
    # configフォルダをAppバンドルのResourcesにコピー
    echo "Copying config directory to app bundle..."
    RESOURCES_DIR="dist/VideoConverter.app/Contents/Resources"
    mkdir -p "$RESOURCES_DIR"

    if [ -d "config" ]; then
        cp -r "config" "$RESOURCES_DIR/"
        if [ -f "$RESOURCES_DIR/config/presets.json" ]; then
            echo "[OK] config/presets.json copied"
        fi
        if [ -f "$RESOURCES_DIR/config/settings.json" ]; then
            echo "[OK] config/settings.json copied"
        fi
    else
        echo "[WARN] config directory not found"
    fi

    # logsフォルダ削除（含めない）
    if [ -d "$RESOURCES_DIR/config/logs" ]; then
        rm -rf "$RESOURCES_DIR/config/logs"
    fi

    # ライセンスファイルのコピー
    if [ -f "LICENSE_FFMPEG.txt" ]; then
        cp "LICENSE_FFMPEG.txt" "$RESOURCES_DIR/"
        echo "[OK] LICENSE_FFMPEG.txt copied"
    fi
else
    # 単一ファイルの場合
    echo "Copying config directory..."
    if [ -d "config" ]; then
        cp -r "config" "dist/"
        if [ -f "dist/config/presets.json" ]; then
            echo "[OK] config/presets.json copied"
        fi
        if [ -f "dist/config/settings.json" ]; then
            echo "[OK] config/settings.json copied"
        fi
    else
        echo "[WARN] config directory not found"
    fi

    # logsフォルダ削除（含めない）
    if [ -d "dist/config/logs" ]; then
        rm -rf "dist/config/logs"
    fi

    # ライセンスファイルのコピー
    if [ -f "LICENSE_FFMPEG.txt" ]; then
        cp "LICENSE_FFMPEG.txt" "dist/"
        echo "[OK] LICENSE_FFMPEG.txt copied"
    fi
fi

# README作成
echo "Creating README.txt..."
cat > "dist/README.txt" << 'EOF'
VideoConverter - macOS Version
======================================

使い方:
1. VideoConverter.app をダブルクリックして起動
   （または VideoConverter バイナリを実行）
2. 動画ファイルをドラッグ＆ドロップ
3. プリセットを選択して変換開始

必要要件:
- macOS 10.13 (High Sierra) 以降
- Intel Mac または Apple Silicon Mac (M1/M2/M3)
- Python インストール不要
- インターネット接続（FFmpeg自動ダウンロード時のみ）

対応アーキテクチャ:
- Intel Mac (x86_64)
- Apple Silicon (arm64) - Rosetta 2経由でも動作

フォルダ構成:
- VideoConverter.app     メインアプリケーション
- config/                設定ファイル
  - presets.json         デフォルトプリセット
  - settings.json        アプリケーション設定
  - user-presets.json    ユーザーカスタムプリセット（自動作成）
  - logs/                ログファイル（自動作成）

FFmpegについて:
- 初回起動時に自動ダウンロードされます
- または tools/ffmpeg/bin/ に手動配置できます
- Intel/Apple Siliconに応じた適切なバージョンが使用されます

初回起動時の注意:
- macOSのGatekeeperにより警告が表示される場合があります
- 「システム設定」→「プライバシーとセキュリティ」から許可してください
- または右クリック→「開く」で起動できます

ライセンス:
- このアプリケーション: MIT License
- FFmpeg: LGPL v2.1 (LICENSE_FFMPEG.txt参照)

トラブルシューティング:
- エラーが発生した場合は config/logs/ のログを確認
- FFmpegが見つからない場合は再起動してみる
- 権限エラーの場合: chmod +x VideoConverter.app/Contents/MacOS/VideoConverter
- それでも問題が解決しない場合は開発者に連絡

Apple Siliconでの注意点:
- ネイティブarm64ビルドを推奨
- Rosetta 2経由でも動作しますが、パフォーマンスが低下する可能性があります
- ビルド時にアーキテクチャを指定: --target-arch arm64 または --target-arch x86_64
EOF

echo "[OK] README.txt created"

# ===== ビルド完了 =====
echo ""
echo "====================================="
echo "  BUILD COMPLETED SUCCESSFULLY!"
echo "====================================="
echo ""

if [ -d "dist/VideoConverter.app" ]; then
    echo "配布ファイル: dist/VideoConverter.app"
    echo ""
    echo "配布物一覧:"
    echo "- VideoConverter.app     [必須] メインアプリケーション"
    echo "- README.txt             [推奨] 使用方法"
    echo ""
    echo "注意事項:"
    echo "- Appバンドル内に設定ファイルが含まれています"
    echo "- FFmpegバイナリは初回実行時に自動ダウンロードされます"
    echo "- または tools/ffmpeg/bin/ に手動で配置することも可能です"
    echo ""
    echo "配布方法:"
    echo "- DMGイメージを作成: hdiutil create -volname VideoConverter -srcfolder dist/VideoConverter.app -ov -format UDZO dist/VideoConverter.dmg"
    echo "- またはZIP圧縮: cd dist && zip -r VideoConverter.zip VideoConverter.app README.txt"
else
    echo "配布ファイル: dist/VideoConverter"
    echo ""
    echo "配布物一覧:"
    echo "- VideoConverter         [必須] メインアプリケーション"
    echo "- config/                [必須] 設定ファイル"
    echo "- README.txt             [推奨] 使用方法"
    echo ""
    echo "注意事項:"
    echo "- VideoConverter と config フォルダは同じ場所に配置してください"
    echo "- FFmpegバイナリは初回実行時に自動ダウンロードされます"
fi

# ===== 起動テスト（オプション） =====
echo ""
read -p "ビルドしたアプリをテスト起動しますか? [Y/N]: " test_run
if [ "$test_run" = "Y" ] || [ "$test_run" = "y" ]; then
    echo ""
    echo "Starting VideoConverter..."
    if [ -d "dist/VideoConverter.app" ]; then
        open "dist/VideoConverter.app"
    else
        cd dist && ./VideoConverter &
        cd ..
    fi
    echo ""
    echo "テスト起動しました。"
    echo "正常に動作することを確認してください。"
fi

echo ""
echo "ビルドが完了しました。"
