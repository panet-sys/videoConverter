#!/usr/bin/env python3
"""
超シンプルなランチャー - 確実に動作する版
"""
import os
import sys
import subprocess

# 実行ファイルの場所を取得
if getattr(sys, 'frozen', False):
    app_dir = os.path.dirname(sys.executable)
else:
    app_dir = os.path.dirname(os.path.abspath(__file__))

# venv環境でmain.pywを実行
venv_python = os.path.join(app_dir, "venv", "Scripts", "pythonw.exe")
main_script = os.path.join(app_dir, "main.pyw")

if os.path.exists(venv_python) and os.path.exists(main_script):
    # バックグラウンドで実行（コンソールウィンドウなし）
    subprocess.Popen([venv_python, main_script])
else:
    # フォールバック：launch_nogui.batを実行
    launch_bat = os.path.join(app_dir, "launch_nogui.bat")
    if os.path.exists(launch_bat):
        subprocess.Popen([launch_bat], shell=True)