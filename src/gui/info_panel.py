"""
情報表示パネルモジュール
"""
import tkinter as tk
from tkinter import ttk
import os

from ..converter.size_estimator import SizeEstimator


class InfoPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="選択されたファイル情報", padding=5)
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
        size_info_frame = ttk.Frame(video_info_frame)
        size_info_frame.pack(fill=tk.X, pady=1)
        self.size_info_var = tk.StringVar()
        ttk.Label(size_info_frame, textvariable=self.size_info_var).pack(anchor="w")

        # 再生時間情報
        duration_info_frame = ttk.Frame(video_info_frame)
        duration_info_frame.pack(fill=tk.X, pady=1)
        self.duration_info_var = tk.StringVar()
        ttk.Label(duration_info_frame, textvariable=self.duration_info_var).pack(anchor="w")

        # ビットレート情報
        bitrate_info_frame = ttk.Frame(video_info_frame)
        bitrate_info_frame.pack(fill=tk.X, pady=1)
        self.bitrate_info_var = tk.StringVar()
        ttk.Label(bitrate_info_frame, textvariable=self.bitrate_info_var).pack(anchor="w")

        # 音声情報
        audio_info_frame = ttk.Frame(video_info_frame)
        audio_info_frame.pack(fill=tk.X, pady=1)
        self.audio_info_var = tk.StringVar()
        ttk.Label(audio_info_frame, textvariable=self.audio_info_var).pack(anchor="w")

        # ファイルサイズ情報
        file_size_frame = ttk.Frame(video_info_frame)
        file_size_frame.pack(fill=tk.X, pady=1)
        self.file_size_var = tk.StringVar()
        ttk.Label(file_size_frame, textvariable=self.file_size_var).pack(anchor="w")

        # 区切り線
        ttk.Separator(self, orient='horizontal').pack(fill=tk.X, padx=5, pady=5)

        # 変換予測情報
        prediction_label = ttk.Label(self, text="変換後の予測", font=("TkDefaultFont", 9, "bold"))
        prediction_label.pack(anchor="w", padx=5, pady=(0, 2))

        # 予測サイズ
        self.estimated_size_var = tk.StringVar()
        ttk.Label(self, textvariable=self.estimated_size_var, foreground="blue").pack(anchor="w", padx=10, pady=1)

        # サイズ比較
        self.size_comparison_var = tk.StringVar()
        ttk.Label(self, textvariable=self.size_comparison_var, foreground="green").pack(anchor="w", padx=10, pady=1)

        # 設定詳細
        self.settings_detail_var = tk.StringVar()
        ttk.Label(self, textvariable=self.settings_detail_var, font=("TkDefaultFont", 8), foreground="gray").pack(anchor="w", padx=10, pady=1)

    def display_video_info(self, file_path, video_info):
        """動画情報を表示"""
        try:
            # ファイル名を表示
            filename = os.path.basename(file_path)
            self.file_name_var.set(f"ファイル: {filename}")

            # サイズ情報
            if video_info['width'] > 0 and video_info['height'] > 0:
                size_text = f"サイズ: {video_info['width']}x{video_info['height']}px"
            else:
                size_text = "サイズ: 不明"
            self.size_info_var.set(size_text)

            # 再生時間
            if video_info['duration'] > 0:
                minutes = int(video_info['duration'] // 60)
                seconds = int(video_info['duration'] % 60)
                duration_text = f"再生時間: {minutes}分{seconds}秒"
            else:
                duration_text = "再生時間: 不明"
            self.duration_info_var.set(duration_text)

            # ビットレート
            if video_info['bitrate'] > 0:
                bitrate_mbps = video_info['bitrate'] / 1_000_000
                bitrate_text = f"映像ビットレート: {bitrate_mbps:.1f}Mbps"
            else:
                bitrate_text = "映像ビットレート: 不明"
            self.bitrate_info_var.set(bitrate_text)

            # 音声情報
            if video_info['audio_bitrate'] > 0:
                audio_bitrate_kbps = video_info['audio_bitrate'] / 1000
                channels_text = f"{video_info['audio_channels']}ch" if video_info['audio_channels'] > 0 else "不明ch"
                audio_text = f"音声: {audio_bitrate_kbps:.0f}kbps, {channels_text}"
            else:
                audio_text = "音声: 不明"
            self.audio_info_var.set(audio_text)

            # ファイルサイズ
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                if file_size < 1024 * 1024:
                    size_str = f"{file_size / 1024:.1f} KB"
                elif file_size < 1024 * 1024 * 1024:
                    size_str = f"{file_size / (1024 * 1024):.1f} MB"
                else:
                    size_str = f"{file_size / (1024 * 1024 * 1024):.2f} GB"
                self.file_size_var.set(f"ファイルサイズ: {size_str}")
            else:
                self.file_size_var.set("ファイルサイズ: 不明")

        except Exception as e:
            print(f"動画情報表示エラー: {str(e)}")

    def update_size_estimation(self, video_info, settings, original_file_size):
        """サイズ予測を更新"""
        try:
            if not video_info or video_info['duration'] <= 0:
                self.estimated_size_var.set("サイズ予測: 動画情報不足")
                self.size_comparison_var.set("")
                self.settings_detail_var.set("")
                return

            # サイズ予測を計算
            estimated_size_bytes, size_str = SizeEstimator.estimate_file_size(
                video_info,
                settings['bitrate'],
                settings['format'],
                settings['quality'],
                settings['size'],
                original_file_size,
                settings['audio_bitrate'],
                settings['audio_channels']
            )

            if estimated_size_bytes > 0:
                self.estimated_size_var.set(f"予想ファイルサイズ: {size_str}")

                # 設定詳細を表示
                detail_parts = []
                detail_parts.append(f"解像度:{settings['size']}")
                detail_parts.append(f"品質:{settings['quality']}")
                if settings['bitrate'] > 0:
                    detail_parts.append(f"ビットレート:{settings['bitrate']}kbps")
                else:
                    detail_parts.append("ビットレート:自動")
                detail_parts.append(f"形式:{settings['format']}")
                detail_parts.append(f"音声:{settings['audio_bitrate']}kbps({settings['audio_channels']})")

                self.settings_detail_var.set(" | ".join(detail_parts))

                # 元ファイルサイズとの比較
                if original_file_size > 0:
                    ratio = estimated_size_bytes / original_file_size
                    if ratio < 0.95:
                        reduction = (1 - ratio) * 100
                        self.size_comparison_var.set(f"元ファイルから約{reduction:.1f}%削減")
                    elif ratio > 1.05:
                        increase = (ratio - 1) * 100
                        self.size_comparison_var.set(f"元ファイルから約{increase:.1f}%増加")
                    else:
                        self.size_comparison_var.set("元ファイルとほぼ同じサイズ")
                else:
                    self.size_comparison_var.set("")
            else:
                self.estimated_size_var.set("サイズ計算できませんでした")
                self.size_comparison_var.set("")
                self.settings_detail_var.set("")

        except Exception as e:
            print(f"サイズ予測エラー: {str(e)}")
            self.estimated_size_var.set("計算エラー")
            self.size_comparison_var.set("")
            self.settings_detail_var.set("")

    def clear_info(self):
        """情報をクリア"""
        self.file_name_var.set("ファイルが選択されていません")
        self.size_info_var.set("")
        self.duration_info_var.set("")
        self.bitrate_info_var.set("")
        self.audio_info_var.set("")
        self.file_size_var.set("")
        self.estimated_size_var.set("")
        self.size_comparison_var.set("")
        self.settings_detail_var.set("")
