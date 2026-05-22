"""
プリセット編集ダイアログ
"""
import tkinter as tk
from tkinter import ttk, messagebox


class PresetEditDialog(tk.Toplevel):
    """選択中のユーザープリセットを編集するモーダルダイアログ"""

    BITRATE_PRESETS = [
        ("自動", 0),
        ("低品質 (500kbps)", 500),
        ("標準低 (750kbps)", 750),
        ("標準 (1000kbps)", 1000),
        ("高品質低 (1500kbps)", 1500),
        ("高品質 (2000kbps)", 2000),
        ("最高品質 (3000kbps)", 3000),
        ("カスタム", -1),
    ]

    def __init__(self, parent, preset_manager, preset_name: str):
        super().__init__(parent)
        self.preset_manager = preset_manager
        self.preset_name = preset_name
        self.saved = False

        self.title(f"プリセット編集: {preset_name}")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        preset_data = preset_manager.get_preset(preset_name) or {}
        self._create_widgets(preset_data)
        self._load_preset(preset_data)

        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw - w)//2}+{py + (ph - h)//2}")

    def _create_widgets(self, preset_data: dict):
        pad = {"padx": 8, "pady": 4}

        frame = ttk.Frame(self, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        # --- 出力形式 ---
        fmt_frame = ttk.LabelFrame(frame, text="出力形式", padding=5)
        fmt_frame.pack(fill=tk.X, **pad)

        self.format_vars = {}
        for fmt in ["MP4", "WebM", "WebP", "HLS"]:
            var = tk.BooleanVar(value=False)
            self.format_vars[fmt] = var
            ttk.Checkbutton(fmt_frame, text=fmt, variable=var).pack(side=tk.LEFT, padx=(0, 12))

        # --- サイズ・品質 ---
        sq_frame = ttk.LabelFrame(frame, text="映像", padding=5)
        sq_frame.pack(fill=tk.X, **pad)

        ttk.Label(sq_frame, text="サイズ:").grid(row=0, column=0, sticky=tk.W, padx=(0, 4))
        self.size_var = tk.StringVar()
        self.size_combo = ttk.Combobox(
            sq_frame, textvariable=self.size_var,
            values=["原寸", "1280x720", "1024x576", "854x480", "640x360", "480x270", "カスタム"],
            width=12, state="readonly"
        )
        self.size_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 8))
        self.size_combo.bind("<<ComboboxSelected>>", self._on_size_changed)

        self.custom_size_frame = ttk.Frame(sq_frame)
        self.custom_size_frame.grid(row=0, column=2, sticky=tk.W)
        self.custom_width_var = tk.StringVar(value="1280")
        ttk.Spinbox(self.custom_size_frame, from_=120, to=1280, increment=2,
                    textvariable=self.custom_width_var, width=5).pack(side=tk.LEFT)
        ttk.Label(self.custom_size_frame, text="x").pack(side=tk.LEFT, padx=2)
        self.custom_height_var = tk.StringVar(value="720")
        ttk.Spinbox(self.custom_size_frame, from_=120, to=720, increment=2,
                    textvariable=self.custom_height_var, width=5).pack(side=tk.LEFT)

        ttk.Label(sq_frame, text="品質:").grid(row=1, column=0, sticky=tk.W, padx=(0, 4), pady=(4, 0))
        self.quality_var = tk.StringVar()
        ttk.Combobox(
            sq_frame, textvariable=self.quality_var,
            values=["最高品質 (Lossless)", "高 (CRF 15)", "中 (CRF 25)", "低 (CRF 35)"],
            width=18, state="readonly"
        ).grid(row=1, column=1, columnspan=2, sticky=tk.W, pady=(4, 0))

        ttk.Label(sq_frame, text="アスペクト:").grid(row=2, column=0, sticky=tk.W, padx=(0, 4), pady=(4, 0))
        aspect_inner = ttk.Frame(sq_frame)
        aspect_inner.grid(row=2, column=1, columnspan=2, sticky=tk.W, pady=(4, 0))
        self.aspect_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(aspect_inner, text="アスペクト比維持", variable=self.aspect_var).pack(side=tk.LEFT)
        ttk.Label(aspect_inner, text="  方式:").pack(side=tk.LEFT)
        self.scaling_mode_var = tk.StringVar(value="pad")
        ttk.Combobox(aspect_inner, textvariable=self.scaling_mode_var,
                     values=["pad", "crop"], width=6, state="readonly").pack(side=tk.LEFT, padx=(4, 0))

        # --- ビットレート・FPS ---
        br_frame = ttk.LabelFrame(frame, text="ビットレート / FPS", padding=5)
        br_frame.pack(fill=tk.X, **pad)

        ttk.Label(br_frame, text="ビットレート:").grid(row=0, column=0, sticky=tk.W, padx=(0, 4))
        self.bitrate_preset_var = tk.StringVar()
        self.bitrate_combo = ttk.Combobox(
            br_frame, textvariable=self.bitrate_preset_var,
            values=[p[0] for p in self.BITRATE_PRESETS],
            width=22, state="readonly"
        )
        self.bitrate_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 8))
        self.bitrate_combo.bind("<<ComboboxSelected>>", self._on_bitrate_changed)

        self.custom_bitrate_frame = ttk.Frame(br_frame)
        self.custom_bitrate_frame.grid(row=0, column=2, sticky=tk.W)
        self.bitrate_var = tk.StringVar(value="1000")
        ttk.Spinbox(self.custom_bitrate_frame, from_=100, to=10000, increment=100,
                    textvariable=self.bitrate_var, width=6).pack(side=tk.LEFT)
        ttk.Label(self.custom_bitrate_frame, text="kbps").pack(side=tk.LEFT)

        ttk.Label(br_frame, text="FPS:").grid(row=1, column=0, sticky=tk.W, padx=(0, 4), pady=(4, 0))
        self.fps_var = tk.StringVar()
        ttk.Combobox(
            br_frame, textvariable=self.fps_var,
            values=["元のまま", "60fps", "30fps", "24fps", "15fps", "10fps"],
            width=10, state="readonly"
        ).grid(row=1, column=1, sticky=tk.W, pady=(4, 0))

        # --- 音声 ---
        audio_frame = ttk.LabelFrame(frame, text="音声", padding=5)
        audio_frame.pack(fill=tk.X, **pad)

        ttk.Label(audio_frame, text="ビットレート:").grid(row=0, column=0, sticky=tk.W, padx=(0, 4))
        self.audio_bitrate_var = tk.StringVar(value="128")
        ttk.Combobox(
            audio_frame, textvariable=self.audio_bitrate_var,
            values=["64", "96", "128", "160", "192", "256", "320"],
            width=8, state="readonly"
        ).grid(row=0, column=1, sticky=tk.W, padx=(0, 4))
        ttk.Label(audio_frame, text="kbps").grid(row=0, column=2, sticky=tk.W)

        ttk.Label(audio_frame, text="チャンネル:").grid(row=1, column=0, sticky=tk.W, padx=(0, 4), pady=(4, 0))
        self.audio_channels_var = tk.StringVar(value="自動")
        ttk.Combobox(
            audio_frame, textvariable=self.audio_channels_var,
            values=["自動", "ステレオ", "モノラル", "音声なし"],
            width=10, state="readonly"
        ).grid(row=1, column=1, sticky=tk.W, pady=(4, 0))

        # --- ボタン ---
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(btn_frame, text="保存", command=self._save, width=10).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(btn_frame, text="キャンセル", command=self.destroy, width=10).pack(side=tk.RIGHT)

    def _load_preset(self, data: dict):
        """プリセットデータをUIに反映"""
        formats = data.get('formats', ['WebM'])
        for fmt, var in self.format_vars.items():
            var.set(fmt in formats)

        size = data.get('size', '原寸')
        if size not in ["原寸", "1280x720", "1024x576", "854x480", "640x360", "480x270"]:
            self.size_var.set("カスタム")
            if 'x' in size:
                w, h = size.split('x', 1)
                self.custom_width_var.set(w)
                self.custom_height_var.set(h)
        else:
            self.size_var.set(size)
        self._on_size_changed()

        self.quality_var.set(data.get('quality', '中 (CRF 25)'))
        self.aspect_var.set(data.get('keep_aspect', True))
        self.scaling_mode_var.set(data.get('trim_mode', 'pad'))
        self.fps_var.set(data.get('fps', '元のまま'))
        self.audio_bitrate_var.set(str(data.get('audio_bitrate', '128')))
        self.audio_channels_var.set(data.get('audio_channels', '自動'))

        bitrate = data.get('bitrate', 0)
        for label, val in self.BITRATE_PRESETS:
            if val == bitrate:
                self.bitrate_preset_var.set(label)
                break
        else:
            self.bitrate_preset_var.set("カスタム")
            self.bitrate_var.set(str(bitrate))
        self._on_bitrate_changed()

    def _on_size_changed(self, *_):
        if self.size_var.get() == "カスタム":
            self.custom_size_frame.grid()
        else:
            self.custom_size_frame.grid_remove()

    def _on_bitrate_changed(self, *_):
        if self.bitrate_preset_var.get() == "カスタム":
            self.custom_bitrate_frame.grid()
        else:
            self.custom_bitrate_frame.grid_remove()

    def _collect(self) -> dict:
        """UIから設定値を収集してプリセット形式で返す"""
        selected_formats = [fmt for fmt, var in self.format_vars.items() if var.get()]
        if not selected_formats:
            raise ValueError("出力形式を1つ以上選択してください")

        size = self.size_var.get()
        if size == "カスタム":
            try:
                size = f"{int(self.custom_width_var.get())}x{int(self.custom_height_var.get())}"
            except ValueError:
                raise ValueError("カスタムサイズに有効な数値を入力してください")

        if self.bitrate_preset_var.get() == "カスタム":
            try:
                bitrate = int(self.bitrate_var.get())
            except ValueError:
                raise ValueError("カスタムビットレートに有効な数値を入力してください")
        else:
            bitrate = next(
                (val for label, val in self.BITRATE_PRESETS if label == self.bitrate_preset_var.get()), 0
            )

        original = self.preset_manager.get_preset(self.preset_name) or {}
        return {
            'description': original.get('description', f"ユーザー定義: {self.preset_name}"),
            'size': size,
            'bitrate': bitrate,
            'quality': self.quality_var.get(),
            'audio_bitrate': self.audio_bitrate_var.get(),
            'audio_channels': self.audio_channels_var.get(),
            'keep_aspect': self.aspect_var.get(),
            'trim_mode': self.scaling_mode_var.get(),
            'fps': self.fps_var.get(),
            'formats': selected_formats,
            'webp_preset': original.get('webp_preset', '汎用'),
            'category': 'ユーザー',
        }

    def _save(self):
        try:
            preset_data = self._collect()
            self.preset_manager.update_user_preset(self.preset_name, preset_data)
            self.saved = True
            self.destroy()
        except ValueError as e:
            messagebox.showerror("入力エラー", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("エラー", f"保存に失敗しました: {e}", parent=self)
