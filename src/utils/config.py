"""
設定管理モジュール - 統一パス処理システム
"""
import os
import sys
import locale

# システムのデフォルトエンコーディングを確認
system_encoding = locale.getpreferredencoding()

def detect_execution_environment():
    """実行環境を検出"""
    if getattr(sys, 'frozen', False):
        return 'exe'  # PyInstaller EXE
    elif hasattr(sys, '_MEIPASS'):
        return 'exe_onefile'  # PyInstaller onefile
    else:
        script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        for venv_name in ['.venv', 'venv']:
            # Windows
            if os.path.exists(os.path.join(script_dir, venv_name, 'Scripts', 'python.exe')):
                return 'venv'
            # macOS / Linux
            if os.path.exists(os.path.join(script_dir, venv_name, 'bin', 'python3')):
                return 'venv'
        return 'system'

def get_base_directory():
    """アプリケーションのベースディレクトリを取得（環境統一処理）"""
    env_type = detect_execution_environment()
    
    if env_type == 'exe':
        # PyInstaller EXE: 実行ファイルのディレクトリ
        base_dir = os.path.dirname(sys.executable)
    elif env_type == 'exe_onefile':
        # PyInstaller onefile: 一時展開ディレクトリではなく、実行ファイルの場所
        base_dir = os.path.dirname(sys.executable)
    elif env_type == 'venv':
        # venv環境: main.pyがあるディレクトリ
        base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    else:
        # システムPython: スクリプトファイルから推定
        if os.path.basename(sys.argv[0]) in ['main.py', 'main.pyw']:
            base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        else:
            # フォールバック: このファイルから相対的に推定
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    return os.path.abspath(base_dir)

def get_resource_path(relative_path):
    """リソースファイルのパスを取得（環境統一処理）"""
    base_path = get_base_directory()
    return os.path.join(base_path, relative_path)

# 実行環境情報を取得
EXECUTION_ENV = detect_execution_environment()
print(f"実行環境: {EXECUTION_ENV}")
print(f"システムエンコーディング: {system_encoding}")

# アプリケーションのベースディレクトリ
APP_DIR = get_base_directory()

# FFmpegのパス設定
TOOLS_DIR = get_resource_path("tools")
FFMPEG_DIR = os.path.join(TOOLS_DIR, "ffmpeg")
_exe = ".exe" if sys.platform == "win32" else ""
FFMPEG_EXE = os.path.join(FFMPEG_DIR, "bin", f"ffmpeg{_exe}")
FFPROBE_EXE = os.path.join(FFMPEG_DIR, "bin", f"ffprobe{_exe}")

# アプリケーションディレクトリ設定
INPUT_DIR = os.path.join(APP_DIR, "input")
OUTPUT_DIR = os.path.join(APP_DIR, "output")
CONFIG_DIR = os.path.join(APP_DIR, "config")
LOG_DIR = os.path.join(APP_DIR, "logs")

# 必要なディレクトリの作成
def ensure_directories():
    """必要なディレクトリの確実な作成"""
    directories = [INPUT_DIR, OUTPUT_DIR, CONFIG_DIR, LOG_DIR]
    
    # EXE版以外の場合はtoolsディレクトリも作成
    if EXECUTION_ENV not in ['exe', 'exe_onefile']:
        directories.append(TOOLS_DIR)
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"ディレクトリ作成/確認: {directory}")
        except Exception as e:
            print(f"ディレクトリ作成エラー: {directory} - {e}")

# ディレクトリを作成
ensure_directories()

# FFmpegダウンロードURL
FFMPEG_DOWNLOAD_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

# デバッグ情報出力
print(f"ベースディレクトリ: {APP_DIR}")
print(f"CONFIG_DIR: {CONFIG_DIR}")
print(f"LOG_DIR: {LOG_DIR}")
print(f"TOOLS_DIR: {TOOLS_DIR}")
print(f"FFMPEG_EXE: {FFMPEG_EXE}")
print(f"INPUT_DIR: {INPUT_DIR}")
print(f"OUTPUT_DIR: {OUTPUT_DIR}")

# パス存在確認
critical_paths = {
    'APP_DIR': APP_DIR,
    'CONFIG_DIR': CONFIG_DIR,
    'LOG_DIR': LOG_DIR,
    'INPUT_DIR': INPUT_DIR,
    'OUTPUT_DIR': OUTPUT_DIR
}

print("\n=== パス存在確認 ===")
for name, path in critical_paths.items():
    exists = os.path.exists(path)
    status_mark = '[OK]' if exists else '[NG]'
    print(f"{name}: {status_mark} {path}")

print(f"\nFFmpeg確認:")
ffmpeg_exists = os.path.exists(FFMPEG_EXE)
ffprobe_exists = os.path.exists(FFPROBE_EXE)
print(f"FFMPEG_EXE: {'[OK]' if ffmpeg_exists else '[NG]'} {FFMPEG_EXE}")
print(f"FFPROBE_EXE: {'[OK]' if ffprobe_exists else '[NG]'} {FFPROBE_EXE}")
