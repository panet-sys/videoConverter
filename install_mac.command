#!/bin/bash
# =============================================
#  Video Converter - Install / Update (macOS)
#  このファイルをダブルクリックして実行してください
# =============================================

chmod +x "$0"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

REPO_URL="https://github.com/panet-yusa/videoConverter.git"
VENV_PYTHON="$SCRIPT_DIR/venv/bin/python3"
FFMPEG_BIN_DIR="$SCRIPT_DIR/tools/ffmpeg/bin"

echo "==============================================="
echo "  Video Converter - Install / Update"
echo "==============================================="
echo ""

# -----------------------------------------------
# [1/5] Git
# -----------------------------------------------
echo "[1/5] Checking Git..."
if ! command -v git &>/dev/null; then
    echo ""
    echo "  Git が見つかりません。"
    echo "  xcode-select --install を実行してインストールしてください。"
    echo ""
    echo "  インストール確認ダイアログが表示されます。"
    echo "  完了後、このファイルを再実行してください。"
    echo ""
    xcode-select --install 2>/dev/null
    read -p "Press Enter to exit..."
    exit 1
fi
echo "  OK: $(git --version)"
echo ""

# -----------------------------------------------
# [2/5] Clone or pull
# -----------------------------------------------
echo "[2/5] Fetching latest source..."
if [ -d "$SCRIPT_DIR/.git" ]; then
    echo "  Updating existing repository..."
    git -C "$SCRIPT_DIR" pull --ff-only
    if [ $? -ne 0 ]; then
        echo "[ERROR] git pull failed."
        read -p "Press Enter to exit..."
        exit 1
    fi
else
    echo "  Cloning repository..."
    TMP_CLONE=$(mktemp -d)
    git clone --depth 1 "$REPO_URL" "$TMP_CLONE"
    if [ $? -ne 0 ]; then
        echo "[ERROR] git clone failed. Check your internet connection."
        rm -rf "$TMP_CLONE"
        read -p "Press Enter to exit..."
        exit 1
    fi
    echo "  Moving files into place..."
    rsync -a --remove-source-files "$TMP_CLONE/" "$SCRIPT_DIR/"
    rm -rf "$TMP_CLONE"
fi
echo "  OK"
echo ""

# -----------------------------------------------
# [3/5] Python (3.9+)
# -----------------------------------------------
echo "[3/5] Checking Python..."

PYTHON_EXE=""

for cmd in python3.11 python3.12 python3.10 python3.9 python3; do
    if command -v "$cmd" &>/dev/null; then
        ver=$("$cmd" --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
        major=$(echo "$ver" | cut -d. -f1)
        minor=$(echo "$ver" | cut -d. -f2)
        if [ "$major" -ge 3 ] 2>/dev/null && [ "$minor" -ge 9 ] 2>/dev/null; then
            PYTHON_EXE=$(command -v "$cmd")
            break
        fi
    fi
done

if [ -z "$PYTHON_EXE" ]; then
    echo ""
    echo "  Python 3.9 以上が見つかりません。"
    echo ""
    if command -v brew &>/dev/null; then
        echo "  Homebrew でインストールします..."
        brew install python3
        if command -v python3 &>/dev/null; then
            PYTHON_EXE=$(command -v python3)
        fi
    fi
    if [ -z "$PYTHON_EXE" ]; then
        echo "  以下からインストールしてください:"
        echo "    https://www.python.org/downloads/"
        echo "    または: brew install python3"
        echo ""
        read -p "Press Enter to exit..."
        exit 1
    fi
fi

echo "  OK: $PYTHON_EXE ($($PYTHON_EXE --version 2>&1))"
echo ""

# -----------------------------------------------
# [4/5] Virtual environment + dependencies
# -----------------------------------------------
echo "[4/5] Setting up virtual environment..."

if [ -f "$VENV_PYTHON" ]; then
    echo "  venv already exists. Checking dependencies..."
else
    "$PYTHON_EXE" -m venv "$SCRIPT_DIR/venv"
    if [ $? -ne 0 ] || [ ! -f "$VENV_PYTHON" ]; then
        echo "[ERROR] Failed to create venv."
        read -p "Press Enter to exit..."
        exit 1
    fi
    echo "  venv created."
fi

echo "  Installing dependencies..."
"$VENV_PYTHON" -m pip install --upgrade pip --quiet
"$VENV_PYTHON" -m pip install -r "$SCRIPT_DIR/requirements.txt" --quiet
if [ $? -ne 0 ]; then
    echo "[ERROR] pip install failed."
    read -p "Press Enter to exit..."
    exit 1
fi
"$VENV_PYTHON" -c "import tkinterdnd2" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[ERROR] Dependency check failed."
    echo "  venv フォルダを削除してから再実行してください。"
    read -p "Press Enter to exit..."
    exit 1
fi
echo "  OK"
echo ""

# -----------------------------------------------
# [5/5] FFmpeg
# -----------------------------------------------
echo "[5/5] Downloading FFmpeg..."

if [ -f "$FFMPEG_BIN_DIR/ffmpeg" ] && [ -f "$FFMPEG_BIN_DIR/ffprobe" ]; then
    echo "  Already installed. Skipping."
else
    mkdir -p "$FFMPEG_BIN_DIR"

    echo "  Downloading ffmpeg..."
    curl -fsSL "https://evermeet.cx/ffmpeg/getrelease/ffmpeg/zip" -o /tmp/ffmpeg_dl.zip
    if [ $? -ne 0 ]; then
        echo "[ERROR] FFmpeg download failed. Check your internet connection."
        read -p "Press Enter to exit..."
        exit 1
    fi
    unzip -oq /tmp/ffmpeg_dl.zip ffmpeg -d "$FFMPEG_BIN_DIR"
    rm /tmp/ffmpeg_dl.zip

    echo "  Downloading ffprobe..."
    curl -fsSL "https://evermeet.cx/ffmpeg/getrelease/ffprobe/zip" -o /tmp/ffprobe_dl.zip
    if [ $? -ne 0 ]; then
        echo "[ERROR] ffprobe download failed."
        read -p "Press Enter to exit..."
        exit 1
    fi
    unzip -oq /tmp/ffprobe_dl.zip ffprobe -d "$FFMPEG_BIN_DIR"
    rm /tmp/ffprobe_dl.zip

    chmod +x "$FFMPEG_BIN_DIR/ffmpeg" "$FFMPEG_BIN_DIR/ffprobe"
    echo "  OK"
fi

echo ""
echo "==============================================="
echo "  Setup Complete!"
echo "==============================================="
echo ""
echo "start_mac.command をダブルクリックして起動してください。"
echo ""
read -p "Press Enter to exit..."
