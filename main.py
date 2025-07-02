#!/usr/bin/env python3
"""
動画変換ツール (ポータブル版) - メインエントリーポイント

使用方法:
    # ポータブル版（推奨）
    run.bat
    
    # または従来の方法
    python main.py

機能:
- 動画ファイルのWebM/MP4変換
- プリセット管理システム
- リアルタイムファイルサイズ予測
- 音声設定（ビットレート、チャンネル）
- バッチ変換対応
"""

import sys
import tkinter as tk
from tkinter import messagebox
import platform
import os

# Windows環境でコンソールウィンドウを隠す
def hide_console_window():
    """Windows環境でコンソールウィンドウを隠す"""
    if platform.system() == "Windows":
        try:
            import ctypes
            # GetConsoleWindow() でコンソールハンドルを取得
            console_window = ctypes.windll.kernel32.GetConsoleWindowW()
            if console_window:
                # SW_HIDE = 0 でウィンドウを隠す
                ctypes.windll.user32.ShowWindow(console_window, 0)
        except Exception as e:
            # エラーが発生してもアプリケーションは続行
            pass

def check_python_version():
    """Python バージョンチェック"""
    if sys.version_info < (3, 7):
        messagebox.showerror(
            "バージョンエラー", 
            f"Python 3.7以上が必要です。\n現在のバージョン: {platform.python_version()}"
        )
        sys.exit(1)

def check_portable_environment():
    """ポータブル環境の検出"""
    # PyInstallerでの実行時は_MEIPASSを使用
    if getattr(sys, 'frozen', False):
        script_dir = os.path.dirname(sys.executable)
        print("EXE版で実行中")
        return "exe"
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        portable_python = os.path.join(script_dir, 'python-portable', 'python.exe')
        
        if os.path.exists(portable_python):
            print("ポータブル版Python環境で実行中")
            return "portable"
        else:
            print("システムPython環境で実行中")
            return "system"

def get_resource_path(relative_path):
    """リソースファイルのパスを取得（PyInstaller対応）"""
    if getattr(sys, 'frozen', False):
        # PyInstallerでバンドルされた場合
        base_path = sys._MEIPASS
    else:
        # 通常のPython実行の場合
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)

# プロジェクトのsrcディレクトリをパスに追加
if getattr(sys, 'frozen', False):
    # PyInstallerでの実行時
    sys.path.insert(0, get_resource_path('src'))
else:
    # 通常のPython実行時
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.gui.main_app import MainApplication
    from src.utils.logger import logger
except ImportError as e:
    messagebox.showerror("エラー", f"必要なモジュールが見つかりません: {e}")
    sys.exit(1)


def main():
    """メイン関数"""
    try:
        # GUIモードの場合、コンソールウィンドウを隠す
        gui_mode = os.environ.get('GUI_MODE', '0') == '1'
        if gui_mode or (len(sys.argv) > 1 and '--gui' in sys.argv):
            hide_console_window()
        
        # Python バージョンチェック
        check_python_version()
        
        # ポータブル環境の検出
        env_type = check_portable_environment()
        
        # Tkinterルートウィンドウを作成
        root = tk.Tk()

        # アプリケーションを初期化
        app = MainApplication(root)
        
        # ウィンドウタイトルに実行環境を表示
        if env_type == "exe":
            root.title("動画変換ツール (EXE版)")
        elif env_type == "portable":
            root.title("動画変換ツール (ポータブル版)")
        else:
            root.title("動画変換ツール")

        # イベントループ開始
        root.mainloop()

    except Exception as e:
        logger.log(f"アプリケーション起動エラー: {e}", "ERROR")
        messagebox.showerror("エラー", f"アプリケーションの起動に失敗しました:\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
