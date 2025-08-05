"""
メインアプリケーションウィンドウモジュール
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

from .info_panel import InfoPanel
from .settings_panel import SettingsPanel
from .file_list_panel import FileListPanel
from .log_panel import LogPanel
from .progress_panel import ProgressPanel
from ..converter.ffmpeg_manager import FFmpegManager
from ..converter.video_converter import VideoConverter
from ..utils.config import INPUT_DIR
from ..utils.logger import logger


class MainApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("動画変換ツール (WebM/MP4)")
        self.root.geometry("1000x700")
        self.root.minsize(900, 650)

        self.conversion_thread = None
        self.files_to_convert = []
        self.current_file_index = 0
        self.current_video_info = None

        # ロガーにGUIコールバックを設定
        logger.set_gui_callback(self.add_log)

        self.create_menu()
        self.create_widgets()
        self.setup_initial_state()
        
        # クリーンアップ処理
        self.cleanup_temporary_files()
        
        # 終了時処理を設定
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_menu(self):
        """メニューバーを作成"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # ツールメニュー
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="ツール", menu=tools_menu)
        tools_menu.add_command(label="ログ管理設定", command=self.open_log_settings)
        tools_menu.add_separator()
        # tools_menu.add_command(label="拡張機能ダウンロード", command=self.open_extension_settings)  # 一時無効化
        tools_menu.add_separator()
        tools_menu.add_command(label="ログフォルダを開く", command=self.open_log_folder)

    def create_widgets(self):
        """ウィジェットを作成"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 上部の横並びフレーム（入力ファイル | 情報表示）
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # ファイルリストパネル（左側）
        self.file_list_panel = FileListPanel(top_frame, self.on_file_select)
        self.file_list_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # 情報表示パネル（右側）
        info_container = ttk.Frame(top_frame)
        info_container.pack(side=tk.RIGHT, fill=tk.Y, expand=False, padx=(5, 0))
        info_container.pack_propagate(False)
        info_container.config(width=380, height=1)

        self.info_panel = InfoPanel(info_container)
        self.info_panel.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        # ログパネル（設定パネルより先に初期化）
        self.log_panel = LogPanel(main_frame)
        self.log_panel.pack(fill=tk.X, padx=5, pady=5)

        # 設定パネル（ログパネル初期化後）
        self.settings_panel = SettingsPanel(main_frame, self.on_setting_changed)
        self.settings_panel.pack(fill=tk.X, padx=5, pady=5)
        
        # 起動時に拡張機能状態をリフレッシュ
        self.root.after(500, self.refresh_extension_states)

        # 進捗パネル
        self.progress_panel = ProgressPanel(main_frame, self.start_conversion, self.cancel_conversion)
        self.progress_panel.pack(fill=tk.X, padx=5, pady=(5, 10))

    def setup_initial_state(self):
        """初期状態の設定"""
        # 起動時にログファイルをクリア
        logger.clear_log_file()

        # ログパネルもクリア
        if hasattr(self, 'log_panel'):
            self.log_panel.clear_log()

        # アプリケーション起動ログ
        logger.log("動画変換ツール (WebM/MP4) を起動しました")

        # FFmpegの確認
        if not FFmpegManager.check_ffmpeg():
            logger.log("FFmpegが見つかりません")
            self.show_ffmpeg_download_dialog()
        else:
            logger.log(f"FFmpegを検出")

    def on_file_select(self, selected_files):
        """ファイル選択時の処理"""
        self.files_to_convert = selected_files

        # 選択されたファイルがある場合は最初のファイルの情報を表示
        if selected_files:
            first_file = selected_files[0]
            self.display_video_info(first_file)
            # 変換ボタンを有効化
            self.progress_panel.enable_convert_button()
        else:
            # ファイルがない場合は情報をクリア
            self.info_panel.clear_info()
            # 変換ボタンを無効化
            self.progress_panel.disable_convert_button()

    def display_video_info(self, file_path):
        """選択されたファイルの動画情報を表示"""
        try:
            # 動画情報を取得
            self.current_video_info = FFmpegManager.get_video_info(file_path)

            # 情報パネルに表示
            self.info_panel.display_video_info(file_path, self.current_video_info)

            # 解像度制限を適用（アップスケーリング防止）
            if self.current_video_info and 'width' in self.current_video_info and 'height' in self.current_video_info:
                self.settings_panel.apply_resolution_limits(
                    self.current_video_info['width'],
                    self.current_video_info['height']
                )

            # サイズ予測を更新
            self.update_estimated_size()

        except Exception as e:
            self.add_log(f"動画情報表示エラー: {str(e)}", "ERROR")

    def update_estimated_size(self):
        """ファイルサイズの予測を更新"""
        if not self.current_video_info or not self.files_to_convert:
            return

        try:
            # 現在の設定を取得
            settings = self.settings_panel.get_settings()

            # 元ファイルサイズを取得
            current_file = self.files_to_convert[0] if self.files_to_convert else None
            original_file_size = 0
            if current_file and os.path.exists(current_file):
                original_file_size = os.path.getsize(current_file)

            # サイズ予測を更新
            self.info_panel.update_size_estimation(
                self.current_video_info, settings, original_file_size
            )

        except Exception as e:
            self.add_log(f"サイズ予測エラー: {str(e)}", "ERROR")

    def on_setting_changed(self, event=None):
        """設定変更時のハンドラー"""
        # 少し遅延させて確実に値が更新されてから計算
        self.root.after(50, self.update_estimated_size)

    def add_log(self, message, level="INFO"):
        """ログメッセージを追加"""
        self.log_panel.add_log(message, level)

    def show_ffmpeg_download_dialog(self):
        """FFmpegのダウンロード確認ダイアログ"""
        response = messagebox.askyesno(
            "FFmpegのダウンロード",
            "動画変換に必要なFFmpegがインストールされていません。\nダウンロードしますか？"
        )

        if response:
            self.download_ffmpeg()
        else:
            messagebox.showwarning(
                "警告",
                "FFmpegがないと動画変換ができません。"
            )

    def download_ffmpeg(self):
        """FFmpegをダウンロード"""
        # ダウンロードダイアログ
        download_window = tk.Toplevel(self.root)
        download_window.title("FFmpegをダウンロード中")
        download_window.geometry("300x100")
        download_window.resizable(False, False)
        download_window.transient(self.root)
        download_window.grab_set()

        ttk.Label(download_window, text="FFmpegをダウンロードしています...").pack(pady=10)

        progress = ttk.Progressbar(download_window, orient="horizontal", length=250, mode='indeterminate')
        progress.pack(pady=10)
        progress.start()

        def on_download_complete(success, message):
            progress.stop()
            download_window.destroy()

            if success:
                messagebox.showinfo("完了", message)
                self.add_log("FFmpegのインストールが完了しました")
            else:
                messagebox.showerror("エラー", message)
                self.add_log(f"FFmpegのインストールに失敗: {message}", "ERROR")

        # ダウンロード開始
        FFmpegManager.download_ffmpeg(None, on_download_complete)

    def start_conversion(self):
        """変換開始"""
        if not self.files_to_convert:
            messagebox.showwarning("警告", "変換するファイルが選択されていません")
            return

        # UIの状態を変更
        self.progress_panel.start_conversion()

        # 変換処理を開始
        self.current_file_index = 0
        self.convert_next_file()

    def convert_next_file(self):
        """次のファイルを変換"""
        if self.current_file_index >= len(self.files_to_convert):
            # すべてのファイルの変換が完了
            self.progress_panel.complete_conversion()
            self.add_log("すべてのファイルの変換が完了しました")
            return

        input_file = self.files_to_convert[self.current_file_index]
        settings = self.settings_panel.get_settings()

        # 出力ファイル名を生成
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_format_lower = settings['format'].lower()
        if output_format_lower == "webm":
            extension = ".webm"
        elif output_format_lower == "mp4":
            extension = ".mp4"
        elif output_format_lower == "webp":
            extension = ".webp"
        elif output_format_lower == "hls":
            extension = ".m3u8"
        else:
            extension = ".out"
        output_file = os.path.join(settings['output_dir'], f"{base_name}{extension}")

        # 変換開始
        self.conversion_thread = VideoConverter.convert_video(
            input_file, output_file,
            size=settings['size'],
            bitrate=settings['bitrate'],
            quality=settings['quality'],
            keep_aspect=settings['keep_aspect'],
            output_format=settings['format'],
            audio_bitrate=settings['audio_bitrate'],
            audio_channels=settings['audio_channels'],
            scaling_mode=settings['scaling_mode'],
            webp_preset=settings['webp_preset'],
            progress_callback=self.on_progress_update,
            completion_callback=self.on_conversion_complete
        )

    def on_progress_update(self, progress):
        """プログレス更新"""
        self.progress_panel.update_progress(progress)

    def on_conversion_complete(self, success, message, output_file):
        """変換完了時の処理"""
        if success:
            self.add_log(f"変換完了: {output_file}")
            # 次のファイルに進む
            self.current_file_index += 1
            self.convert_next_file()
        else:
            self.add_log(f"変換エラー: {message}", "ERROR")
            self.progress_panel.complete_conversion()

    def cancel_conversion(self):
        """変換キャンセル"""
        from ..converter.video_converter import VideoConverter
        
        VideoConverter.cancel_conversion()
        self.add_log("変換をキャンセルしました")
        self.progress_panel.complete_conversion()

    def on_closing(self):
        """アプリケーション終了時の処理"""
        try:
            # 実行中の変換があればキャンセル
            if self.conversion_thread and self.conversion_thread.is_alive():
                VideoConverter.cancel_conversion()
                self.add_log("アプリケーション終了のため変換をキャンセルしました")
            
            # セッションログを保存
            saved_log = logger.save_session_log()
            if saved_log:
                print(f"セッションログを保存しました: {saved_log}")
            
            # 設定に基づく自動ログクリーンアップ
            logger.auto_cleanup_logs()
            
        except Exception as e:
            print(f"終了処理エラー: {e}")
        finally:
            # アプリケーション終了
            self.root.destroy()

    def open_log_settings(self):
        """ログ管理設定ダイアログを開く"""
        try:
            from .log_settings_dialog import LogSettingsDialog
            LogSettingsDialog(self.root)
        except Exception as e:
            messagebox.showerror("エラー", f"ログ設定画面を開けませんでした: {str(e)}")

    def open_extension_settings(self):
        """拡張機能設定ダイアログを開く"""
        try:
            from .extension_settings_dialog import ExtensionSettingsDialog
            dialog = ExtensionSettingsDialog(self.root, on_extension_changed=self.on_extension_changed)
        except Exception as e:
            messagebox.showerror("エラー", f"拡張機能設定画面を開けませんでした: {str(e)}")
    
    def on_extension_changed(self):
        """拡張機能の状態が変更された時の処理"""
        try:
            # 設定パネルのスケーリングオプションをリフレッシュ
            if hasattr(self, 'settings_panel'):
                self.settings_panel.refresh_scaling_options()
            self.add_log("拡張機能の状態が更新されました")
        except Exception as e:
            self.add_log(f"拡張機能状態更新エラー: {e}", "ERROR")
    
    def refresh_extension_states(self):
        """起動時の拡張機能状態リフレッシュ"""
        try:
            # 設定パネルのスケーリングオプションをリフレッシュ
            if hasattr(self, 'settings_panel'):
                self.settings_panel.refresh_scaling_options()
            self.add_log("起動時拡張機能状態を確認しました")
        except Exception as e:
            self.add_log(f"起動時拡張機能確認エラー: {e}", "ERROR")

    def open_log_folder(self):
        """ログフォルダを開く"""
        try:
            import subprocess
            import platform
            from ..utils.config import LOG_DIR
            
            if platform.system() == "Windows":
                os.startfile(LOG_DIR)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", LOG_DIR])
            else:  # Linux
                subprocess.run(["xdg-open", LOG_DIR])
        except Exception as e:
            messagebox.showerror("エラー", f"ログフォルダを開けませんでした: {str(e)}")

    def cleanup_temporary_files(self):
        """一時ファイルのクリーンアップ"""
        try:
            # アプリケーションのルートディレクトリを取得
            import sys
            if getattr(sys, 'frozen', False):
                # EXE版の場合
                app_dir = os.path.dirname(sys.executable)
            else:
                # 通常のPython実行の場合
                app_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            
            # nulファイルが存在する場合は削除
            nul_file = os.path.join(app_dir, 'nul')
            if os.path.exists(nul_file):
                try:
                    os.remove(nul_file)
                    logger.log("一時ファイル 'nul' を削除しました", "INFO")
                except Exception as e:
                    logger.log(f"一時ファイル削除エラー: {e}", "WARNING")
                    
        except Exception as e:
            logger.log(f"クリーンアップ処理エラー: {e}", "WARNING")
