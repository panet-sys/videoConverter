#!/usr/bin/env python3
"""
動画変換ツール (ポータブル版) - メインエントリーポイント

使用方法:
    # ポータブル版（推奨）
    run_cui.bat
    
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

# プロジェクトのsrcディレクトリをパスに追加
src_path = os.path.join(os.path.dirname(__file__), 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

try:
    from tkinterdnd2 import TkinterDnD
    from src.gui.main_app import MainApplication
    from src.utils.logger import logger
    from src.utils.config import EXECUTION_ENV
except ImportError as e:
    messagebox.showerror("エラー", f"必要なモジュールが見つかりません: {e}\n\n`pip install -r requirements.txt` を実行してください。")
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
        
        # 実行環境情報を表示
        print(f"実行環境タイプ: {EXECUTION_ENV}")
        
        # Tkinterルートウィンドウを作成 (tkinterdnd2対応)
        root = TkinterDnD.Tk()

        # アプリケーションを初期化
        app = MainApplication(root)
        
        # ウィンドウタイトルに実行環境を表示
        env_titles = {
            'exe': '動画変換ツール (EXE版)',
            'exe_onefile': '動画変換ツール (EXE版)',
            'venv': '動画変換ツール (ポータブル版)',
            'system': '動画変換ツール'
        }
        root.title(env_titles.get(EXECUTION_ENV, '動画変換ツール'))

        # イベントループ開始
        root.mainloop()

    except Exception as e:
        logger.log(f"アプリケーション起動エラー: {e}", "ERROR")
        messagebox.showerror("エラー", f"アプリケーションの起動に失敗しました:\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
