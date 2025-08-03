"""
ログ管理設定ダイアログモジュール
"""
import tkinter as tk
from tkinter import ttk, messagebox
import os
import glob
import time
from ..utils.log_config import log_config
from ..utils.config import LOG_DIR


class LogSettingsDialog:
    def __init__(self, parent):
        self.parent = parent
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("ログ管理設定")
        self.dialog.geometry("500x600")
        self.dialog.resizable(True, True)
        
        # モーダルダイアログに設定
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 設定値を保持する変数
        self.auto_cleanup_var = tk.BooleanVar(value=log_config.auto_cleanup_enabled)
        self.max_files_var = tk.StringVar(value=str(log_config.max_log_files))
        self.cleanup_days_var = tk.StringVar(value=str(log_config.cleanup_days))
        
        self.create_widgets()
        self.update_log_info()
        
        # ダイアログを中央に配置
        self.center_dialog()

    def create_widgets(self):
        """ウィジェットを作成"""
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # タイトル
        title_label = ttk.Label(main_frame, text="ログ管理設定", font=("", 14, "bold"))
        title_label.pack(pady=(0, 15))

        # 現在のログ状況表示
        info_frame = ttk.LabelFrame(main_frame, text="現在のログ状況", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 15))

        self.log_count_label = ttk.Label(info_frame, text="ログファイル数: 計算中...")
        self.log_count_label.pack(anchor=tk.W)

        self.log_size_label = ttk.Label(info_frame, text="ログ総サイズ: 計算中...")
        self.log_size_label.pack(anchor=tk.W)

        self.oldest_log_label = ttk.Label(info_frame, text="最古のログ: 計算中...")
        self.oldest_log_label.pack(anchor=tk.W)

        # 自動削除設定
        auto_frame = ttk.LabelFrame(main_frame, text="自動削除設定", padding=10)
        auto_frame.pack(fill=tk.X, pady=(0, 15))

        # 自動削除有効/無効
        ttk.Checkbutton(
            auto_frame,
            text="ログファイルの自動削除を有効にする",
            variable=self.auto_cleanup_var,
            command=self.on_auto_cleanup_changed
        ).pack(anchor=tk.W, pady=(0, 10))

        # 最大ファイル数設定
        max_files_frame = ttk.Frame(auto_frame)
        max_files_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(max_files_frame, text="最大ログファイル数:").pack(side=tk.LEFT)
        self.max_files_spinbox = ttk.Spinbox(
            max_files_frame,
            from_=10,
            to=200,
            width=10,
            textvariable=self.max_files_var
        )
        self.max_files_spinbox.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(max_files_frame, text="件").pack(side=tk.LEFT, padx=(5, 0))

        # 保持日数設定
        days_frame = ttk.Frame(auto_frame)
        days_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(days_frame, text="ログ保持日数:").pack(side=tk.LEFT)
        self.cleanup_days_spinbox = ttk.Spinbox(
            days_frame,
            from_=1,
            to=365,
            width=10,
            textvariable=self.cleanup_days_var
        )
        self.cleanup_days_spinbox.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(days_frame, text="日").pack(side=tk.LEFT, padx=(5, 0))

        # 説明文
        desc_label = ttk.Label(
            auto_frame,
            text="※ファイル数または日数のいずれかの条件を満たした場合、古いログから削除されます",
            font=("", 8),
            foreground="gray"
        )
        desc_label.pack(anchor=tk.W, pady=(5, 0))

        # 手動操作
        manual_frame = ttk.LabelFrame(main_frame, text="手動操作", padding=10)
        manual_frame.pack(fill=tk.X, pady=(0, 15))

        button_frame = ttk.Frame(manual_frame)
        button_frame.pack(fill=tk.X)

        ttk.Button(
            button_frame,
            text="情報更新",
            command=self.update_log_info,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="ログフォルダを開く",
            command=self.open_log_folder,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="今すぐ削除実行",
            command=self.manual_cleanup,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            button_frame,
            text="全ログ削除",
            command=self.delete_all_logs,
            width=15
        ).pack(side=tk.LEFT)

        # ボタンフレーム
        button_frame2 = ttk.Frame(main_frame)
        button_frame2.pack(fill=tk.X, pady=(15, 0))

        ttk.Button(
            button_frame2,
            text="保存",
            command=self.save_settings,
            width=10
        ).pack(side=tk.RIGHT, padx=(10, 0))

        ttk.Button(
            button_frame2,
            text="キャンセル",
            command=self.dialog.destroy,
            width=10
        ).pack(side=tk.RIGHT)

        # 初期状態の設定
        self.on_auto_cleanup_changed()

    def center_dialog(self):
        """ダイアログを画面中央に配置"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")

    def on_auto_cleanup_changed(self):
        """自動削除設定変更時の処理"""
        enabled = self.auto_cleanup_var.get()
        state = "normal" if enabled else "disabled"
        self.max_files_spinbox.config(state=state)
        self.cleanup_days_spinbox.config(state=state)

    def update_log_info(self):
        """ログ情報を更新"""
        try:
            # ログファイルの一覧を取得
            log_files = glob.glob(os.path.join(LOG_DIR, "*.log"))
            log_count = len(log_files)
            
            # ログ総サイズを計算
            total_size = 0
            oldest_time = None
            
            for log_file in log_files:
                try:
                    size = os.path.getsize(log_file)
                    total_size += size
                    
                    # 最古のファイル時間を取得
                    mtime = os.path.getmtime(log_file)
                    if oldest_time is None or mtime < oldest_time:
                        oldest_time = mtime
                except:
                    continue
            
            # サイズを読みやすい形式に変換
            if total_size < 1024:
                size_str = f"{total_size} B"
            elif total_size < 1024 * 1024:
                size_str = f"{total_size / 1024:.1f} KB"
            else:
                size_str = f"{total_size / (1024 * 1024):.1f} MB"
            
            # 最古のログ日時を文字列に変換
            if oldest_time:
                import datetime
                oldest_str = datetime.datetime.fromtimestamp(oldest_time).strftime('%Y-%m-%d %H:%M:%S')
            else:
                oldest_str = "なし"
            
            # ラベルを更新
            self.log_count_label.config(text=f"ログファイル数: {log_count} 件")
            self.log_size_label.config(text=f"ログ総サイズ: {size_str}")
            self.oldest_log_label.config(text=f"最古のログ: {oldest_str}")
            
        except Exception as e:
            messagebox.showerror("エラー", f"ログ情報の取得に失敗しました: {str(e)}")

    def open_log_folder(self):
        """ログフォルダを開く"""
        try:
            import subprocess
            import platform
            
            if platform.system() == "Windows":
                os.startfile(LOG_DIR)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", LOG_DIR])
            else:  # Linux
                subprocess.run(["xdg-open", LOG_DIR])
        except Exception as e:
            messagebox.showerror("エラー", f"ログフォルダを開けませんでした: {str(e)}")

    def manual_cleanup(self):
        """手動でログ削除を実行"""
        result = messagebox.askyesno(
            "確認",
            "現在の設定に基づいてログファイルを削除しますか？",
            parent=self.dialog
        )
        
        if result:
            try:
                from ..utils.logger import logger
                
                # 設定値を一時的に適用
                max_files = int(self.max_files_var.get())
                cleanup_days = int(self.cleanup_days_var.get())
                
                deleted_count = logger.cleanup_logs_by_count(max_files)
                deleted_count += logger.cleanup_old_logs(cleanup_days)
                
                self.update_log_info()
                messagebox.showinfo("完了", f"{deleted_count} 件のログファイルを削除しました", parent=self.dialog)
                
            except Exception as e:
                messagebox.showerror("エラー", f"ログ削除に失敗しました: {str(e)}", parent=self.dialog)

    def delete_all_logs(self):
        """全ログを削除"""
        result = messagebox.askyesno(
            "警告",
            "すべてのログファイルを削除しますか？\nこの操作は元に戻せません。",
            parent=self.dialog
        )
        
        if result:
            try:
                log_files = glob.glob(os.path.join(LOG_DIR, "*.log"))
                deleted_count = 0
                
                for log_file in log_files:
                    try:
                        os.remove(log_file)
                        deleted_count += 1
                    except:
                        continue
                
                self.update_log_info()
                messagebox.showinfo("完了", f"{deleted_count} 件のログファイルを削除しました", parent=self.dialog)
                
            except Exception as e:
                messagebox.showerror("エラー", f"ログ削除に失敗しました: {str(e)}", parent=self.dialog)

    def save_settings(self):
        """設定を保存"""
        try:
            max_files = int(self.max_files_var.get())
            cleanup_days = int(self.cleanup_days_var.get())
            
            # 入力値の検証
            if max_files < 10 or max_files > 200:
                messagebox.showerror("エラー", "最大ログファイル数は10〜200の範囲で入力してください", parent=self.dialog)
                return
            
            if cleanup_days < 1 or cleanup_days > 365:
                messagebox.showerror("エラー", "ログ保持日数は1〜365の範囲で入力してください", parent=self.dialog)
                return
            
            # 設定を保存
            success = log_config.update_config(
                auto_cleanup_enabled=self.auto_cleanup_var.get(),
                max_log_files=max_files,
                cleanup_days=cleanup_days
            )
            
            if success:
                messagebox.showinfo("完了", "設定を保存しました", parent=self.dialog)
                self.dialog.destroy()
            else:
                messagebox.showerror("エラー", "設定の保存に失敗しました", parent=self.dialog)
                
        except ValueError:
            messagebox.showerror("エラー", "数値を正しく入力してください", parent=self.dialog)
        except Exception as e:
            messagebox.showerror("エラー", f"設定保存エラー: {str(e)}", parent=self.dialog)