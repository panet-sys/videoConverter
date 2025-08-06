# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# メインスクリプトの分析
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[
        # FFmpegバイナリを含める
        ('tools/ffmpeg/bin/ffmpeg.exe', 'tools/ffmpeg/bin'),
        ('tools/ffmpeg/bin/ffprobe.exe', 'tools/ffmpeg/bin'),
    ],
    datas=[
        # 設定ファイルとプリセットを含める
        ('config/presets.json', 'config'),
        ('config/settings.json', 'config'),
        # srcディレクトリ全体を含める
        ('src', 'src'),
        # NNEDI重みファイルを含める
        ('tools/nnedi3_weights.bin', 'tools'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'threading',
        'subprocess',
        'json',
        'os',
        'sys',
        'pathlib',
        're',
        'logging',
        'datetime',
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

# 実行ファイルのバンドル
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 実行ファイルの作成（onedir形式）
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VideoConverter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # コンソールウィンドウを表示しない
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # アイコンファイルがあれば指定
    version_info={
        'file_description': 'Portable Video Converter',
        'product_name': 'Video Converter',
        'product_version': '1.0.0',
        'company_name': '',
        'copyright': '2024',
    }
)

# ディレクトリとして配布するための設定
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VideoConverter'
)
