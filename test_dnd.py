#!/usr/bin/env python3
"""
tkinterdnd2のD&D機能テストスクリプト
"""
import tkinter as tk
from tkinter import ttk
from tkinterdnd2 import TkinterDnD

def on_drop(event):
    """ドロップイベントハンドラ"""
    print(f"ドロップイベント発生!")
    print(f"event.data: {event.data}")
    files = root.tk.splitlist(event.data)
    print(f"ファイル数: {len(files)}")
    for f in files:
        print(f"  - {f}")
        listbox.insert(tk.END, f)

# TkinterDnD.Tk()を使用
root = TkinterDnD.Tk()
root.title("D&Dテスト")
root.geometry("500x400")

label = ttk.Label(root, text="ファイルをドロップしてください", font=("", 14))
label.pack(pady=20)

# LabelFrameを作成
frame = ttk.LabelFrame(root, text="ドロップエリア", padding=10)
frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# Listboxを作成
listbox = tk.Listbox(frame)
listbox.pack(fill=tk.BOTH, expand=True)

# 方法1: Listboxに直接設定
print("=== 設定開始 ===")
try:
    print("方法1: Listbox._wを使用")
    root.tk.call('tkdnd::drop_target', 'register', listbox._w, 'DND_Files')
    listbox.bind('<<Drop>>', on_drop, '+')
    print("[OK] Listboxに D&D設定成功")
except Exception as e:
    print(f"[NG] Listbox D&D設定失敗: {e}")

# 方法2: LabelFrameに設定
try:
    print("方法2: LabelFrame._wを使用")
    root.tk.call('tkdnd::drop_target', 'register', frame._w, 'DND_Files')
    frame.bind('<<Drop>>', on_drop, '+')
    print("[OK] LabelFrameに D&D設定成功")
except Exception as e:
    print(f"[NG] LabelFrame D&D設定失敗: {e}")

print("=== 設定完了 ===")
print("ウィンドウにファイルをドロップしてください")

root.mainloop()
