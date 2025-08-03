"""
拡張設定ダイアログモジュール
"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from ..utils.extension_downloader import extension_downloader


class ExtensionSettingsDialog:
    def __init__(self, parent, on_extension_changed=None):
        self.parent = parent
        self.on_extension_changed = on_extension_changed
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("拡張設定・ダウンロード")
        self.dialog.geometry("600x400")
        self.dialog.resizable(True, True)
        
        # モーダルダイアログに設定
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 進行状況管理
        self.download_in_progress = False
        self.current_download = None
        
        self.create_widgets()
        self.update_status()
        
        # ダイアログを中央に配置
        self.center_dialog()

    def create_widgets(self):
        """ウィジェットを作成"""
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # タイトル
        title_label = ttk.Label(main_frame, text="拡張機能ダウンロード", font=("", 14, "bold"))
        title_label.pack(pady=(0, 15))

        # 説明
        desc_label = ttk.Label(
            main_frame,
            text="高品質スケーリングなどの追加機能に必要なファイルをダウンロードできます。",
            font=("", 10),
            foreground="gray"
        )
        desc_label.pack(pady=(0, 15))

        # 拡張機能リストフレーム
        list_frame = ttk.LabelFrame(main_frame, text="利用可能な拡張機能", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # ツリービュー（リスト表示）
        columns = ("name", "status", "size", "description")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="tree headings", height=8)
        
        # カラム設定
        self.tree.heading("#0", text="機能")
        self.tree.heading("name", text="名前")
        self.tree.heading("status", text="状態")
        self.tree.heading("size", text="サイズ")
        self.tree.heading("description", text="説明")
        
        self.tree.column("#0", width=100)
        self.tree.column("name", width=150)
        self.tree.column("status", width=80)
        self.tree.column("size", width=80)
        self.tree.column("description", width=200)
        
        # スクロールバー
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 進行状況表示
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.progress_label = ttk.Label(progress_frame, text="")
        self.progress_label.pack(anchor=tk.W)
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=400
        )
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        # 初期状態では非表示
        progress_frame.pack_forget()
        self.progress_frame = progress_frame

        # ボタンフレーム
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        # 左側ボタン
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side=tk.LEFT)

        self.download_button = ttk.Button(
            left_buttons,
            text="ダウンロード",
            command=self.download_selected,
            width=12
        )
        self.download_button.pack(side=tk.LEFT, padx=(0, 10))

        self.delete_button = ttk.Button(
            left_buttons,
            text="削除",
            command=self.delete_selected,
            width=12
        )
        self.delete_button.pack(side=tk.LEFT, padx=(0, 10))

        self.refresh_button = ttk.Button(
            left_buttons,
            text="更新",
            command=self.update_status,
            width=12
        )
        self.refresh_button.pack(side=tk.LEFT)

        # 右側ボタン
        ttk.Button(
            button_frame,
            text="閉じる",
            command=self.dialog.destroy,
            width=10
        ).pack(side=tk.RIGHT)

        # イベントバインディング
        self.tree.bind('<<TreeviewSelect>>', self.on_selection_changed)
        self.tree.bind('<Double-1>', self.on_double_click)

    def center_dialog(self):
        """ダイアログを画面中央に配置"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")

    def update_status(self):
        """拡張機能のステータスを更新"""
        # 既存アイテムをクリア
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 拡張機能リストを取得して表示
        extensions = extension_downloader.get_all_downloads()
        
        for key, info in extensions.items():
            downloaded = extension_downloader.is_downloaded(key)
            status = "インストール済み" if downloaded else "未インストール"
            
            if downloaded:
                size = extension_downloader.get_file_size(key)
                size_str = self.format_file_size(size)
            else:
                size_str = f"~{self.format_file_size(info.get('size', 0))}"
            
            # ツリーアイテムを追加
            self.tree.insert(
                "",
                tk.END,
                iid=key,
                text=info["required_for"],
                values=(
                    info["name"],
                    status,
                    size_str,
                    info["description"]
                ),
                tags=("downloaded" if downloaded else "not_downloaded",)
            )

        # タグ別の色設定
        self.tree.tag_configure("downloaded", foreground="green")
        self.tree.tag_configure("not_downloaded", foreground="blue")

    def format_file_size(self, size_bytes):
        """ファイルサイズを読みやすい形式に変換"""
        if size_bytes == 0:
            return "0 B"
        
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    def on_selection_changed(self, event):
        """選択変更時の処理"""
        self.update_button_states()

    def on_double_click(self, event):
        """ダブルクリック時の処理"""
        selected = self.tree.selection()
        if selected and not self.download_in_progress:
            key = selected[0]
            if not extension_downloader.is_downloaded(key):
                self.download_file(key)

    def update_button_states(self):
        """ボタンの有効/無効状態を更新"""
        selected = self.tree.selection()
        
        if not selected or self.download_in_progress:
            self.download_button.config(state="disabled")
            self.delete_button.config(state="disabled")
            return
        
        key = selected[0]
        downloaded = extension_downloader.is_downloaded(key)
        
        self.download_button.config(state="disabled" if downloaded else "normal")
        self.delete_button.config(state="normal" if downloaded else "disabled")

    def download_selected(self):
        """選択された拡張機能をダウンロード"""
        selected = self.tree.selection()
        if selected:
            key = selected[0]
            self.download_file(key)

    def delete_selected(self):
        """選択された拡張機能を削除"""
        selected = self.tree.selection()
        if not selected:
            return
        
        key = selected[0]
        info = extension_downloader.get_download_info(key)
        
        result = messagebox.askyesno(
            "削除確認",
            f"「{info['name']}」を削除しますか？\n\n"
            f"削除後は{info['required_for']}が使用できなくなります。",
            parent=self.dialog
        )
        
        if result:
            try:
                extension_downloader.delete_file(key)
                self.update_status()
                # 拡張機能変更を通知
                if self.on_extension_changed:
                    self.on_extension_changed()
                messagebox.showinfo("完了", f"「{info['name']}」を削除しました。", parent=self.dialog)
            except Exception as e:
                messagebox.showerror("エラー", f"削除に失敗しました: {str(e)}", parent=self.dialog)

    def download_file(self, key):
        """ファイルをダウンロード"""
        if self.download_in_progress:
            return
        
        info = extension_downloader.get_download_info(key)
        if not info:
            return

        # ダウンロード確認
        result = messagebox.askyesno(
            "ダウンロード確認",
            f"「{info['name']}」をダウンロードしますか？\n\n"
            f"サイズ: 約{self.format_file_size(info.get('size', 0))}\n"
            f"用途: {info['required_for']}",
            parent=self.dialog
        )
        
        if not result:
            return

        # UI状態を更新
        self.download_in_progress = True
        self.current_download = key
        self.progress_frame.pack(fill=tk.X, pady=(0, 15))
        self.update_button_states()
        
        # プログレス初期化
        self.progress_bar.config(value=0)
        self.progress_label.config(text=f"「{info['name']}」をダウンロード中...")

        # バックグラウンドでダウンロード実行
        def download_thread():
            try:
                def progress_callback(current, total, percent):
                    # UIスレッドで進行状況を更新
                    self.dialog.after(0, lambda: self.update_progress(current, total, percent))
                
                # ダウンロード実行
                file_path = extension_downloader.download_file(key, progress_callback)
                
                # 成功時の処理
                self.dialog.after(0, lambda: self.download_completed(key, file_path, True))
                
            except Exception as e:
                # エラー時の処理
                self.dialog.after(0, lambda: self.download_completed(key, None, False, str(e)))

        thread = threading.Thread(target=download_thread, daemon=True)
        thread.start()

    def update_progress(self, current, total, percent):
        """進行状況を更新"""
        self.progress_bar.config(value=percent)
        
        if total > 0:
            current_str = self.format_file_size(current)
            total_str = self.format_file_size(total)
            self.progress_label.config(
                text=f"ダウンロード中... {current_str} / {total_str} ({percent}%)"
            )
        else:
            self.progress_label.config(text=f"ダウンロード中... {percent}%")

    def download_completed(self, key, file_path, success, error_msg=None):
        """ダウンロード完了処理"""
        self.download_in_progress = False
        self.current_download = None
        self.progress_frame.pack_forget()
        
        info = extension_downloader.get_download_info(key)
        
        if success:
            self.update_status()
            # 拡張機能変更を通知
            if self.on_extension_changed:
                self.on_extension_changed()
            messagebox.showinfo(
                "ダウンロード完了",
                f"「{info['name']}」のダウンロードが完了しました。\n\n"
                f"これで{info['required_for']}を使用できます。",
                parent=self.dialog
            )
        else:
            messagebox.showerror(
                "ダウンロード失敗",
                f"「{info['name']}」のダウンロードに失敗しました。\n\n"
                f"エラー: {error_msg}",
                parent=self.dialog
            )
        
        self.update_button_states()