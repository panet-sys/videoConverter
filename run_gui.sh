#!/bin/bash
# =====================================
# Video Converter - GUI Mode Launcher (macOS)
# Runs the application in GUI mode (no console window)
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

# 環境変数を設定（GUIモード）
export GUI_MODE=1

# GUIモードで起動（コンソール出力を抑制）
"$VENV_PYTHON" main.py > /dev/null 2>&1 &

echo "VideoConverter started in GUI mode"
echo "The application window should appear shortly."
