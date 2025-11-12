#!/bin/bash
# =====================================
# Video Converter - Portable Setup (macOS)
# This script creates a virtual environment and installs dependencies
# =====================================

echo "====================================="
echo " Video Converter - Portable Setup"
echo " for macOS (Intel/Apple Silicon)"
echo "====================================="
echo ""

# スクリプトのディレクトリに移動
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/venv"
PYTHON_EXE="$VENV_DIR/bin/python3"

# Python3のチェック
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 not found."
    echo ""
    echo "Please install Python 3.7 or later:"
    echo "- Download from: https://www.python.org/downloads/"
    echo "- Or use Homebrew: brew install python3"
    echo ""
    exit 1
fi

echo "[OK] Python found:"
python3 --version
echo ""

# 仮想環境が既に存在するかチェック
if [ -d "$VENV_DIR" ]; then
    echo "Virtual environment already exists at: $VENV_DIR"
    echo ""
    read -p "Recreate virtual environment? [Y/N]: " recreate
    if [ "$recreate" = "Y" ] || [ "$recreate" = "y" ]; then
        echo "Removing existing virtual environment..."
        rm -rf "$VENV_DIR"
    else
        echo "Using existing virtual environment."
        echo "If you experience issues, delete the venv folder and run this script again."
        exit 0
    fi
fi

# 仮想環境の作成
echo "Creating virtual environment..."
python3 -m venv "$VENV_DIR"

if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to create virtual environment."
    echo ""
    echo "Try installing venv module:"
    echo "  - Ubuntu/Debian: sudo apt-get install python3-venv"
    echo "  - macOS Homebrew: Python already includes venv"
    echo ""
    exit 1
fi

echo "[OK] Virtual environment created"
echo ""

# pipのアップグレード
echo "Upgrading pip..."
"$PYTHON_EXE" -m pip install --upgrade pip --quiet

if [ $? -ne 0 ]; then
    echo "[WARN] Failed to upgrade pip, but continuing..."
fi

echo "[OK] pip upgraded"
echo ""

# 依存関係のインストール
echo "Installing dependencies..."
echo ""

# requirements.txtが存在する場合はそれを使用
if [ -f "requirements.txt" ]; then
    echo "Installing from requirements.txt..."
    "$PYTHON_EXE" -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install dependencies from requirements.txt"
        exit 1
    fi
else
    echo "[WARN] requirements.txt not found"
    echo "Installing minimal dependencies..."
    "$PYTHON_EXE" -m pip install tkinterdnd2
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install tkinterdnd2"
        exit 1
    fi
fi

echo ""
echo "[OK] All dependencies installed"
echo ""

# 環境確認
echo "Verifying installation..."
"$PYTHON_EXE" -c "import tkinter; print('[OK] tkinter available')"
"$PYTHON_EXE" -c "import tkinterdnd2; print('[OK] tkinterdnd2 available')"

if [ $? -ne 0 ]; then
    echo "[ERROR] Dependency verification failed"
    exit 1
fi

echo ""
echo "====================================="
echo " Setup Complete!"
echo "====================================="
echo ""
echo "To start the application:"
echo "  - GUI mode:     ./run_gui.sh"
echo "  - Console mode: ./run_cui.sh"
echo "  - Direct:       ./venv/bin/python3 main.py"
echo ""
echo "To build standalone app:"
echo "  ./build.sh"
echo ""
