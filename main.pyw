#!/usr/bin/env python3
"""
動画変換ツール (ポータブル版) - GUIモード エントリーポイント

このファイルは .pyw 拡張子により、コンソールウィンドウを表示せずに実行されます。
"""

# main.pyと同じ内容をインポートして実行
import sys
import os

# スクリプトディレクトリをPythonパスに追加
script_dir = os.path.dirname(os.path.abspath(__file__))
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

# main.pyから実行
from main import main

if __name__ == "__main__":
    main()
