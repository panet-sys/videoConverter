# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None

# FFmpegバイナリのパスを確認
ffmpeg_path = os.path.join('tools', 'ffmpeg', 'bin')
ffmpeg_binaries = []

if os.path.exists(ffmpeg_path):
    for file in os.listdir(ffmpeg_path):
        if file.endswith('.exe'):
            src_path = os.path.join(ffmpeg_path, file)
            ffmpeg_binaries.append((src_path, 'ffmpeg'))

# メインアプリケーション用のspec設定
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=ffmpeg_binaries,  # FFmpegバイナリを含める
    datas=[
        ('tools/nnedi3_weights.bin', 'tools'),  # NNEDI3重み
        # config フォルダは外部フォルダとしてビルド後にコピー
    ],
    hiddenimports=[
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
        'ctypes',
        'ctypes.wintypes',
        'src.gui.main_app',
        'src.gui.file_list_panel',
        'src.gui.settings_panel',
        'src.gui.info_panel',
        'src.gui.progress_panel',
        'src.gui.log_panel',
        'src.converter.video_converter',
        'src.converter.ffmpeg_manager',
        'src.utils.config',
        'src.utils.logger',
        'src.utils.preset_manager',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 単一の実行ファイル（onefile形式）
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
    upx=False,  # UPX圧縮を無効化（互換性向上）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 常にGUIモード（CUIモードなし）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # アイコンがあれば指定
    version_info={
        'file_description': 'Video Converter (WebM/MP4)',
        'product_name': 'Video Converter',
        'product_version': '1.0.0',
        'company_name': '',
        'copyright': '2024',
    }
)