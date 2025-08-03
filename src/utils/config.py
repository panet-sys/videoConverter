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
    """アプリケーションディレクトリを取得（ポータブル環境対応）"""
    if getattr(sys, 'frozen', False):
        # PyInstallerでバンドルされた場合は実行ファイルのディレクトリ
        return os.path.dirname(sys.executable)
    else:
        # 通常のPython実行の場合（ポータブル環境を含む）
        # main.pyがあるディレクトリを基準とする
        main_script = os.path.abspath(sys.argv[0])
        if main_script.endswith('.py') or main_script.endswith('.pyw'):
            return os.path.dirname(main_script)
        else:
            # フォールバック: srcディレクトリの3つ上
            return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_resource_path(relative_path):
    """リソースファイルのパスを取得（ポータブル環境対応）"""
    if getattr(sys, 'frozen', False):
        # PyInstallerでバンドルされた場合（onedir形式）
        # 実行ファイルのディレクトリを基準とする
        base_path = os.path.dirname(sys.executable)
    else:
        # 通常のPython実行の場合（venvポータブル環境を含む）
        base_path = get_app_directory()
    
    return os.path.join(base_path, relative_path)

# アプリケーションディレクトリ
APP_DIR = get_app_directory()

# FFmpegのパス設定（onedir形式対応）
TOOLS_DIR = get_resource_path("tools")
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
