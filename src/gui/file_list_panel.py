"""
ファイルリストパネルモジュール
"""
import tkinter as tk
from tkinter import ttk, filedialog
import os
import platform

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
        self.setup_drag_and_drop()

    def create_widgets(self):
        """ウィジェットを作成"""
        # ボタンフレーム
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(btn_frame, text="ファイル選択", command=self.select_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="フォルダ選択", command=self.select_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="パス貼り付け", command=self.paste_paths).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="クリア", command=self.clear_files).pack(side=tk.RIGHT, padx=5)

        # ファイルリストフレーム
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.file_listbox = tk.Listbox(list_frame)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # リストボックス選択イベントのバインド
        self.file_listbox.bind('<<ListboxSelect>>', self.on_file_select)
        
        # キーボードショートカット
        self.file_listbox.bind('<Control-v>', lambda e: self.paste_paths())
        self.file_listbox.bind('<Delete>', lambda e: self.remove_selected())
        
        # フォーカス設定（キーボードイベントを受け取るため）
        self.file_listbox.focus_set()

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

    def paste_paths(self):
        """クリップボードからパスを貼り付け"""
        try:
            # クリップボードからテキストを取得
            clipboard_text = self.clipboard_get()
            
            if not clipboard_text.strip():
                from tkinter import messagebox
                messagebox.showinfo("情報", "クリップボードが空か、テキストデータがありません")
                return
            
            # 改行で分割してパスのリストを作成
            paths = [path.strip().strip('"\'') for path in clipboard_text.split('\n') if path.strip()]
            
            if not paths:
                from tkinter import messagebox
                messagebox.showinfo("情報", "有効なパスが見つかりませんでした")
                return
            
            # ドラッグアンドドロップと同じ処理を使用
            self._process_dropped_paths(paths)
            
        except tk.TclError:
            from tkinter import messagebox
            messagebox.showerror("エラー", "クリップボードからデータを取得できませんでした")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("エラー", f"パス貼り付け処理中にエラーが発生しました: {str(e)}")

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

    def remove_selected(self):
        """選択されたファイルをリストから削除"""
        try:
            selection = self.file_listbox.curselection()
            if not selection:
                from tkinter import messagebox
                messagebox.showinfo("情報", "削除するファイルを選択してください")
                return
            
            # 選択されたインデックスを取得（降順でソートして後ろから削除）
            selected_indices = sorted(selection, reverse=True)
            
            for index in selected_indices:
                if 0 <= index < len(self.files_to_convert):
                    # ファイルリストから削除
                    del self.files_to_convert[index]
                    # UIからも削除
                    self.file_listbox.delete(index)
            
            # 新しい選択を設定
            if self.files_to_convert:
                # 削除された位置に近い項目を選択
                new_selection = min(selected_indices[0] if selected_indices else 0, len(self.files_to_convert) - 1)
                self.file_listbox.selection_set(new_selection)
                self.file_listbox.see(new_selection)
                self.selection_callback(self.files_to_convert, new_selection)
            else:
                # リストが空になった場合
                self.selection_callback([], None)
                
        except Exception as e:
            print(f"ファイル削除エラー: {str(e)}")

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

    def setup_drag_and_drop(self):
        """ドラッグアンドドロップの設定"""
        if platform.system() == "Windows":
            # ウィンドウが完全に初期化された後に設定
            self.after_idle(self._setup_windows_drag_drop)
        else:
            # Windows以外では標準的なイベントバインディングのみ
            self._setup_basic_drop_visual()

    def _setup_windows_drag_drop(self):
        """Windows用ドラッグアンドドロップ設定"""
        try:
            # Windows APIを使用してドラッグアンドドロップを有効化
            import ctypes
            from ctypes import wintypes
            
            # ウィンドウが描画されるまで少し待つ
            self.file_listbox.update_idletasks()
            
            # ウィンドウハンドルを取得
            hwnd = self.file_listbox.winfo_id()
            if not hwnd:
                print("ウィンドウハンドルの取得に失敗")
                self._setup_basic_drop_visual()
                return
            
            # DragAcceptFiles APIを呼び出してドラッグアンドドロップを有効化
            ctypes.windll.shell32.DragAcceptFiles(hwnd, True)
            print(f"ドラッグアンドドロップを有効化しました (HWND: {hwnd})")
            
            # WM_DROPFILES メッセージを処理するためのフック
            self._original_wndproc = None
            self._setup_drop_handler(hwnd)
            
        except ImportError:
            # ctypesがない場合は基本的な視覚効果のみ
            print("ctypesが利用できません。基本視覚効果のみ有効化します")
            self._setup_basic_drop_visual()
        except Exception as e:
            print(f"ドラッグアンドドロップ設定エラー: {e}")
            self._setup_basic_drop_visual()

    def _setup_drop_handler(self, hwnd):
        """ドロップハンドラーの設定"""
        try:
            import ctypes
            from ctypes import wintypes
            
            # WndProcの型定義
            WNDPROC = ctypes.WINFUNCTYPE(wintypes.LPARAM, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
            
            def drop_wndproc(hwnd, msg, wparam, lparam):
                WM_DROPFILES = 0x0233
                if msg == WM_DROPFILES:
                    self._handle_dropped_files(wparam)
                    return 0
                # 元のウィンドウプロシージャを呼び出し
                if self._original_wndproc:
                    return ctypes.windll.user32.CallWindowProcW(self._original_wndproc, hwnd, msg, wparam, lparam)
                return ctypes.windll.user32.DefWindowProcW(hwnd, msg, wparam, lparam)
            
            # 新しいWndProcを設定
            self._drop_wndproc = drop_wndproc
            self._original_wndproc = ctypes.windll.user32.SetWindowLongPtrW(
                hwnd, -4,  # GWL_WNDPROC
                ctypes.cast(self._drop_wndproc, ctypes.c_void_p).value
            )
        except Exception as e:
            print(f"ドロップハンドラー設定エラー: {e}")

    def _handle_dropped_files(self, hdrop):
        """ドロップされたファイルを処理"""
        try:
            import ctypes
            from ctypes import wintypes
            
            # ドロップされたファイル数を取得
            file_count = ctypes.windll.shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
            
            dropped_paths = []
            for i in range(file_count):
                # ファイルパスの長さを取得
                path_length = ctypes.windll.shell32.DragQueryFileW(hdrop, i, None, 0)
                # バッファを確保してファイルパスを取得
                buffer = ctypes.create_unicode_buffer(path_length + 1)
                ctypes.windll.shell32.DragQueryFileW(hdrop, i, buffer, path_length + 1)
                dropped_paths.append(buffer.value)
            
            # ドロップ処理を終了
            ctypes.windll.shell32.DragFinish(hdrop)
            
            # ファイル処理を別スレッドで実行（UIをブロックしないため）
            self.after_idle(lambda: self._process_dropped_paths(dropped_paths))
            
        except Exception as e:
            print(f"ドロップファイル処理エラー: {e}")

    def _process_dropped_paths(self, paths):
        """ドロップされたパスを処理"""
        video_files = []
        
        for path in paths:
            if os.path.isfile(path):
                # ファイルの場合：動画拡張子をチェック
                if any(path.lower().endswith(ext) for ext in VIDEO_EXTENSIONS):
                    video_files.append(path)
            elif os.path.isdir(path):
                # フォルダの場合：中の動画ファイルを検索
                folder_files = self._get_video_files_from_folder(path)
                video_files.extend(folder_files)
        
        if video_files:
            self.add_files(video_files)
            print(f"ドラッグアンドドロップで{len(video_files)}個のファイルを追加しました")
        else:
            from tkinter import messagebox
            messagebox.showinfo("情報", "動画ファイルが見つかりませんでした")

    def _get_video_files_from_folder(self, folder_path):
        """フォルダから動画ファイルを取得（再帰的）"""
        video_files = []
        try:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if any(file.lower().endswith(ext) for ext in VIDEO_EXTENSIONS):
                        video_files.append(os.path.join(root, file))
        except OSError as e:
            print(f"フォルダスキャンエラー: {e}")
        return video_files

    def _setup_basic_drop_visual(self):
        """基本的なドロップ視覚効果（全プラットフォーム対応）"""
        # ドラッグオーバー時の視覚効果
        def on_drag_enter(event):
            self.file_listbox.configure(bg="#e6f3ff")
        
        def on_drag_leave(event):
            self.file_listbox.configure(bg="white")
        
        # イベントバインディング（限定的）
        self.file_listbox.bind("<Enter>", on_drag_enter)
        self.file_listbox.bind("<Leave>", on_drag_leave)
