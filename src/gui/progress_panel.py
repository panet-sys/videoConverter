"""
進捗パネルモジュール
"""
import tkinter as tk
from tkinter import ttk


class ProgressPanel(ttk.Frame):
    def __init__(self, parent, start_callback, cancel_callback, mode_change_callback=None):
        super().__init__(parent)
        self.start_callback = start_callback
        self.cancel_callback = cancel_callback
        self.mode_change_callback = mode_change_callback
        self.batch_mode = tk.BooleanVar(value=False)  # デフォルトは単体モード
        self.create_widgets()

    def create_widgets(self):
        """ウィジェットを作成"""
        # 操作ボタン
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        # モード切り替えフレーム
        mode_frame = ttk.Frame(button_frame)
        mode_frame.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Label(mode_frame, text="変換モード:").pack(side=tk.LEFT, padx=(0, 5))
        self.mode_toggle = ttk.Checkbutton(
            mode_frame, 
            text="バッチ", 
            variable=self.batch_mode,
            command=self.on_mode_changed
        )
        self.mode_toggle.pack(side=tk.LEFT)

        self.convert_btn = ttk.Button(button_frame, text="変換開始", command=self.start_callback)
        self.convert_btn.pack(side=tk.LEFT, padx=5)
        self.convert_btn.state(["disabled"])  # 初期状態は無効

        self.cancel_btn = ttk.Button(button_frame, text="キャンセル", command=self.cancel_callback)
        self.cancel_btn.pack(side=tk.LEFT, padx=5)
        self.cancel_btn.state(["disabled"])  # 初期状態は無効

        # 進捗バー
        progress_frame = ttk.Frame(self)
        progress_frame.pack(fill=tk.X, padx=5, pady=(5, 0))

        # ステータス表示
        self.status_var = tk.StringVar(value="準備完了")
        ttk.Label(progress_frame, textvariable=self.status_var, font=("TkDefaultFont", 8)).pack(fill=tk.X, padx=5, pady=(0, 2))

        self.progress_var = tk.IntVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            length=100,
            mode='determinate',
            variable=self.progress_var
        )
        self.progress_bar.pack(fill=tk.X, padx=5, pady=0)

    def on_mode_changed(self):
        """変換モードが変更された時の処理"""
        if self.mode_change_callback:
            self.mode_change_callback(self.batch_mode.get())

    def get_batch_mode(self):
        """バッチモードかどうかを取得"""
        return self.batch_mode.get()

    def enable_convert_button(self):
        """変換ボタンを有効化"""
        self.convert_btn.state(["!disabled"])

    def disable_convert_button(self):
        """変換ボタンを無効化"""
        self.convert_btn.state(["disabled"])

    def start_conversion(self):
        """変換開始時のUI状態"""
        self.convert_btn.state(["disabled"])
        self.cancel_btn.state(["!disabled"])
        self.status_var.set("変換中...")
        self.progress_var.set(0)

    def complete_conversion(self):
        """変換完了時のUI状態"""
        self.convert_btn.state(["!disabled"])
        self.cancel_btn.state(["disabled"])
        self.status_var.set("変換完了")
        self.progress_var.set(100)

    def set_conversion_status(self, text):
        """現在の変換アイテムのステータステキストを設定"""
        self._conversion_prefix = text
        self.status_var.set(f"{text} 0%")

    def update_progress(self, progress):
        """プログレス更新"""
        self.progress_var.set(progress)
        prefix = getattr(self, '_conversion_prefix', '変換中')
        self.status_var.set(f"{prefix} {progress}%")
