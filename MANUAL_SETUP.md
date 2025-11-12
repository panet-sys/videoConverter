# 手動セットアップガイド - 動画変換ツール

このファイルは、自動セットアップが使用できない環境での手動セットアップ方法を説明します。

## 🔧 手動セットアップ（上級者向け）

### Python埋め込み版の手動インストール

1. **Python 3.11.9埋め込み版をダウンロード**
   ```
   https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip
   ```

2. **ツールディレクトリに展開**
   ```
   プロジェクトルート/
   ├── python-portable/    ← ここに展開
   │   ├── python.exe
   │   ├── python311.dll
   │   ├── python311._pth
   │   └── ...その他ファイル
   ```

3. **python311._pthファイルを編集**
   最終行に以下を追加:
   ```
   import site
   ```

4. **get-pip.pyをダウンロード・実行**
   ```bash
   # get-pip.pyをダウンロード
   curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
   
   # pipをインストール
   python-portable/python.exe get-pip.py --no-warn-script-location
   
   # get-pip.pyを削除
   del get-pip.py
   ```

5. **必要に応じて追加ライブラリをインストール**
   ```bash
   python-portable/python.exe -m pip install [ライブラリ名]
   ```

## 🐧 Linux/Mac対応版の作成

### Linux版セットアップスクリプト例

```bash
#!/bin/bash
# setup_portable_linux.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_DIR="$SCRIPT_DIR/python-portable"
PYTHON_VERSION="3.11.9"

echo "Linux版ポータブルPythonセットアップ（参考）"
echo "注意: Linuxでは通常、システムのPythonを使用することを推奨します"

# pyenvやMinicondaを使用した独立環境の構築を推奨
echo "代替案:"
echo "1. pyenv を使用: pyenv install $PYTHON_VERSION"
echo "2. Miniconda を使用: conda create -n video-converter python=$PYTHON_VERSION"
echo "3. venv を使用: python -m venv video-converter-env"
```

## 🔧 開発者向け設定

### デバッグモードでの起動

```bash
# 環境変数でデバッグモードを有効化
set DEBUG=1
run_cui.bat

# またはPythonで直接実行
python main.py --debug
```

### カスタムPythonパスの指定

run_cui.batを編集してカスタムPythonパスを指定:

```batch
@echo off
set "CUSTOM_PYTHON=C:\path\to\your\python.exe"
if exist "%CUSTOM_PYTHON%" (
    "%CUSTOM_PYTHON%" "%~dp0main.py"
) else (
    echo カスタムPythonが見つかりません: %CUSTOM_PYTHON%
    pause
)
```

## 🚀 最適化設定

### メモリ使用量の最適化

```batch
# Python起動時のメモリ最適化オプション
python-portable/python.exe -O -OO main.py
```

### 起動速度の向上

```batch
# バイトコードキャッシュの有効化
set PYTHONDONTWRITEBYTECODE=0
python-portable/python.exe main.py
```

## 🔒 セキュリティ設定

### 実行権限の制限（Windows）

```powershell
# PowerShellでの実行権限設定
icacls python-portable /grant:r Users:(RX)
icacls python-portable /deny Users:(W)
```

### ファイルアクセス制限

```batch
# 重要ファイルの読み取り専用設定
attrib +R config\presets.json
attrib +R README.md
```

## 📦 配布用パッケージの作成

### 最小パッケージ構成

```
video-converter-portable/
├── launch.bat              # ワンクリック起動
├── setup_portable.bat      # 初回セットアップ
├── run_cui.bat                 # 通常起動
├── main.py                 # メインプログラム
├── README.md               # 使用方法
├── src/                    # ソースコード
├── config/                 # 設定ファイル
│   ├── presets.json
│   └── settings.json
├── tools/                  # FFmpeg（オプション）
└── python-portable/        # 初回セットアップ後に作成
```

### GitHub Release用の準備

```bash
# 不要ファイルの除外
zip -r video-converter-v1.0.zip . -x \
  "*.git*" \
  "python-portable/*" \
  "config/logs/*" \
  "*_backup.json" \
  "*.pyc" \
  "__pycache__/*"
```

## ❓ トラブルシューティング

### よくある問題

**問題**: setup_portable.batでダウンロードに失敗
**解決**: 
1. インターネット接続を確認
2. ファイアウォール設定を確認
3. 手動ダウンロード後、zipファイルを手動展開

**問題**: Python埋め込み版でモジュールが見つからない
**解決**:
1. python311._pthファイルに `import site` が追加されているか確認
2. PYTHONPATHの設定を確認

**問題**: FFmpegが見つからない
**解決**:
1. tools/ffmpeg/bin/ffmpeg.exe の存在を確認
2. パス設定が正しいか確認

---

更なる詳細情報は DEVELOPER.md を参照してください。
