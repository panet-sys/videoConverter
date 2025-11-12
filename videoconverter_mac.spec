# -*- mode: python ; coding: utf-8 -*-
"""
VideoConverter PyInstaller Spec File for macOS
tkinterdnd2対応版 - Intel Mac & Apple Silicon両対応
"""
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# ===== tkinterdnd2の完全パッケージング =====
# tkinterdnd2は特殊なTcl/Tk拡張を含むため、明示的に全データファイルを収集
tkdnd_datas = collect_data_files('tkinterdnd2', include_py_files=True)

# ===== FFmpegバイナリの収集 =====
# macOSではtools/ffmpeg/binにバイナリを配置（.exeではない）
ffmpeg_path = os.path.join('tools', 'ffmpeg', 'bin')
ffmpeg_binaries = []

if os.path.exists(ffmpeg_path):
    for file in os.listdir(ffmpeg_path):
        # macOSではffmpeg, ffprobeという名前（拡張子なし）
        if file in ['ffmpeg', 'ffprobe'] or file.startswith('ffmpeg') or file.startswith('ffprobe'):
            src_path = os.path.join(ffmpeg_path, file)
            if os.path.isfile(src_path):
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

# ===== EXE設定（macOSではアプリケーションバイナリ） =====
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
    argv_emulation=False,  # macOSでのドラッグ&ドロップ対応
    target_arch=None,  # 自動検出（Intel: x86_64, Apple Silicon: arm64）
    codesign_identity=None,  # コード署名ID（必要に応じて指定）
    entitlements_file=None,  # エンタイトルメントファイル
    icon=None,  # TODO: .icnsアイコンファイルがあれば指定
)

# ===== BUNDLE設定（macOSアプリケーションバンドル） =====
app = BUNDLE(
    exe,
    name='VideoConverter.app',
    icon=None,  # TODO: .icnsアイコンファイルがあれば指定
    bundle_identifier='com.videoconverter.app',  # バンドル識別子
    info_plist={
        'CFBundleName': 'VideoConverter',
        'CFBundleDisplayName': 'Video Converter',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundlePackageType': 'APPL',
        'CFBundleSignature': 'VDCV',
        'NSHighResolutionCapable': True,  # Retinaディスプレイ対応
        'NSRequiresAquaSystemAppearance': False,  # ダークモード対応
        'LSMinimumSystemVersion': '10.13.0',  # macOS High Sierra以降
        'NSPrincipalClass': 'NSApplication',
        'NSAppleScriptEnabled': False,
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeName': 'Video Files',
                'CFBundleTypeRole': 'Viewer',
                'LSHandlerRank': 'Alternate',
                'LSItemContentTypes': [
                    'public.movie',
                    'public.video',
                    'public.mpeg-4',
                ],
            }
        ],
        # ファイルアクセス権限の説明（macOS 10.14以降必要）
        'NSDesktopFolderUsageDescription': 'VideoConverterがデスクトップのファイルにアクセスするために必要です',
        'NSDocumentsFolderUsageDescription': 'VideoConverterが書類フォルダのファイルにアクセスするために必要です',
        'NSDownloadsFolderUsageDescription': 'VideoConverterがダウンロードフォルダのファイルにアクセスするために必要です',
        'NSRemovableVolumesUsageDescription': 'VideoConverterが外部ストレージのファイルにアクセスするために必要です',
    },
)
