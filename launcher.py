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
    # ランチャーのディレクトリを取得
    if getattr(sys, 'frozen', False):
        # PyInstaller実行時
        launcher_dir = os.path.dirname(sys.executable)
    else:
        # 通常のPython実行時
        launcher_dir = os.path.dirname(os.path.abspath(__file__))
    
    # venv環境のPythonパス
    venv_python = os.path.join(launcher_dir, "venv", "Scripts", "python.exe")
    main_script = os.path.join(launcher_dir, "main.pyw")
    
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
        subprocess.run([venv_python, main_script], 
                      creationflags=subprocess.CREATE_NO_WINDOW,
                      check=True)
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