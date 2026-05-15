# 動画変換ツール

Windows・macOS対応の動画変換GUIツールです。MP4・WebM・WebP・HLSの複数形式への一括書き出し、プリセット管理、フレームレート削減などの機能を備えています。

## 対応プラットフォーム

- **Windows**: Windows 10以降（x64）
- **macOS**: macOS 10.13 (High Sierra) 以降
  - Intel Mac (x86_64)
  - Apple Silicon (M1/M2/M3)

---

## クイックスタート

### Windows

1. **`install_win.bat`** をダブルクリック
   - Git・Python・依存ライブラリ・FFmpegを自動セットアップ
   - 2回目以降はアップデートとして動作
2. **`start_win.bat`** をダブルクリックして起動

### macOS

1. **`install_mac.command`** をダブルクリック
   - Git・Python・依存ライブラリ・FFmpegを自動セットアップ
   - 2回目以降はアップデートとして動作
2. **`start_mac.command`** をダブルクリックして起動

> **macOS初回実行時**: Finder で右クリック →「開く」を選択してください（Gatekeeper対応）

---

## ファイル構成

```
install_win.bat          Windows: 初回セットアップ＆アップデート
start_win.bat            Windows: 起動
start_debug_win.bat      Windows: デバッグ起動（エラーログ確認用）
setup_win.bat            Windows: 依存関係のみ再セットアップ

install_mac.command      macOS: 初回セットアップ＆アップデート
start_mac.command        macOS: 起動
start_debug_mac.command  macOS: デバッグ起動（エラーログ確認用）
setup_mac.command        macOS: 依存関係のみ再セットアップ

build.bat                Windows: 配布用EXEビルド
build.sh                 macOS: Appバンドルビルド
```

---

## 機能

### 出力形式（複数選択で一括書き出し）

| 形式 | コーデック | 用途 |
|------|-----------|------|
| MP4  | H.264 + AAC | 汎用・高互換性 |
| WebM | VP9 + Opus  | Web配信・高圧縮 |
| WebP | libwebp_anim | 軽量アニメーション |
| HLS  | H.264 + AAC | ストリーミング配信 |

### 映像設定

- **解像度**: 原寸維持 または カスタム解像度
- **品質**: 最高品質 (Lossless) / 高 (CRF 15) / 中 (CRF 25) / 低 (CRF 35)
- **ビットレート**: 自動 または 500kbps〜3000kbps（カスタム指定可）
- **FPS削減**: 元のまま / 60fps / 30fps / 24fps / 15fps / 10fps（ソースより高い値は無視）
- **トリムモード**: pad（黒帯追加）/ crop（クロップ）

### 音声設定

- **ビットレート**: 64〜320kbps
- **チャンネル**: 自動 / ステレオ / モノラル / 音声なし
- WebP出力時は自動的に音声なしに設定

### プリセット管理

- **保存**: 現在の設定をユーザープリセットとして保存
- **削除**: ユーザープリセットの削除（デフォルトプリセットは削除不可）
- **エクスポート/インポート**: プリセットファイルの共有
- **自動記憶**: 最後に選択したプリセットを次回起動時に自動適用
- ユーザープリセットにはFPS・出力形式も保存される

### バッチ変換

- 複数ファイルを一括変換（バッチモード）
- ファイルごと・フォーマットごとの変換結果と圧縮率を表示

---

## デフォルトプリセット

| プリセット名 | 解像度 | ビットレート | 品質 |
|-------------|--------|-------------|------|
| YouTube用 | 1280x720 | 2000kbps | 高 |
| 720p 高品質 | 1280x720 | 1500kbps | 高 |
| 720p 標準 | 1280x720 | 1000kbps | 中 |
| 720p 軽量 | 1280x720 | 750kbps | 中 |
| 480p 標準 | 854x480 | 750kbps | 中 |
| 480p 軽量 | 854x480 | 500kbps | 低 |
| 360p 低品質 | 640x360 | 500kbps | 低 |
| 360p モバイル | 640x360 | 400kbps | 低 |
| 原寸 高品質 | 原寸 | 自動 | 高 |
| 原寸 標準 | 原寸 | 自動 | 中 |

---

## 使用方法

1. **ファイルを追加** — ボタンまたはドラッグ&ドロップ
2. **出力形式を選択** — MP4・WebM・WebP・HLSのチェックボックス（複数選択可）
3. **プリセットを選択** — または各項目を手動設定
4. **変換開始** — 単体モード（選択ファイルのみ）またはバッチモード（全ファイル）
5. **結果確認** — 変換完了後にフォーマット別の圧縮結果を表示

---

## トラブルシューティング

### セットアップが途中で失敗する

`.venv`（Windows）または `venv`（macOS）フォルダを削除してから `install_win.bat` / `install_mac.command` を再実行してください。

### 「Setup required」と表示されて起動できない

`install_win.bat` / `install_mac.command` を実行してセットアップを完了させてください。

### 別のPCにコピーしても起動しない

`.venv` / `venv` フォルダはPC固有の環境です。コピー先でも `install_win.bat` / `install_mac.command` を実行してください。

### FFmpegが見つからない

`install_win.bat` / `install_mac.command` を再実行するとFFmpegを再ダウンロードします。

### 変換が失敗する

`start_debug_win.bat` / `start_debug_mac.command` で起動するとコンソールにエラー詳細が表示されます。

### macOS Gatekeeperで開けない

Finder で右クリック →「開く」を選択するか、ターミナルで以下を実行してください:
```bash
xattr -cr /path/to/install_mac.command
```

---

## ディレクトリ構造

```
videoConverter/
├── install_win.bat / install_mac.command   # セットアップ＆アップデート
├── start_win.bat / start_mac.command       # 起動
├── start_debug_*.bat / *.command           # デバッグ起動
├── setup_win.bat / setup_mac.command       # 依存関係のみ再セットアップ
├── build.bat / build.sh                    # ビルド（開発者向け）
├── main.py                                 # エントリーポイント
├── requirements.txt                        # 依存ライブラリ
├── config/
│   ├── presets.json                        # デフォルトプリセット
│   ├── user-presets.json                   # ユーザープリセット（自動生成）
│   ├── settings.json                       # アプリ設定（自動生成）
│   └── logs/                               # ログ（自動生成）
├── src/
│   ├── gui/                                # GUIモジュール
│   ├── converter/                          # 変換エンジン
│   └── utils/                             # ユーティリティ
├── tools/
│   └── ffmpeg/                             # FFmpegバイナリ（自動ダウンロード）
├── input/                                  # 入力ファイル置き場（任意）
└── output/                                 # 出力先（任意）
```

---

## 依存関係

- **Python** 3.9以上（3.11推奨）
- **tkinterdnd2** — ドラッグ&ドロップ対応（自動インストール）
- **FFmpeg** — 動画変換エンジン（自動ダウンロード）

## ライセンス

MIT License

FFmpegのライセンスについては `LICENSE_FFMPEG.txt` を参照してください。
