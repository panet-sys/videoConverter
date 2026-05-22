#!/bin/bash
# =============================================
#  Video Converter - 起動 (macOS)
#  このファイルをダブルクリックして実行してください
# =============================================

chmod +x "$0"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

VENV_PYTHON="$SCRIPT_DIR/venv/bin/python3"

if [ ! -f "$VENV_PYTHON" ]; then
    echo "============================================="
    echo "  セットアップが必要です"
    echo "============================================="
    echo ""
    echo "先に install_mac.command をダブルクリックして"
    echo "セットアップを完了させてください。"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

export GUI_MODE=1
"$VENV_PYTHON" main.py > /dev/null 2>&1 &

echo "VideoConverter を起動しました。"
echo "しばらくするとウィンドウが表示されます。"
sleep 2
