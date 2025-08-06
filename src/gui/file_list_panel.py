"""
ファイルリストパネルモジュール
"""
import tkinter as tk
from tkinter import ttk, filedialog
import os

from ..utils.config import INPUT_DIR

# サポートする動画ファイル拡張子
VIDEO_EXTENSIONS = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.3gp', '.ts']
VIDEO_FILTER = " ".join([f"*{ext}" for ext in VIDEO_EXTENSIONS])


class FileListPanel(ttk.LabelFrame):
    def __init__(self, parent, selection_callback):
        super().__init__(parent, text="入力ファイル", padding=5)
        self.selection_callback = selection_callback
        self.files_to_convert = []
        self.create_widgets()

    def create_widgets(self):
        """ウィジェットを作成"""
        # ボタンフレーム
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(btn_frame, text="ファイル選択", command=self.select_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="フォルダ選択", command=self.select_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="クリア", command=self.clear_files).pack(side=tk.RIGHT, padx=5)

        # ファイルリストフレーム
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.file_listbox = tk.Listbox(list_frame)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # リストボックス選択イベントのバインド
        self.file_listbox.bind('<<ListboxSelect>>', self.on_file_select)

        # スクロールバー
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.file_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_listbox.config(yscrollcommand=scrollbar.set)

    def select_files(self):
        """ファイル選択ダイアログ"""
        filetypes = [
            ("動画ファイル", VIDEO_FILTER),
            ("すべてのファイル", "*.*")
        ]

        files = filedialog.askopenfilenames(
            title="変換する動画ファイルを選択",
            filetypes=filetypes,
            initialdir=INPUT_DIR
        )

        if files:
            self.add_files(files)

    def select_folder(self):
        """フォルダ選択ダイアログ"""
        folder = filedialog.askdirectory(
            title="動画ファイルが含まれるフォルダを選択",
            initialdir=INPUT_DIR
        )

        if folder:
            # フォルダ直下の動画ファイルのみを検索（サブフォルダは除外）
            video_files = []
            
            try:
                for file in os.listdir(folder):
                    file_path = os.path.join(folder, file)
                    # ファイル（ディレクトリではない）かつ、動画拡張子の場合のみ追加
                    if os.path.isfile(file_path) and any(file.lower().endswith(ext) for ext in VIDEO_EXTENSIONS):
                        video_files.append(file_path)
            except OSError as e:
                from tkinter import messagebox
                messagebox.showerror("エラー", f"フォルダの読み込みに失敗しました: {str(e)}")
                return

            if video_files:
                self.add_files(video_files)
            else:
                from tkinter import messagebox
                messagebox.showinfo("情報", "選択されたフォルダに動画ファイルが見つかりませんでした")

    def add_files(self, files):
        """ファイルをリストに追加"""
        count = 0
        first_new_index = None

        for file in files:
            # ファイルが存在し、まだリストにない場合のみ追加
            if os.path.exists(file) and file not in self.files_to_convert:
                self.files_to_convert.append(file)
                self.file_listbox.insert(tk.END, os.path.basename(file))

                if first_new_index is None:
                    first_new_index = len(self.files_to_convert) - 1
                count += 1

        if count > 0:
            # 最初に追加されたファイルを選択
            if first_new_index is not None:
                self.file_listbox.selection_clear(0, tk.END)
                self.file_listbox.selection_set(first_new_index)
                self.file_listbox.see(first_new_index)

            # コールバックを呼び出し（最初に追加されたファイルのインデックスを通知）
            self.selection_callback(self.files_to_convert, first_new_index)

    def clear_files(self):
        """ファイルリストをクリア"""
        self.files_to_convert.clear()
        self.file_listbox.delete(0, tk.END)
        self.selection_callback([], None)

    def on_file_select(self, event):
        """ファイルリストの選択が変更された時の処理"""
        try:
            selection = self.file_listbox.curselection()
            if selection and self.files_to_convert:
                # 選択されたインデックスを取得
                selected_index = selection[0]
                # 選択されたファイルとインデックスを通知
                self.selection_callback(self.files_to_convert, selected_index)
            else:
                # 選択なしの場合
                self.selection_callback(self.files_to_convert, None)
        except Exception as e:
            print(f"ファイル選択エラー: {str(e)}")

    def get_selected_files(self):
        """選択されているファイルのリストを取得"""
        return self.files_to_convert.copy()
