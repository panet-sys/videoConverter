#!/bin/bash
# =============================================
#  Video Converter - セットアップ (macOS)
#  このファイルをダブルクリックして実行してください
# =============================================

# ダブルクリック時に実行権限が外れている場合の自己修復
chmod +x "$0"

# スクリプトのディレクトリへ移動
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/venv"
PYTHON_EXE="$VENV_DIR/bin/python3"

echo "============================================="
echo "  Video Converter セットアップ (macOS)"
echo "============================================="
echo ""

# セットアップ済みチェック
if [ -f "$PYTHON_EXE" ]; then
    echo "[OK] すでにセットアップ済みです。"
    echo ""
    echo "起動するには start_mac.command をダブルクリックしてください。"
    echo ""
    read -p "Press Enter to exit..."
    exit 0
fi

# --- Step 1: Python3 確認 ---
echo "[Step 1/3] Python3 を確認中..."

if ! command -v python3 &> /dev/null; then
    echo ""
    echo "[ERROR] Python3 が見つかりません。"
    echo ""
    echo "以下のいずれかでインストールしてください:"
    echo "  - https://www.python.org/downloads/ からダウンロード"
    echo "  - Homebrew: brew install python3"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

echo "[OK] $(python3 --version)"
echo ""

# --- Step 2: 仮想環境の作成 ---
echo "[Step 2/3] 仮想環境を作成中..."

python3 -m venv "$VENV_DIR"

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] 仮想環境の作成に失敗しました。"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

echo "[OK] 仮想環境を作成しました"
echo ""

# pip アップグレード
"$PYTHON_EXE" -m pip install --upgrade pip --quiet

# --- Step 3: 依存ライブラリのインストール ---
echo "[Step 3/3] 必要なライブラリをインストール中..."
echo ""

if [ -f "requirements.txt" ]; then
    "$PYTHON_EXE" -m pip install -r requirements.txt
else
    "$PYTHON_EXE" -m pip install tkinterdnd2
fi

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] ライブラリのインストールに失敗しました。"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# 動作確認
"$PYTHON_EXE" -c "import tkinterdnd2" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] インストールの確認に失敗しました。"
    echo "venv フォルダを削除してから再実行してください。"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# --- Step 4: FFmpeg ---
echo "[Step 4/4] FFmpeg をダウンロード中..."
echo ""

FFMPEG_BIN_DIR="$SCRIPT_DIR/tools/ffmpeg/bin"

if [ -f "$FFMPEG_BIN_DIR/ffmpeg" ] && [ -f "$FFMPEG_BIN_DIR/ffprobe" ]; then
    echo "[OK] FFmpeg already installed."
else
    mkdir -p "$FFMPEG_BIN_DIR"

    echo "  ffmpeg ..."
    curl -fsSL "https://evermeet.cx/ffmpeg/getrelease/ffmpeg/zip" -o /tmp/ffmpeg_dl.zip
    if [ $? -ne 0 ]; then
        echo ""
        echo "[ERROR] FFmpeg download failed. Check your internet connection."
        echo ""
        read -p "Press Enter to exit..."
        exit 1
    fi
    unzip -oq /tmp/ffmpeg_dl.zip ffmpeg -d "$FFMPEG_BIN_DIR"
    rm /tmp/ffmpeg_dl.zip

    echo "  ffprobe ..."
    curl -fsSL "https://evermeet.cx/ffmpeg/getrelease/ffprobe/zip" -o /tmp/ffprobe_dl.zip
    if [ $? -ne 0 ]; then
        echo ""
        echo "[ERROR] ffprobe download failed."
        echo ""
        read -p "Press Enter to exit..."
        exit 1
    fi
    unzip -oq /tmp/ffprobe_dl.zip ffprobe -d "$FFMPEG_BIN_DIR"
    rm /tmp/ffprobe_dl.zip

    chmod +x "$FFMPEG_BIN_DIR/ffmpeg" "$FFMPEG_BIN_DIR/ffprobe"
    echo "[OK] FFmpeg installed."
fi

echo ""
echo "============================================="
echo "  セットアップ完了！"
echo "============================================="
echo ""
echo "start_mac.command をダブルクリックすると起動します。"
echo ""
read -p "Press Enter to exit..."
