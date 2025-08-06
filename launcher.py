#!/usr/bin/env python3
"""
Video Converter Launcher
venv環境での起動用の軽量ランチャー
"""
import os
import sys
import subprocess

def main():
    """メインランチャー処理"""
    # ランチャーのディレクトリを取得（確実なパス処理）
    if getattr(sys, 'frozen', False):
        # PyInstaller実行時 - 実行ファイルのディレクトリ
        launcher_dir = os.path.dirname(sys.executable)
        print(f"EXEランチャー実行: {sys.executable}")
    else:
        # 通常のPython実行時 - スクリプトファイルのディレクトリ
        launcher_dir = os.path.dirname(os.path.abspath(__file__))
        print(f"Pythonランチャー実行: {__file__}")
    
    print(f"ランチャーディレクトリ: {launcher_dir}")
    
    # venv環境のPythonパス
    venv_python = os.path.join(launcher_dir, "venv", "Scripts", "python.exe")
    main_script = os.path.join(launcher_dir, "main.pyw")
    
    print(f"venv Python: {venv_python}")
    print(f"メインスクリプト: {main_script}")
    
    # venv環境の存在確認
    if not os.path.exists(venv_python):
        import tkinter as tk
        from tkinter import messagebox
        
        root = tk.Tk()
        root.withdraw()  # メインウィンドウを非表示
        
        messagebox.showerror(
            "エラー", 
            "Python仮想環境が見つかりません。\n\n"
            "setup.batを実行してセットアップを確認してください。"
        )
        return 1
    
    # main.pywの存在確認
    if not os.path.exists(main_script):
        import tkinter as tk
        from tkinter import messagebox
        
        root = tk.Tk()
        root.withdraw()
        
        messagebox.showerror(
            "エラー",
            "アプリケーションファイル(main.pyw)が見つかりません。"
        )
        return 1
    
    try:
        # venv環境でmain.pywを実行（コンソールウィンドウなし）
        # Windows固有のフラグはWindowsでのみ使用
        import platform
        if platform.system() == "Windows":
            result = subprocess.run([venv_python, main_script], 
                                  creationflags=subprocess.CREATE_NO_WINDOW,
                                  check=True)
        else:
            result = subprocess.run([venv_python, main_script], check=True)
        return 0
    except subprocess.CalledProcessError as e:
        import tkinter as tk
        from tkinter import messagebox
        
        root = tk.Tk()
        root.withdraw()
        
        messagebox.showerror(
            "エラー",
            f"アプリケーションの起動に失敗しました。\n\nエラーコード: {e.returncode}"
        )
        return e.returncode
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        
        root = tk.Tk()
        root.withdraw()
        
        messagebox.showerror(
            "エラー",
            f"予期しないエラーが発生しました。\n\n{str(e)}"
        )
        return 1

if __name__ == "__main__":
    sys.exit(main())