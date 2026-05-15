"""
ログパネルモジュール
"""
import tkinter as tk
from tkinter import ttk, scrolledtext
import datetime


class LogPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="ログ", padding=5)
        self.create_widgets()

    def create_widgets(self):
        """ウィジェットを作成"""
        self.log_text = scrolledtext.ScrolledText(self, height=4)
        self.log_text.pack(fill=tk.X, expand=False, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)

    def add_log(self, message, level="INFO"):
        """ログウィンドウにメッセージを追加"""
        try:
            self.log_text.config(state=tk.NORMAL)
            timestamp = datetime.datetime.now().strftime('%H:%M:%S')
            log_prefix = f"[{timestamp}]"
            if level != "INFO":
                log_prefix += f" [{level}]"
            self.log_text.insert(tk.END, f"{log_prefix} {message}\n")
            self.log_text.see(tk.END)  # 自動スクロール
            self.log_text.config(state=tk.DISABLED)
        except Exception as e:
            print(f"ログ追加エラー: {e}")

    def clear_log(self):
        """ログウィンドウをクリア"""
        try:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete('1.0', tk.END)
            self.log_text.config(state=tk.DISABLED)
        except Exception as e:
            print(f"ログクリアエラー: {e}")
