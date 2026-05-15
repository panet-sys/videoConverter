"""
情報表示パネルモジュール
"""
import tkinter as tk
from tkinter import ttk
import os



class InfoPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="選択されたファイル情報", padding=5)
        self.is_batch_mode = False  # デフォルトは単体モード
        self.create_widgets()
        self.clear_info()

    def create_widgets(self):
        """ウィジェットを作成"""
        # ファイル名表示
        self.file_name_var = tk.StringVar()
        ttk.Label(self, textvariable=self.file_name_var, font=("TkDefaultFont", 9, "bold")).pack(anchor="w", padx=5, pady=2)

        # 動画情報フレーム
        video_info_frame = ttk.Frame(self)
        video_info_frame.pack(fill=tk.X, padx=5, pady=2)

        # サイズ情報
        self.size_info_frame = ttk.Frame(video_info_frame)
        self.size_info_frame.pack(fill=tk.X, pady=1)
        self.size_info_var = tk.StringVar()
        ttk.Label(self.size_info_frame, textvariable=self.size_info_var).pack(anchor="w")

        # 再生時間情報
        self.duration_info_frame = ttk.Frame(video_info_frame)
        self.duration_info_frame.pack(fill=tk.X, pady=1)
        self.duration_info_var = tk.StringVar()
        ttk.Label(self.duration_info_frame, textvariable=self.duration_info_var).pack(anchor="w")

        # ビットレート情報
        self.bitrate_info_frame = ttk.Frame(video_info_frame)
        self.bitrate_info_frame.pack(fill=tk.X, pady=1)
        self.bitrate_info_var = tk.StringVar()
        ttk.Label(self.bitrate_info_frame, textvariable=self.bitrate_info_var).pack(anchor="w")

        # 音声情報
        self.audio_info_frame = ttk.Frame(video_info_frame)
        self.audio_info_frame.pack(fill=tk.X, pady=1)
        self.audio_info_var = tk.StringVar()
        ttk.Label(self.audio_info_frame, textvariable=self.audio_info_var).pack(anchor="w")

        # ファイルサイズ情報
        self.file_size_frame = ttk.Frame(video_info_frame)
        self.file_size_frame.pack(fill=tk.X, pady=1)
        self.file_size_var = tk.StringVar()
        ttk.Label(self.file_size_frame, textvariable=self.file_size_var).pack(anchor="w")

        # 区切り線
        ttk.Separator(self, orient='horizontal').pack(fill=tk.X, padx=5, pady=5)

        # 圧縮結果
        self.compression_results_label = ttk.Label(self, text="変換結果", font=("TkDefaultFont", 9, "bold"))
        self.compression_results_var = tk.StringVar()
        self.compression_results_display = ttk.Label(self, textvariable=self.compression_results_var, foreground="green", font=("TkDefaultFont", 8))
        
        # 初期状態では非表示
        self.compression_results_label.pack_forget()
        self.compression_results_display.pack_forget()

    def display_video_info(self, file_path, video_info):
        """動画情報を表示"""
        try:
            filename = os.path.basename(file_path)
            self.file_name_var.set(f"ファイル: {filename}")

            # サイズ・FPS・コーデック
            if video_info['width'] > 0 and video_info['height'] > 0:
                size_text = f"映像: {video_info['width']}x{video_info['height']}px"
                if video_info.get('fps'):
                    size_text += f"  {video_info['fps']:.1f}fps"
                if video_info.get('codec'):
                    size_text += f"  [{video_info['codec']}]"
                self.size_info_var.set(size_text)
                self.size_info_frame.pack(fill=tk.X, pady=1)
            else:
                self.size_info_frame.pack_forget()

            # 再生時間
            if video_info['duration'] > 0:
                minutes = int(video_info['duration'] // 60)
                seconds = int(video_info['duration'] % 60)
                self.duration_info_var.set(f"再生時間: {minutes}分{seconds}秒")
                self.duration_info_frame.pack(fill=tk.X, pady=1)
            else:
                self.duration_info_frame.pack_forget()

            # ビットレート（format-levelから取れるのは総ビットレートなので "総ビットレート" と表示）
            if video_info['bitrate'] > 0:
                bitrate_mbps = video_info['bitrate'] / 1_000_000
                self.bitrate_info_var.set(f"ビットレート: {bitrate_mbps:.1f}Mbps")
                self.bitrate_info_frame.pack(fill=tk.X, pady=1)
            else:
                self.bitrate_info_frame.pack_forget()

            # 音声情報
            if video_info['audio_channels'] > 0:
                ch = video_info['audio_channels']
                ch_text = "モノラル" if ch == 1 else ("ステレオ" if ch == 2 else f"{ch}ch")
                audio_text = f"音声: {ch_text}"
                if video_info['audio_bitrate'] > 0:
                    audio_text += f"  {video_info['audio_bitrate'] // 1000}kbps"
                if video_info['audio_sample_rate'] > 0:
                    audio_text += f"  {video_info['audio_sample_rate'] // 1000}kHz"
                self.audio_info_var.set(audio_text)
                self.audio_info_frame.pack(fill=tk.X, pady=1)
            else:
                self.audio_info_frame.pack_forget()

            # ファイルサイズ
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                self.file_size_var.set(f"ファイルサイズ: {self._fmt_size(file_size)}")
                self.file_size_frame.pack(fill=tk.X, pady=1)
            else:
                self.file_size_frame.pack_forget()

        except Exception as e:
            print(f"動画情報表示エラー: {str(e)}")

    @staticmethod
    def _fmt_size(size_bytes):
        if size_bytes >= 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
        elif size_bytes >= 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        return f"{size_bytes / 1024:.1f} KB"


    def display_processing_file(self, file_path, current_index, total_files, original_size=None):
        """バッチ処理中の現在処理ファイル情報を表示"""
        try:
            filename = os.path.basename(file_path)
            # 進捗表示付きのファイル名
            progress_text = f"処理中 ({current_index + 1}/{total_files})"
            self.file_name_var.set(f"{progress_text}: {filename}")

            # 基本情報をクリア（処理中は詳細情報は不要）
            self.size_info_var.set("処理中...")
            self.duration_info_var.set("")
            self.bitrate_info_var.set("")
            self.audio_info_var.set("")
            
            # 元ファイルサイズのみ表示
            if original_size is not None:
                if original_size < 1024 * 1024:
                    size_str = f"{original_size / 1024:.1f} KB"
                elif original_size < 1024 * 1024 * 1024:
                    size_str = f"{original_size / (1024 * 1024):.1f} MB"
                else:
                    size_str = f"{original_size / (1024 * 1024 * 1024):.2f} GB"
                self.file_size_var.set(f"元ファイルサイズ: {size_str}")
            else:
                self.file_size_var.set("元ファイルサイズ: 確認中...")
            
        except Exception as e:
            print(f"処理中ファイル情報表示エラー: {str(e)}")

    def display_conversion_complete(self, input_file, output_file, current_index, total_files):
        """個別ファイル変換完了時の情報表示"""
        try:
            filename = os.path.basename(output_file)
            progress_text = f"完了 ({current_index + 1}/{total_files})"
            self.file_name_var.set(f"{progress_text}: {filename}")
            
            # ファイルサイズ比較
            original_size = os.path.getsize(input_file) if os.path.exists(input_file) else 0
            output_size = os.path.getsize(output_file) if os.path.exists(output_file) else 0
            
            def format_size(size_bytes):
                if size_bytes >= 1024 * 1024 * 1024:
                    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
                elif size_bytes >= 1024 * 1024:
                    return f"{size_bytes / (1024 * 1024):.1f} MB"
                else:
                    return f"{size_bytes / 1024:.1f} KB"
            
            if original_size > 0 and output_size > 0:
                compression_ratio = (original_size - output_size) / original_size * 100
                size_info = f"元: {format_size(original_size)} → 後: {format_size(output_size)}"
                if compression_ratio > 0:
                    size_info += f" (圧縮率: {compression_ratio:.1f}%)"
                else:
                    size_info += f" (拡大: {abs(compression_ratio):.1f}%)"
            else:
                size_info = "サイズ情報取得エラー"
                
            self.file_size_var.set(size_info)
            self.size_info_var.set("変換完了")
            self.duration_info_var.set("")
            self.bitrate_info_var.set("")
            self.audio_info_var.set("")
            
        except Exception as e:
            print(f"変換完了情報表示エラー: {str(e)}")

    def display_compression_results(self, stats):
        """圧縮結果を表示"""
        try:
            total_original = stats['total_original_size']
            processed_files = stats['processed_files']
            format_stats = stats.get('format_stats', {})

            if total_original <= 0:
                return

            unique_files = len(stats.get('counted_input_files', set())) or processed_files
            result_text = f"元ファイル {unique_files}個 / {self._fmt_size(total_original)}\n"

            for fmt, fst in format_stats.items():
                out_size = fst['output_size']
                count = fst['file_count']
                ratio = (total_original - out_size) / total_original * 100
                ratio_str = f"-{ratio:.1f}%" if ratio >= 0 else f"+{abs(ratio):.1f}%"
                result_text += f"{fmt} {count}件 → {self._fmt_size(out_size)}  ({ratio_str})\n"

            self.compression_results_var.set(result_text.rstrip())
            self.compression_results_label.pack(anchor="w", padx=5, pady=(10, 2))
            self.compression_results_display.pack(anchor="w", padx=10, pady=1)

        except Exception as e:
            print(f"圧縮結果表示エラー: {str(e)}")

    def clear_info(self):
        """情報をクリア"""
        self.file_name_var.set("ファイルが選択されていません")
        self.size_info_var.set("")
        self.duration_info_var.set("")
        self.bitrate_info_var.set("")
        self.audio_info_var.set("")
        self.file_size_var.set("")
        # 情報フレームをすべて再表示状態に戻す
        for frame in (self.size_info_frame, self.duration_info_frame,
                      self.bitrate_info_frame, self.audio_info_frame, self.file_size_frame):
            frame.pack(fill=tk.X, pady=1)
        # 圧縮結果も非表示にする
        self.compression_results_var.set("")
        self.compression_results_label.pack_forget()
        self.compression_results_display.pack_forget()

    def set_batch_mode(self, is_batch):
        """バッチモードの設定"""
        self.is_batch_mode = is_batch
        if is_batch:
            self.config(text="バッチファイル情報")
        else:
            self.config(text="選択されたファイル情報")

    def display_batch_info(self, files_list, selected_index=None):
        """バッチファイル情報を表示"""
        try:
            if not files_list:
                self.clear_info()
                return

            if self.is_batch_mode:
                # バッチモード: 全ファイル情報を表示
                total_files = len(files_list)
                total_size = 0
                
                for file_path in files_list:
                    if os.path.exists(file_path):
                        total_size += os.path.getsize(file_path)
                
                # ファイル数表示
                self.file_name_var.set(f"バッチ処理: {total_files}個のファイル")
                
                # 合計サイズ表示
                if total_size < 1024 * 1024:
                    size_str = f"{total_size / 1024:.1f} KB"
                elif total_size < 1024 * 1024 * 1024:
                    size_str = f"{total_size / (1024 * 1024):.1f} MB"
                else:
                    size_str = f"{total_size / (1024 * 1024 * 1024):.2f} GB"
                
                self.file_size_var.set(f"合計サイズ: {size_str}")
                
                # その他の項目をクリア
                self.size_info_var.set("複数ファイルの一括変換")
                self.duration_info_var.set("")
                self.bitrate_info_var.set("")
                self.audio_info_var.set("")
                
            else:
                # 単体モード: 選択されたファイルのみ表示
                total_files = len(files_list)
                if selected_index is not None and 0 <= selected_index < len(files_list):
                    selected_file = files_list[selected_index]
                    self.file_name_var.set(f"選択: {os.path.basename(selected_file)} ({selected_index + 1}/{total_files})")
                    
                    # ファイルサイズ表示
                    if os.path.exists(selected_file):
                        file_size = os.path.getsize(selected_file)
                        if file_size < 1024 * 1024:
                            size_str = f"{file_size / 1024:.1f} KB"
                        elif file_size < 1024 * 1024 * 1024:
                            size_str = f"{file_size / (1024 * 1024):.1f} MB"
                        else:
                            size_str = f"{file_size / (1024 * 1024 * 1024):.2f} GB"
                        self.file_size_var.set(f"ファイルサイズ: {size_str}")
                    
                    # その他の項目をクリア
                    self.size_info_var.set("単体変換モード")
                    self.duration_info_var.set("")
                    self.bitrate_info_var.set("")
                    self.audio_info_var.set("")
                else:
                    self.file_name_var.set(f"ファイル選択なし ({len(files_list)}個のファイル)")
                    self.size_info_var.set("単体変換モード - ファイルを選択してください")
                    self.duration_info_var.set("")
                    self.bitrate_info_var.set("")
                    self.audio_info_var.set("")
                    self.file_size_var.set("")
                    
        except Exception as e:
            print(f"バッチ情報表示エラー: {str(e)}")
