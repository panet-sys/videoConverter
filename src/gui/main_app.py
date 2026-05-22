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
        self.selected_file_index = None  # 単体モード用の選択ファイルインデックス
        self.current_video_info = None
        self.batch_conversion_settings = None  # バッチ処理用固定設定
        self.conversion_queue = []  # (input_file, format) タプルのキュー
        self.current_queue_index = 0
        
        # 圧縮結果集計用
        self.conversion_stats = {
            'total_original_size': 0,
            'total_output_size': 0,
            'processed_files': 0
        }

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
        tools_menu.add_command(label="プリセットを管理...", command=self.open_preset_manager)
        tools_menu.add_separator()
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
        # TkinterDnD.Tk()インスタンスを渡してD&D機能を有効化
        self.file_list_panel = FileListPanel(top_frame, self.on_file_select, tk_root=self.root)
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
        self.progress_panel = ProgressPanel(main_frame, self.start_conversion, self.cancel_conversion, self.on_mode_changed)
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

    def on_file_select(self, selected_files, selected_index=None):
        """ファイル選択時の処理"""
        self.files_to_convert = selected_files
        self.selected_file_index = selected_index if selected_index is not None else (0 if selected_files else None)

        # バッチ処理中は情報パネルの更新をスキップ（処理への影響を防ぐ）
        if hasattr(self, 'batch_conversion_settings') and self.batch_conversion_settings is not None:
            return

        # 選択されたファイルがある場合
        if selected_files:
            # モードに応じて情報表示を切り替え
            is_batch_mode = self.progress_panel.get_batch_mode()
            if is_batch_mode:
                # バッチモード: 常に全ファイルの総合情報を表示（選択に関係なく）
                self.info_panel.display_batch_info(selected_files)
            else:
                # 単体モード: 選択されたファイルの詳細情報を表示
                if self.selected_file_index is not None and 0 <= self.selected_file_index < len(selected_files):
                    target_file = selected_files[self.selected_file_index]
                else:
                    target_file = selected_files[0]  # フォールバック
                self.display_video_info(target_file)
            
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
            # デバッグ用ログ
            filename = os.path.basename(file_path)
            self.add_log(f"ファイル情報を取得中: {filename}", "DEBUG")
            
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


        except Exception as e:
            self.add_log(f"動画情報表示エラー: {str(e)}", "ERROR")

    def on_setting_changed(self, event=None):
        """設定変更時のハンドラー"""
        # 設定変更時の処理（必要に応じて追加）
        pass

    def on_mode_changed(self, is_batch_mode):
        """変換モードが変更された時のハンドラー"""
        # 情報パネルのモードを更新
        self.info_panel.set_batch_mode(is_batch_mode)
        
        # バッチ処理中は情報パネルの更新をスキップ（処理への影響を防ぐ）
        if hasattr(self, 'batch_conversion_settings') and self.batch_conversion_settings is not None:
            return
        
        # ファイル情報を再表示
        if self.files_to_convert:
            if is_batch_mode:
                # バッチモード: 常に全ファイルの総合情報を表示（選択に関係なく）
                self.info_panel.display_batch_info(self.files_to_convert)
            else:
                # 単体モード: 選択されたファイルの詳細情報を表示
                if self.selected_file_index is not None and 0 <= self.selected_file_index < len(self.files_to_convert):
                    target_file = self.files_to_convert[self.selected_file_index]
                    self.display_video_info(target_file)
                else:
                    # フォールバック
                    self.display_video_info(self.files_to_convert[0])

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

        # バッチモードかどうかを確認
        is_batch_mode = self.progress_panel.get_batch_mode()

        # 単体モードで選択されたファイルがない場合
        if not is_batch_mode and self.selected_file_index is None:
            messagebox.showwarning("警告", "単体モードではファイルを選択してください")
            return

        # 変換開始時点の設定を保存（バッチ処理中の変更を防ぐ）
        self.batch_conversion_settings = self.settings_panel.get_settings()
        selected_formats = self.batch_conversion_settings.get('formats', [])

        if not selected_formats:
            messagebox.showwarning("警告", "出力形式を1つ以上選択してください")
            return

        # 変換対象ファイルを決定
        if is_batch_mode:
            target_files = self.files_to_convert.copy()
        else:
            if self.selected_file_index is not None and 0 <= self.selected_file_index < len(self.files_to_convert):
                target_files = [self.files_to_convert[self.selected_file_index]]
            else:
                messagebox.showerror("エラー", "選択されたファイルが無効です")
                return

        # (ファイル, フォーマット) のキューを構築
        self.conversion_queue = [(f, fmt) for f in target_files for fmt in selected_formats]
        self.current_queue_index = 0

        # UIの状態を変更
        self.progress_panel.start_conversion()

        # 圧縮統計をリセット
        self.conversion_stats = {
            'total_original_size': 0,
            'processed_files': 0,
            'counted_input_files': set(),
            'format_stats': {}  # format → {'output_size': int, 'file_count': int}
        }

        total = len(self.conversion_queue)
        self.add_log(f"変換開始: {len(target_files)}ファイル × {len(selected_formats)}形式 = {total}件")

        self.convert_next_in_queue()

    def convert_next_in_queue(self):
        """キューの次の変換を実行"""
        if self.current_queue_index >= len(self.conversion_queue):
            self.progress_panel.complete_conversion()
            self.add_log("すべての変換が完了しました")
            self.batch_conversion_settings = None
            self.show_compression_results()
            return

        input_file, output_format = self.conversion_queue[self.current_queue_index]
        settings = self.batch_conversion_settings
        total = len(self.conversion_queue)
        queue_pos = self.current_queue_index + 1

        # ステータス更新
        fname = os.path.basename(input_file)
        status_text = f"[{queue_pos}/{total}] {fname} → {output_format}"
        self.progress_panel.set_conversion_status(status_text)
        self.add_log(f"変換 {queue_pos}/{total}: {fname} → {output_format}")

        # 現在処理中のファイル情報を表示
        try:
            original_size = os.path.getsize(input_file) if os.path.exists(input_file) else None
            self.info_panel.display_processing_file(
                input_file,
                self.current_queue_index,
                total,
                original_size
            )
        except Exception as e:
            self.add_log(f"処理ファイル情報表示エラー: {str(e)}", "WARNING")

        # 出力ファイル名を生成
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        ext_map = {'webm': '.webm', 'mp4': '.mp4', 'webp': '.webp', 'hls': '.m3u8'}
        extension = ext_map.get(output_format.lower(), '.out')
        output_file = os.path.join(settings['output_dir'], f"{base_name}{extension}")

        # 変換開始
        self.conversion_thread = VideoConverter.convert_video(
            input_file, output_file,
            size=settings['size'],
            bitrate=settings['bitrate'],
            quality=settings['quality'],
            keep_aspect=settings['keep_aspect'],
            output_format=output_format,
            audio_bitrate=settings['audio_bitrate'],
            audio_channels=settings['audio_channels'],
            scaling_mode=settings['scaling_mode'],
            webp_preset=settings['webp_preset'],
            fps=settings.get('fps', '元のまま'),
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

            # ファイルサイズを集計
            try:
                input_file, output_format = self.conversion_queue[self.current_queue_index]

                # HLSは .m3u8 + セグメント .ts ファイルの合算
                if output_format.upper() == 'HLS' and output_file:
                    out_dir = os.path.dirname(output_file)
                    base = os.path.splitext(os.path.basename(output_file))[0]
                    output_size = os.path.getsize(output_file) if os.path.exists(output_file) else 0
                    if os.path.exists(out_dir):
                        for f in os.listdir(out_dir):
                            if f.startswith(base + '_') and f.endswith('.ts'):
                                output_size += os.path.getsize(os.path.join(out_dir, f))
                else:
                    output_size = os.path.getsize(output_file) if os.path.exists(output_file) else 0

                # 同一入力ファイルのサイズは1回だけ加算（複数フォーマット出力時の重複防止）
                if input_file not in self.conversion_stats['counted_input_files']:
                    original_size = os.path.getsize(input_file) if os.path.exists(input_file) else 0
                    self.conversion_stats['total_original_size'] += original_size
                    self.conversion_stats['counted_input_files'].add(input_file)

                # フォーマット別に集計
                fmt_key = output_format.upper()
                if fmt_key not in self.conversion_stats['format_stats']:
                    self.conversion_stats['format_stats'][fmt_key] = {'output_size': 0, 'file_count': 0}
                self.conversion_stats['format_stats'][fmt_key]['output_size'] += output_size
                self.conversion_stats['format_stats'][fmt_key]['file_count'] += 1

                self.conversion_stats['processed_files'] += 1

                # 個別変換完了情報を表示
                self.info_panel.display_conversion_complete(
                    input_file, output_file,
                    self.current_queue_index,
                    len(self.conversion_queue)
                )

            except Exception as e:
                self.add_log(f"ファイルサイズ集計エラー: {str(e)}", "WARNING")

            # 次のキューアイテムへ
            self.current_queue_index += 1
            self.root.after(1000, self.convert_next_in_queue)
        else:
            self.add_log(f"変換エラー: {message}", "ERROR")
            self.batch_conversion_settings = None
            self.progress_panel.complete_conversion()

    def cancel_conversion(self):
        """変換キャンセル"""
        from ..converter.video_converter import VideoConverter

        VideoConverter.cancel_conversion()
        self.add_log("変換をキャンセルしました")
        self.batch_conversion_settings = None
        self.conversion_queue = []
        self.progress_panel.complete_conversion()

    def show_compression_results(self):
        """圧縮結果を表示"""
        if self.conversion_stats['processed_files'] > 0 and self.conversion_stats['total_original_size'] > 0:
            self.info_panel.display_compression_results(self.conversion_stats)

    def on_closing(self):
        """アプリケーション終了時の処理"""
        try:
            # 実行中の変換があればキャンセル
            if self.conversion_thread and self.conversion_thread.is_alive():
                VideoConverter.cancel_conversion()
                self.add_log("アプリケーション終了のため変換をキャンセルしました")
            
            # バックグラウンドプロセス終了とクリーンアップ
            self.cleanup_on_exit()
            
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

    def open_preset_manager(self):
        """プリセット管理ダイアログを開く"""
        from .preset_manager_dialog import PresetManagerDialog

        def on_close():
            self.settings_panel.update_preset_list()

        PresetManagerDialog(self.root, self.settings_panel.preset_manager, on_close_callback=on_close)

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
            self.add_log("拡張機能状態を確認しました")
        except Exception as e:
            self.add_log(f"拡張機能確認エラー: {e}", "ERROR")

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
        """一時ファイルのクリーンアップ（起動時）"""
        try:
            # tempファイルのクリーンアップ（起動時処理）
            import tempfile
            temp_dir = tempfile.gettempdir()
            
            # アプリケーション関連の一時ファイルをクリーンアップ
            temp_pattern = "video_converter_temp_*"
            
            for temp_file in os.listdir(temp_dir):
                if temp_file.startswith("video_converter_temp_"):
                    temp_path = os.path.join(temp_dir, temp_file)
                    try:
                        if os.path.isfile(temp_path):
                            os.remove(temp_path)
                            logger.log(f"一時ファイルを削除: {temp_file}", "DEBUG")
                    except Exception as e:
                        # 使用中の場合は無視
                        pass
                        
        except Exception as e:
            logger.log(f"クリーンアップ処理エラー: {e}", "WARNING")
            
    def cleanup_on_exit(self):
        """アプリケーション終了時のクリーンアップ"""
        try:
            # バックグラウンドプロセスの終了処理
            self.terminate_background_processes()
            
            # 一時ファイルのクリーンアップ
            import tempfile
            temp_dir = tempfile.gettempdir()
            
            for temp_file in os.listdir(temp_dir):
                if temp_file.startswith("video_converter_temp_"):
                    temp_path = os.path.join(temp_dir, temp_file)
                    try:
                        if os.path.isfile(temp_path):
                            os.remove(temp_path)
                    except Exception:
                        # 削除できない場合は無視
                        pass
                        
        except Exception as e:
            logger.log(f"終了時クリーンアップエラー: {e}", "WARNING")
            
    def terminate_background_processes(self):
        """バックグラウンドプロセスの終了処理"""
        try:
            # VideoConverterの現在実行中プロセスをキャンセル
            from ..converter.video_converter import VideoConverter
            
            if VideoConverter._current_process:
                logger.log("実行中の変換プロセスを終了します", "INFO")
                VideoConverter._cancel_flag = True
                
                try:
                    VideoConverter._current_process.terminate()
                    # プロセス終了を少し待つ
                    import time
                    time.sleep(0.5)
                    
                    # まだ生きている場合は強制終了
                    if VideoConverter._current_process.poll() is None:
                        VideoConverter._current_process.kill()
                        logger.log("変換プロセスを強制終了しました", "INFO")
                except Exception as e:
                    logger.log(f"プロセス終了エラー: {e}", "WARNING")
                    
        except Exception as e:
            logger.log(f"バックグラウンドプロセス終了エラー: {e}", "WARNING")
