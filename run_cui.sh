#!/bin/bash
# =====================================
# Video Converter - Console Mode Launcher (macOS)
# Runs the application with console output for debugging
# =====================================

# スクリプトのディレクトリに移動
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

VENV_PYTHON="$SCRIPT_DIR/venv/bin/python3"

# 仮想環境が存在するかチェック
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment not found."
    echo ""
    echo "Please run setup first:"
    echo "  ./setup_portable.sh"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# 環境変数を設定（コンソールモード）
export GUI_MODE=0

echo "====================================="
echo " VideoConverter - Console Mode"
echo "====================================="
echo ""
echo "Starting application..."
echo "Console output will be displayed below."
echo ""

# コンソールモードで起動（出力を表示）
"$VENV_PYTHON" main.py

# 終了時にメッセージを表示
echo ""
echo "Application closed."
echo ""
read -p "Press Enter to exit..."
