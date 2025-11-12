# VideoConverter EXE化ビルドガイド

## 概要

このガイドでは、VideoConverterをPyInstallerを使用して単一の実行ファイル（EXE）にビルドする方法を説明します。

**最新の改善点:**
- ✅ tkinterdnd2完全対応（ドラッグ&ドロップ機能）
- ✅ 自動依存関係チェック
- ✅ 詳細なエラーメッセージ
- ✅ ワンコマンドビルド

---

## 必要要件

### システム要件
- **OS**: Windows 7 以降
- **Python**: 3.7 以上（推奨: 3.11+）
- **メモリ**: 最低 2GB RAM（ビルド時）
- **ディスク**: 500MB 以上の空き容量

### 必須ツール
- Python（システムにインストール済み）
- pip（Pythonパッケージマネージャー）

### 依存ライブラリ
以下のライブラリが自動的にインストールされます：
- `pyinstaller` - EXE化ツール
- `tkinterdnd2` - ドラッグ&ドロップ機能

---

## ビルド手順

### 方法1: 自動ビルド（推奨）

最も簡単な方法です。以下のコマンドを実行するだけです。

```batch
build.bat
```

**実行内容:**
1. Python環境チェック
2. 依存関係の自動インストール（PyInstaller、tkinterdnd2）
3. 必須ファイルの確認
4. 前回のビルドのクリーンアップ
5. PyInstallerによるEXE化
6. 配布ファイルの準備
7. README生成

**所要時間**: 初回 3-5分、2回目以降 2-3分

**出力先**: `dist\VideoConverter.exe`

---

### 方法2: 手動ビルド（上級者向け）

より細かい制御が必要な場合の手順です。

#### ステップ1: 依存関係のインストール

```batch
python -m pip install pyinstaller tkinterdnd2
```

#### ステップ2: 前回のビルドをクリーンアップ

```batch
rmdir /s /q dist
rmdir /s /q build
```

#### ステップ3: PyInstallerでビルド

```batch
python -m PyInstaller videoconverter.spec
```

#### ステップ4: 配布ファイルのコピー

```batch
xcopy /s /e /y config dist\config\
copy LICENSE_FFMPEG.txt dist\
```

---

## ビルド成果物

ビルド完了後、`dist\` フォルダに以下のファイルが生成されます：

```
dist\
├── VideoConverter.exe      # メインアプリケーション（単一EXE）
├── config\                 # 設定ファイル
│   ├── presets.json        # デフォルトプリセット（22種類）
│   └── settings.json       # アプリケーション設定
├── README.txt              # ユーザー向け使用説明
└── LICENSE_FFMPEG.txt      # FFmpegライセンス
```

---

## トラブルシューティング

### 1. PyInstallerのインストールに失敗する

**エラー例:**
```
ERROR: Failed to install PyInstaller
```

**解決方法:**
```batch
# pipをアップグレード
python -m pip install --upgrade pip

# PyInstallerを再インストール
python -m pip install --upgrade pyinstaller
```

---

### 2. tkinterdnd2が見つからない

**エラー例:**
```
ModuleNotFoundError: No module named 'tkinterdnd2'
```

**解決方法:**
```batch
# tkinterdnd2を明示的にインストール
python -m pip install tkinterdnd2

# または強制再インストール
python -m pip install --force-reinstall tkinterdnd2
```

---

### 3. ビルドは成功するが、EXEが起動しない

**原因:**
- アンチウイルスソフトがEXEをブロック
- 必要なDLLが不足
- tkinterdnd2のTcl/Tk拡張が正しくパッケージされていない

**解決方法:**

**A. アンチウイルスを一時的に無効化**
```
1. Windows Defenderを無効化
2. 再度ビルド
3. distフォルダを除外リストに追加
```

**B. デバッグモードでビルド**

`videoconverter.spec` を編集：
```python
exe = EXE(
    ...
    debug=True,        # False → True に変更
    console=True,      # False → True に変更（エラー表示用）
    ...
)
```

再ビルド：
```batch
python -m PyInstaller videoconverter.spec
```

コンソールウィンドウでエラーメッセージを確認できます。

---

### 4. FFmpegが含まれていない

**警告例:**
```
[WARN] FFmpeg not found at tools\ffmpeg\bin\ffmpeg.exe
```

**これは問題ありません。** EXEは初回起動時にFFmpegを自動ダウンロードします。

ただし、事前にFFmpegを含めたい場合：

1. FFmpegをダウンロード: https://ffmpeg.org/download.html
2. 以下に配置：
   ```
   tools\ffmpeg\bin\
   ├── ffmpeg.exe
   └── ffprobe.exe
   ```
3. 再ビルド

---

### 5. EXEサイズが大きすぎる

**一般的なサイズ:**
- FFmpegなし: 20-30 MB
- FFmpeg含む: 100-150 MB

**サイズ削減方法:**

`videoconverter.spec` の `excludes` リストを編集：
```python
excludes=[
    'matplotlib',
    'numpy',
    'pandas',
    'scipy',
    'PIL',
    'setuptools',
    'pytest',       # 追加
    'pip',          # 追加
    'wheel',        # 追加
],
```

UPX圧縮を有効化（ただしtkinterdnd2で問題が起きる可能性あり）：
```python
exe = EXE(
    ...
    upx=True,       # False → True に変更
    ...
)
```

---

### 6. ビルド中にエラーが発生する

**よくあるエラーと解決方法:**

#### エラー: `FileNotFoundError: [Errno 2] No such file or directory: 'config\\presets.json'`

**解決方法:**
```batch
# config\presets.json が存在することを確認
dir config\presets.json

