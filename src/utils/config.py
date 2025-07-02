"""
設定管理モジュール
"""
import os
import sys
import locale

# システムのデフォルトエンコーディングを確認
system_encoding = locale.getpreferredencoding()
print(f"システムエンコーディング: {system_encoding}")

def get_app_directory():
    """アプリケーションディレクトリを取得（PyInstaller対応）"""
    if getattr(sys, 'frozen', False):
        # PyInstallerでバンドルされた場合は実行ファイルのディレクトリ
        return os.path.dirname(sys.executable)
    else:
        # 通常のPython実行の場合
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_resource_path(relative_path):
    """リソースファイルのパスを取得（PyInstaller対応）"""
    if getattr(sys, 'frozen', False):
        # PyInstallerでバンドルされた場合
        base_path = sys._MEIPASS
    else:
        # 通常のPython実行の場合
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    return os.path.join(base_path, relative_path)

# アプリケーションディレクトリ
APP_DIR = get_app_directory()

# FFmpegのパス設定（バンドル内のリソース参照）
if getattr(sys, 'frozen', False):
    # EXE版の場合はバンドル内のFFmpegを使用
    TOOLS_DIR = get_resource_path("tools")
    FFMPEG_DIR = os.path.join(TOOLS_DIR, "ffmpeg")
    FFMPEG_EXE = os.path.join(FFMPEG_DIR, "bin", "ffmpeg.exe")
    FFPROBE_EXE = os.path.join(FFMPEG_DIR, "bin", "ffprobe.exe")
else:
    # 通常実行の場合は外部のFFmpegディレクトリを使用
    TOOLS_DIR = os.path.join(APP_DIR, "tools")
    FFMPEG_DIR = os.path.join(TOOLS_DIR, "ffmpeg")
    FFMPEG_EXE = os.path.join(FFMPEG_DIR, "bin", "ffmpeg.exe")
    FFPROBE_EXE = os.path.join(FFMPEG_DIR, "bin", "ffprobe.exe")

# フォルダのパス設定（ユーザーディレクトリ基準）
INPUT_DIR = os.path.join(APP_DIR, "input")
OUTPUT_DIR = os.path.join(APP_DIR, "output")

# 設定ディレクトリ（プリセット用）
CONFIG_DIR = os.path.join(APP_DIR, "config")
LOG_DIR = os.path.join(CONFIG_DIR, "logs")

# フォルダの作成（EXE版では実行ファイル周辺に作成）
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# EXE版でない場合のみtoolsディレクトリを作成
if not getattr(sys, 'frozen', False):
    os.makedirs(TOOLS_DIR, exist_ok=True)
os.makedirs(CONFIG_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# FFmpegダウンロードURL
FFMPEG_DOWNLOAD_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

print(f"アプリケーションディレクトリ: {APP_DIR}")
print(f"FFmpegパス: {FFMPEG_EXE}")
print(f"入力フォルダ: {INPUT_DIR}")
print(f"出力フォルダ: {OUTPUT_DIR}")
