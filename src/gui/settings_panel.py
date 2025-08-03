"""
設定パネルモジュール
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from ..utils.config import OUTPUT_DIR
from ..utils.preset_manager import PresetManager


class SettingsPanel(ttk.LabelFrame):
    def __init__(self, parent, change_callback):
        super().__init__(parent, text="変換設定", padding=5)
        self.change_callback = change_callback
        self.preset_manager = PresetManager()
        self.create_widgets()
        self.bind_events()

    def create_widgets(self):
        """ウィジェットを作成"""
        # 0行目：プリセット選択と管理ボタン
        preset_frame = ttk.Frame(self)
        preset_frame.pack(fill=tk.X, pady=2)

        ttk.Label(preset_frame, text="プリセット:").pack(side=tk.LEFT, padx=(0, 5))

        # 最後に選択されたプリセットを取得
        last_selected = self.preset_manager.get_last_selected_preset()
        self.preset_var = tk.StringVar(value=last_selected)

        # プリセット名を取得して設定
        preset_names = self.preset_manager.get_preset_names()
        preset_combo = ttk.Combobox(
            preset_frame,
            textvariable=self.preset_var,
            values=preset_names,
            width=25,
            state="readonly"
        )
        preset_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.preset_combo = preset_combo

        # プリセット管理ボタン
        preset_buttons_frame = ttk.Frame(preset_frame)
        preset_buttons_frame.pack(side=tk.RIGHT)

        ttk.Button(preset_buttons_frame, text="保存", command=self.save_as_preset, width=6).pack(side=tk.LEFT, padx=(2, 0))
        ttk.Button(preset_buttons_frame, text="削除", command=self.delete_preset, width=6).pack(side=tk.LEFT, padx=(2, 0))
        ttk.Button(preset_buttons_frame, text="エクスポート", command=self.export_presets, width=8).pack(side=tk.LEFT, padx=(2, 0))
        ttk.Button(preset_buttons_frame, text="インポート", command=self.import_presets, width=8).pack(side=tk.LEFT, padx=(2, 0))

        # 1行目：サイズ、品質、フォーマット、アスペクト比
        row1_frame = ttk.Frame(self)
        row1_frame.pack(fill=tk.X, pady=2)

        # サイズ設定（解像度制限付き）
        ttk.Label(row1_frame, text="サイズ:").pack(side=tk.LEFT, padx=(0, 5))
        self.size_var = tk.StringVar(value="原寸")
        size_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.size_var,
            values=["原寸", "1280x720", "1024x576", "854x480", "640x360", "480x270", "カスタム"],
            width=12,
            state="readonly"
        )
        size_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.size_combo = size_combo  # 参照を保存

        # カスタムサイズ用のフレーム
        self.custom_size_frame = ttk.Frame(row1_frame)
        self.custom_size_frame.pack(side=tk.LEFT)
        self.custom_size_frame.pack_forget()  # 初期状態では非表示

        # 幅の入力（制限付き）
        self.custom_width_var = tk.StringVar(value="1280")
        self.custom_width_spinbox = ttk.Spinbox(
            self.custom_size_frame,
            from_=120,
            to=1280,  # 最大1280に制限
            increment=2,
            textvariable=self.custom_width_var,
            width=5
        )
        self.custom_width_spinbox.pack(side=tk.LEFT)

        ttk.Label(self.custom_size_frame, text="x").pack(side=tk.LEFT, padx=2)

        # 高さの入力（制限付き）
        self.custom_height_var = tk.StringVar(value="720")
        self.custom_height_spinbox = ttk.Spinbox(
            self.custom_size_frame,
            from_=120,
            to=720,  # 最大720に制限
            increment=2,
            textvariable=self.custom_height_var,
            width=5
        )
        self.custom_height_spinbox.pack(side=tk.LEFT)

        # 品質設定
        ttk.Label(row1_frame, text="品質:").pack(side=tk.LEFT, padx=(0, 5))
        self.quality_var = tk.StringVar(value="中")
        self.quality_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.quality_var,
            values=["高 (CRF 15)", "中 (CRF 25)", "低 (CRF 35)"],
            width=12,
            state="readonly"
        )
        self.quality_combo.pack(side=tk.LEFT, padx=(0, 10))

        # フォーマット設定
        ttk.Label(row1_frame, text="形式:").pack(side=tk.LEFT, padx=(0, 5))
        self.format_var = tk.StringVar(value="WebM")
        format_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.format_var,
            values=["WebM", "MP4", "WebP", "HLS"],
            width=8,
            state="readonly"
        )
        format_combo.pack(side=tk.LEFT, padx=(0, 10))

        # アスペクト比維持
        self.aspect_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            row1_frame,
            text="アスペクト比維持",
            variable=self.aspect_var
        ).pack(side=tk.LEFT, padx=(0, 5))

        # スケーリングモード
        ttk.Label(row1_frame, text="方式:").pack(side=tk.LEFT, padx=(5, 5))
        self.scaling_mode_var = tk.StringVar(value="pad")
        scaling_mode_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.scaling_mode_var,
            values=["pad", "crop"],
            width=8,
            state="readonly"
        )
        scaling_mode_combo.pack(side=tk.LEFT, padx=(0, 5))

        # 2行目：ビットレート設定
        row2_frame = ttk.Frame(self)
        row2_frame.pack(fill=tk.X, pady=2)

        ttk.Label(row2_frame, text="ビットレート:").pack(side=tk.LEFT, padx=(0, 5))

        # ビットレートプリセット定義
        self.bitrate_presets = [
            ("自動", 0),
            ("低品質 (500kbps)", 500),
            ("標準低 (750kbps)", 750),
            ("標準 (1000kbps)", 1000),
            ("高品質低 (1500kbps)", 1500),
            ("高品質 (2000kbps)", 2000),
            ("最高品質 (3000kbps)", 3000),
            ("カスタム", -1)
        ]

        self.bitrate_preset_var = tk.StringVar(value=self.bitrate_presets[0][0])  # 初期値は「自動」
        self.bitrate_value = 0  # 数値としてのビットレート値

        # ビットレートコンボボックス
        self.bitrate_combo = ttk.Combobox(
            row2_frame,
            textvariable=self.bitrate_preset_var,
            values=[preset[0] for preset in self.bitrate_presets],
            width=18,
            state="readonly"
        )
        self.bitrate_combo.pack(side=tk.LEFT, padx=(0, 10))

        # カスタムビットレート用のスピンボックス
        self.custom_bitrate_frame = ttk.Frame(row2_frame)
        self.custom_bitrate_frame.pack(side=tk.LEFT)
        self.custom_bitrate_frame.pack_forget()  # 初期状態では非表示

        self.bitrate_var = tk.StringVar(value="1000")
        self.custom_bitrate_spinbox = ttk.Spinbox(
            self.custom_bitrate_frame,
            from_=100,
            to=10000,
            increment=100,
            textvariable=self.bitrate_var,
            width=6
        )
        self.custom_bitrate_spinbox.pack(side=tk.LEFT)
        ttk.Label(self.custom_bitrate_frame, text="kbps").pack(side=tk.LEFT)

        # 2.5行目：音声設定
        audio_frame = ttk.Frame(self)
        audio_frame.pack(fill=tk.X, pady=2)

        # 音声ビットレート設定
        self.audio_bitrate_label = ttk.Label(audio_frame, text="音声ビットレート:")
        self.audio_bitrate_label.pack(side=tk.LEFT, padx=(0, 5))
        self.audio_bitrate_var = tk.StringVar(value="128")
        self.audio_bitrate_combo = ttk.Combobox(
            audio_frame,
            textvariable=self.audio_bitrate_var,
            values=["64", "96", "128", "160", "192", "256", "320"],
            width=8,
            state="readonly"
        )
        self.audio_bitrate_combo.pack(side=tk.LEFT, padx=(0, 5))
        self.audio_bitrate_unit_label = ttk.Label(audio_frame, text="kbps")
        self.audio_bitrate_unit_label.pack(side=tk.LEFT, padx=(0, 15))

        # ステレオ/モノラル設定
        self.audio_channels_label = ttk.Label(audio_frame, text="音声チャンネル:")
        self.audio_channels_label.pack(side=tk.LEFT, padx=(0, 5))
        self.audio_channels_var = tk.StringVar(value="自動")
        self.audio_channels_combo = ttk.Combobox(
            audio_frame,
            textvariable=self.audio_channels_var,
            values=["自動", "ステレオ", "モノラル", "音声なし"],
            width=8,
            state="readonly"
        )
        self.audio_channels_combo.pack(side=tk.LEFT, padx=(0, 5))

        # 3行目：出力フォルダ設定
        output_frame = ttk.Frame(self)
        output_frame.pack(fill=tk.X, pady=2)

        ttk.Label(output_frame, text="出力先:").pack(side=tk.LEFT, padx=(0, 5))

        self.output_dir = OUTPUT_DIR
        self.output_var = tk.StringVar(value=self.output_dir)
        ttk.Entry(output_frame, textvariable=self.output_var, state="readonly").pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        ttk.Button(output_frame, text="変更", command=self.select_output_dir).pack(side=tk.RIGHT)

        # 自動ビットレートの状態によってカスタムビットレートを無効化
        self.update_bitrate_state()

        # 最後に選択されたプリセットを適用
        self.apply_initial_preset()

    def bind_events(self):
        """イベントをバインド"""
        # すべての設定変更イベントをバインド
        self.preset_var.trace('w', self.on_preset_changed)
        self.size_var.trace('w', self.on_size_changed)
        self.quality_var.trace('w', self.on_setting_changed)
        self.format_var.trace('w', self.on_format_changed)
        self.aspect_var.trace('w', self.on_setting_changed)
        self.bitrate_preset_var.trace('w', self.on_bitrate_changed)
        self.bitrate_var.trace('w', self.on_setting_changed)
        self.audio_bitrate_var.trace('w', self.on_setting_changed)
        self.audio_channels_var.trace('w', self.on_setting_changed)
        self.custom_width_var.trace('w', self.on_setting_changed)
        self.custom_height_var.trace('w', self.on_setting_changed)
        self.scaling_mode_var.trace('w', self.on_setting_changed)

        # コンボボックスのイベント
        self.preset_combo.bind('<<ComboboxSelected>>', self.on_preset_changed)
        self.size_combo.bind('<<ComboboxSelected>>', self.on_size_changed)
        self.bitrate_combo.bind('<<ComboboxSelected>>', self.on_bitrate_changed)
        # スピンボックスのイベント
        self.custom_bitrate_spinbox.bind('<KeyRelease>', self.on_setting_changed)
        self.custom_width_spinbox.bind('<KeyRelease>', self.on_setting_changed)
        self.custom_height_spinbox.bind('<KeyRelease>', self.on_setting_changed)

    def on_setting_changed(self, *args):
        """設定変更時のハンドラー"""
        if self.change_callback:
            self.change_callback()

    def on_size_changed(self, *args):
        """サイズ選択変更時の処理"""
        selected_size = self.size_var.get()
        if selected_size == "カスタム":
            self.custom_size_frame.pack(side=tk.LEFT, padx=(5, 0))
        else:
            self.custom_size_frame.pack_forget()
        self.on_setting_changed()

    def on_format_changed(self, *args):
        """フォーマット変更時の処理"""
        selected_format = self.format_var.get()
        if selected_format == "WebP":
            # WebP選択時は音声設定を無効化し、「音声なし」に設定
            self.audio_channels_var.set("音声なし")
            self.audio_bitrate_combo.config(state="disabled")
            self.audio_channels_combo.config(state="disabled")
            self.audio_bitrate_label.config(state="disabled")
            self.audio_channels_label.config(state="disabled")
            self.audio_bitrate_unit_label.config(state="disabled")
            
            # WebP専用品質設定に変更
            self.quality_combo.config(values=["最高品質 (Lossless)", "高品質 (Q15)", "中品質 (Q30)", "低品質 (Q50)", "最低品質 (Q75)"])
            if "CRF" in self.quality_var.get():
                # WebP初回選択時は高品質を推奨
                self.quality_var.set("最高品質 (Lossless)")
        else:
            # WebP以外では音声設定を有効化
            self.audio_bitrate_combo.config(state="readonly")
            self.audio_channels_combo.config(state="readonly")
            self.audio_bitrate_label.config(state="normal")
            self.audio_channels_label.config(state="normal")
            self.audio_bitrate_unit_label.config(state="normal")
            # 音声なしの場合は自動に戻す
            if self.audio_channels_var.get() == "音声なし":
                self.audio_channels_var.set("自動")
            
            # 通常の品質設定に戻す
            self.quality_combo.config(values=["高 (CRF 15)", "中 (CRF 25)", "低 (CRF 35)"])
            if "Q" in self.quality_var.get() or "Lossless" in self.quality_var.get():
                self.quality_var.set("中 (CRF 25)")
        self.on_setting_changed()

    def on_bitrate_changed(self, *args):
        """ビットレート選択変更時の処理"""
        selected_preset = self.bitrate_preset_var.get()
        if selected_preset == "カスタム":
            self.custom_bitrate_frame.pack(side=tk.LEFT)
            self.bitrate_value = int(self.bitrate_var.get()) if self.bitrate_var.get().isdigit() else 1000
        else:
            self.custom_bitrate_frame.pack_forget()
            for preset in self.bitrate_presets:
                if preset[0] == selected_preset:
                    self.bitrate_value = preset[1]
                    break
        self.on_setting_changed()

    def on_preset_changed(self, *args):
        """プリセット選択変更時の処理"""
        selected_preset = self.preset_var.get()

        # 選択されたプリセットを記憶
        self.preset_manager.set_last_selected_preset(selected_preset)

        preset_data = self.preset_manager.get_preset(selected_preset)
        if preset_data:
            # プリセットデータで設定を更新
            self.size_var.set(preset_data.get('size', '原寸'))
            self.quality_var.set(preset_data.get('quality', '中 (CRF 25)'))
            self.format_var.set(preset_data.get('format', 'WebM'))
            self.aspect_var.set(preset_data.get('keep_aspect', True))

            # ビットレート設定
            bitrate = preset_data.get('bitrate', 1000)
            self.set_bitrate_value(bitrate)

            # 音声設定
            self.audio_bitrate_var.set(str(preset_data.get('audio_bitrate', '128')))
            self.audio_channels_var.set(preset_data.get('audio_channels', '自動'))

            # サイズとビットレートのUI状態を更新
            self.on_size_changed()
            self.update_bitrate_state()

        self.on_setting_changed()

    def set_bitrate_value(self, bitrate):
        """ビットレート値を設定（プリセット選択またはカスタム）"""
        # 既存のビットレートプリセットと一致するかチェック
        for preset in self.bitrate_presets:
            if preset[1] == bitrate:
                self.bitrate_preset_var.set(preset[0])
                self.bitrate_value = bitrate
                return

        # 一致しない場合はカスタムに設定
        self.bitrate_preset_var.set("カスタム")
        self.bitrate_var.set(str(bitrate))
        self.bitrate_value = bitrate

    def update_bitrate_state(self):
        """ビットレート設定のUI状態を更新"""
        selected_preset = self.bitrate_preset_var.get()
        if selected_preset == "カスタム":
            self.custom_bitrate_frame.pack(side=tk.LEFT)
        else:
            self.custom_bitrate_frame.pack_forget()

    def select_output_dir(self):
        """出力フォルダ選択"""
        folder = filedialog.askdirectory(
            title="出力フォルダを選択",
            initialdir=self.output_dir
        )
        if folder:
            self.output_dir = folder
            self.output_var.set(folder)

    def validate_resolution_limit(self, width, height, original_width=None, original_height=None):
        """解像度制限の検証（軽量化目的でアップスケーリング防止）"""
        # 1280x720の総ピクセル数
        max_pixels = 1280 * 720
        target_pixels = width * height

        # 原寸設定の場合は制限なし
        if self.size_var.get() == "原寸":
            return True, width, height

        # 最大ピクセル数を超える場合は制限
        if target_pixels > max_pixels:
            # アスペクト比を維持して縮小
            aspect_ratio = width / height
            if aspect_ratio >= 1:  # 横長
                new_width = min(width, 1280)
                new_height = int(new_width / aspect_ratio)
                # 偶数調整
                new_height = new_height - (new_height % 2)
            else:  # 縦長
                new_height = min(height, 720)
                new_width = int(new_height * aspect_ratio)
                # 偶数調整
                new_width = new_width - (new_width % 2)

            return False, new_width, new_height

        # 元動画より大きくしようとする場合は防止（アップスケーリング防止）
        if original_width and original_height:
            if width > original_width or height > original_height:
                return False, original_width, original_height

        return True, width, height

    def apply_resolution_limits(self, original_width, original_height):
        """元動画の解像度に基づいて設定を調整"""
        current_size = self.size_var.get()

        if current_size == "原寸":
            return  # 原寸の場合は何もしない

        if current_size == "カスタム":
            # カスタムサイズの制限適用
            try:
                custom_width = int(self.custom_width_var.get())
                custom_height = int(self.custom_height_var.get())

                is_valid, new_width, new_height = self.validate_resolution_limit(
                    custom_width, custom_height, original_width, original_height
                )

                if not is_valid:
                    self.custom_width_var.set(str(new_width))
                    self.custom_height_var.set(str(new_height))

            except ValueError:
                # 無効な値の場合はデフォルトに戻す
                self.custom_width_var.set("1280")
                self.custom_height_var.set("720")
        else:
            # プリセットサイズの場合、元動画より大きくならないようチェック
            if "x" in current_size:
                preset_width, preset_height = map(int, current_size.split("x"))
                if preset_width > original_width or preset_height > original_height:
                    # より小さいプリセットを自動選択
                    suitable_presets = []
                    for preset in ["640x360", "854x480", "1024x576", "1280x720"]:
                        pw, ph = map(int, preset.split("x"))
                        if pw <= original_width and ph <= original_height:
                            suitable_presets.append(preset)

                    if suitable_presets:
                        # 最も大きい適切なプリセットを選択
                        self.size_var.set(suitable_presets[-1])
                    else:
                        # 適切なプリセットがない場合は原寸に戻す
                        self.size_var.set("原寸")

    def get_settings(self):
        """現在の設定を取得"""
        # 品質設定から実際の値を抽出
        quality_text = self.quality_var.get()
        if "Lossless" in quality_text or "最高品質" in quality_text:
            quality = "Lossless"
        elif "高" in quality_text or "Q15" in quality_text or "高品質" in quality_text:
            quality = "高"
        elif "Q30" in quality_text or "中品質" in quality_text:
            quality = "中"
        elif "低" in quality_text or "Q50" in quality_text or "Q75" in quality_text or "Q90" in quality_text or "低品質" in quality_text or "最低品質" in quality_text:
            quality = "低"
        else:
            quality = "中"

        # サイズ設定の取得
        size_setting = self.size_var.get()
        if size_setting == "カスタム":
            try:
                width = int(self.custom_width_var.get())
                height = int(self.custom_height_var.get())
                size_setting = f"{width}x{height}"
            except ValueError:
                size_setting = "1280x720"  # デフォルト値

        # ビットレート値の取得
        selected_preset = self.bitrate_preset_var.get()
        if selected_preset == "カスタム":
            bitrate = int(self.bitrate_var.get()) if self.bitrate_var.get().isdigit() else 1000
        else:
            bitrate = self.bitrate_value

        return {
            'size': size_setting,
            'quality': quality,
            'format': self.format_var.get(),
            'keep_aspect': self.aspect_var.get(),
            'scaling_mode': self.scaling_mode_var.get(),
            'bitrate': bitrate,
            'audio_bitrate': int(self.audio_bitrate_var.get()),
            'audio_channels': self.audio_channels_var.get(),
            'output_dir': self.output_dir
        }

    def save_as_preset(self):
        """現在の設定をプリセットとして保存"""
        preset_name = simpledialog.askstring(
            "プリセット保存",
            "プリセット名を入力してください:",
            parent=self
        )

        if not preset_name:
            return

        if preset_name == "カスタム":
            messagebox.showerror("エラー", "プリセット名 'カスタム' は使用できません")
            return

        try:
            current_settings = self.get_settings()

            # プリセット形式に変換
            preset_data = {
                'size': current_settings['size'],
                'bitrate': current_settings['bitrate'],
                'quality': self.quality_var.get(),
                'format': current_settings['format'],
                'audio_bitrate': str(current_settings['audio_bitrate']),
                'audio_channels': current_settings['audio_channels'],
                'keep_aspect': current_settings['keep_aspect']
            }

            self.preset_manager.add_user_preset(preset_name, preset_data)

            # プリセットリストを更新
            self.update_preset_list()
            self.preset_var.set(preset_name)

            messagebox.showinfo("成功", f"プリセット '{preset_name}' を保存しました")

        except ValueError as e:
            messagebox.showerror("エラー", str(e))
        except Exception as e:
            messagebox.showerror("エラー", f"プリセットの保存に失敗しました: {str(e)}")

    def delete_preset(self):
        """選択されたプリセットを削除"""
        selected_preset = self.preset_var.get()

        if selected_preset == "カスタム":
            messagebox.showwarning("警告", "カスタム設定は削除できません")
            return

        # デフォルトプリセットかチェック
        if selected_preset in self.preset_manager.default_presets:
            messagebox.showwarning("警告", "デフォルトプリセットは削除できません")
            return

        result = messagebox.askyesno(
            "プリセット削除",
            f"プリセット '{selected_preset}' を削除しますか？",
            parent=self
        )

        if result:
            try:
                self.preset_manager.delete_user_preset(selected_preset)
                self.update_preset_list()
                self.preset_var.set("カスタム")
                messagebox.showinfo("成功", f"プリセット '{selected_preset}' を削除しました")
            except Exception as e:
                messagebox.showerror("エラー", f"プリセットの削除に失敗しました: {str(e)}")

    def export_presets(self):
        """プリセットをエクスポート"""
        file_path = filedialog.asksaveasfilename(
            title="プリセットをエクスポート",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self
        )

        if file_path:
            try:
                self.preset_manager.export_presets(file_path)
                messagebox.showinfo("成功", f"プリセットをエクスポートしました:\n{file_path}")
            except Exception as e:
                messagebox.showerror("エラー", f"プリセットのエクスポートに失敗しました: {str(e)}")

    def import_presets(self):
        """プリセットをインポート"""
        file_path = filedialog.askopenfilename(
            title="プリセットをインポート",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            parent=self
        )

        if file_path:
            try:
                self.preset_manager.import_presets(file_path)
                self.update_preset_list()
                messagebox.showinfo("成功", "プリセットをインポートしました")
            except Exception as e:
                messagebox.showerror("エラー", f"プリセットのインポートに失敗しました: {str(e)}")

    def update_preset_list(self):
        """プリセットリストを更新"""
        preset_names = self.preset_manager.get_preset_names()
        self.preset_combo['values'] = preset_names

    def apply_initial_preset(self):
        """初期化時に最後に選択されたプリセットを適用"""
        last_selected = self.preset_manager.get_last_selected_preset()
        if last_selected and last_selected != "カスタム":
            # プリセットが存在するかチェック
            preset_data = self.preset_manager.get_preset(last_selected)
            if preset_data:
                # プリセットを適用（ただし、コールバックは呼ばない）
                self.size_var.set(preset_data.get('size', '原寸'))
                self.quality_var.set(preset_data.get('quality', '中 (CRF 25)'))
                self.format_var.set(preset_data.get('format', 'WebM'))
                self.aspect_var.set(preset_data.get('keep_aspect', True))

                # ビットレート設定
                bitrate = preset_data.get('bitrate', 1000)
                self.set_bitrate_value(bitrate)

                # 音声設定
                self.audio_bitrate_var.set(str(preset_data.get('audio_bitrate', '128')))
                self.audio_channels_var.set(preset_data.get('audio_channels', '自動'))

                # サイズとビットレートのUI状態を更新
                self.on_size_changed()
                self.update_bitrate_state()
