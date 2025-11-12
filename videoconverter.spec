# -*- mode: python ; coding: utf-8 -*-
"""
VideoConverter PyInstaller Spec File
tkinterdnd2対応版 - 安定したEXE化のための設定
"""
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# ===== tkinterdnd2の完全パッケージング =====
# tkinterdnd2は特殊なTcl/Tk拡張を含むため、明示的に全データファイルを収集
tkdnd_datas = collect_data_files('tkinterdnd2', include_py_files=True)

# ===== FFmpegバイナリの収集 =====
ffmpeg_path = os.path.join('tools', 'ffmpeg', 'bin')
ffmpeg_binaries = []

if os.path.exists(ffmpeg_path):
    for file in os.listdir(ffmpeg_path):
        if file.endswith('.exe'):
            src_path = os.path.join(ffmpeg_path, file)
            ffmpeg_binaries.append((src_path, 'tools/ffmpeg/bin'))
            print(f"[INFO] Adding FFmpeg binary: {src_path}")

# ===== 追加データファイルの収集 =====
additional_datas = [
    ('config/presets.json', 'config'),
    ('config/settings.json', 'config'),
]

# NNEDI3重みファイルの追加（存在する場合）
if os.path.exists('tools/nnedi3_weights.bin'):
    additional_datas.append(('tools/nnedi3_weights.bin', 'tools'))

# ===== 隠れたインポートの明示 =====
hiddenimports = [
    # 標準ライブラリ
    'tkinter',
    'tkinter.messagebox',
    'tkinter.filedialog',
    'tkinter.ttk',
    'threading',
    'subprocess',
    'json',
    'os',
    'sys',
    'tempfile',
    'shutil',
    'platform',
    'pathlib',
    'datetime',
    'logging',

    # tkinterdnd2関連（重要）
    'tkinterdnd2',
    'tkinterdnd2.TkinterDnD',

    # アプリケーションモジュール
    'src',
    'src.gui',
    'src.gui.main_app',
    'src.gui.file_list_panel',
    'src.gui.settings_panel',
    'src.gui.info_panel',
    'src.gui.progress_panel',
    'src.gui.log_panel',
    'src.gui.log_settings_dialog',
    'src.gui.extension_settings_dialog',
    'src.converter',
    'src.converter.video_converter',
    'src.converter.ffmpeg_manager',
    'src.converter.size_estimator',
    'src.utils',
    'src.utils.config',
    'src.utils.logger',
    'src.utils.preset_manager',
    'src.utils.ai_upscaler',
    'src.utils.scaling_config',
    'src.utils.log_config',
    'src.utils.extension_downloader',
]

# すべてのtkinterdnd2サブモジュールを自動収集
hiddenimports.extend(collect_submodules('tkinterdnd2'))

# ===== Analysis設定 =====
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=ffmpeg_binaries,
    datas=tkdnd_datas + additional_datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 不要なモジュールを除外してサイズ削減
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'setuptools',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# ===== PYZ設定（Pythonアーカイブ） =====
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ===== EXE設定（単一実行ファイル） =====
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VideoConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX圧縮を無効化（tkinterdnd2の互換性問題回避）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUIモード（コンソールウィンドウ非表示）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # TODO: アイコンファイルがあれば指定
    version_file=None,
)
