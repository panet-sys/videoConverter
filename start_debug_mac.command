#!/bin/bash
# =============================================
#  Video Converter - デバッグ起動 (macOS)
#  エラーログを確認したいときに使用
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

echo "============================================="
echo "  Video Converter - デバッグモード"
echo "============================================="
echo ""

export GUI_MODE=0
"$VENV_PYTHON" main.py

echo ""
echo "アプリケーションが終了しました。"
echo ""
read -p "Press Enter to exit..."