# 存在しない場合は、バックアップから復元またはデフォルト設定を作成
```

#### エラー: `PermissionError: [WinError 5] Access is denied`

**解決方法:**
```batch
# dist/buildフォルダを削除してから再実行
rmdir /s /q dist
rmdir /s /q build
build.bat
```

#### エラー: `RecursionError: maximum recursion depth exceeded`

**解決方法:**
PyInstallerのバージョンをダウングレード：
```batch
python -m pip install pyinstaller==5.13.0
```

---

## spec ファイルの説明

`videoconverter.spec` は PyInstaller の設定ファイルです。

### 主要な設定項目

```python
# FFmpegバイナリの追加
binaries=ffmpeg_binaries,

# tkinterdnd2のデータファイル収集
datas=tkdnd_datas + additional_datas,

# 隠れたインポート（自動検出されないモジュール）
hiddenimports=[
    'tkinterdnd2',
    'tkinterdnd2.TkinterDnD',
    # その他のモジュール...
],

# 不要なモジュールの除外（サイズ削減）
excludes=[
    'matplotlib',
    'numpy',
    # ...
],

# EXE設定
exe = EXE(
    ...
    console=False,      # GUIモード（コンソールなし）
    upx=False,          # UPX圧縮無効（互換性優先）
    ...
)
```

### カスタマイズ例

#### アイコンを追加

1. アイコンファイル（.ico）を用意
2. `videoconverter.spec` を編集：
   ```python
   exe = EXE(
       ...
       icon='path/to/icon.ico',  # アイコンファイルのパス
       ...
   )
   ```

#### バージョン情報を追加

```python
exe = EXE(
    ...
    version_file='version.txt',  # バージョン情報ファイル
    ...
)
```

`version.txt` の例（pyi-grab_versionで生成）:
```batch
pyi-grab_version notepad.exe
# 出力されたファイルを編集
```

---

## 配布方法

### 配布物の準備

`dist\` フォルダ全体をZIPで圧縮：

```batch
# PowerShellで実行
Compress-Archive -Path dist\* -DestinationPath VideoConverter_v1.0.zip
```

### 配布時の注意事項

✅ **必須ファイル:**
- `VideoConverter.exe`
- `config\presets.json`
- `config\settings.json`

✅ **推奨ファイル:**
- `README.txt`
- `LICENSE_FFMPEG.txt`

❌ **含めないファイル:**
- `config\logs\*` （ログファイル）
- `*.tmp` （一時ファイル）

### ユーザー向け使用方法

1. ZIPを解凍
2. `VideoConverter.exe` をダブルクリック
3. 動画ファイルをドラッグ&ドロップ
4. プリセットを選択して変換開始

**インストール不要！**

---

## ビルドフローまとめ

```mermaid
graph TD
    A[build.bat実行] --> B{Python環境チェック}
    B -->|OK| C{依存関係チェック}
    B -->|NG| Z[エラー終了]

    C -->|不足| D[pip install]
    C -->|OK| E[必須ファイルチェック]
    D --> E

    E -->|OK| F[クリーンアップ]
    E -->|NG| Z

    F --> G[PyInstaller実行]
    G -->|成功| H[配布ファイルコピー]
    G -->|失敗| Z

    H --> I[README生成]
    I --> J[ビルド完了]
```

---

## 高度なトピック

### 1. デバッグ情報の有効化

開発中やエラー調査時には、デバッグ情報を有効にすると便利です。

`videoconverter.spec` を編集：
```python
exe = EXE(
    ...
    debug=True,
    console=True,
    ...
)
```

### 2. マルチスレッド対応の確認

PyInstallerでビルドしたEXEでマルチスレッドが正しく動作するか確認：

```python
# テストコード
import threading
print(f"Active threads: {threading.active_count()}")
```

### 3. 複数バージョンのビルド

異なる設定で複数のEXEを作成：

```batch
# デバッグ版
python -m PyInstaller videoconverter_debug.spec

# リリース版
python -m PyInstaller videoconverter.spec
```

---

## FAQ

### Q1: ビルド時間を短縮できますか？

**A:** 以下の方法で短縮できます：
- 不要なモジュールを `excludes` に追加
- `--log-level=WARN` オプションを使用
- SSDを使用

### Q2: 他のPythonバージョンでもビルドできますか？

**A:** Python 3.7-3.12 で動作確認済みです。ただし、最新の PyInstaller は Python 3.12 で最適化されています。

### Q3: Linux/macOS版も作成できますか？

**A:** はい。各OSでビルドする必要があります：
- **Linux**: `python -m PyInstaller videoconverter.spec`
- **macOS**: `python -m PyInstaller videoconverter.spec`

ただし、現在の設定はWindows向けです。クロスプラットフォーム対応には spec ファイルの調整が必要です。

### Q4: コード署名は必要ですか？

**A:** 推奨ですが必須ではありません。署名なしの場合：
- Windows SmartScreen 警告が表示される可能性あり
- アンチウイルスが誤検出する可能性あり

コード署名の追加方法:
```python
exe = EXE(
    ...
    codesign_identity='Your Certificate Name',
    ...
)
```

---

## 参考リンク

- [PyInstaller公式ドキュメント](https://pyinstaller.org/en/stable/)
- [tkinterdnd2 GitHub](https://github.com/Eliav2/tkinterdnd2)
- [FFmpeg公式サイト](https://ffmpeg.org/)

---

## 変更履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0 | 2025-01-xx | 初版作成、tkinterdnd2対応 |

---

## ライセンス

- **このアプリケーション**: MIT License
- **FFmpeg**: LGPL v2.1
- **tkinterdnd2**: MIT License
- **PyInstaller**: GPL v2 + exemption clause

---

**ビルドに関する質問や問題がある場合は、プロジェクトの Issues ページで報告してください。**
