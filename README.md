# 動画変換ツール

**Release Version: v2.1.0-beta**

Windows・macOS対応の動画変換GUIツールです。MP4・WebM・WebP・HLSの複数形式への一括書き出し、プリセット管理、フレームレート削減などの機能を備えています。

## 対応プラットフォーム

- **Windows**: Windows 10以降（x64）
- **macOS**: macOS 10.13 (High Sierra) 以降
  - Intel Mac (x86_64)
  - Apple Silicon (M1/M2/M3)

---

## クイックスタート

### Windows

#### 方法1: ランチャー exe（推奨）

1. **`VideoConverter.exe`** をダウンロードしてダブルクリック
   - 初回起動時に Python・依存ライブラリ・FFmpeg を自動セットアップ
   - セットアップ先: `ドキュメント\videoConverter\`
   - 2回目以降はそのまま起動、アップデートがあれば通知

> **注意（β版）**: Windows 版ランチャーは現在ベータです。問題が発生した場合は「方法2」をお試しください。

#### 方法2: セットアップスクリプト

1. このリポジトリを ZIP でダウンロードして任意のフォルダに展開
2. **`install_win.bat`** をダブルクリック
   - Git・Python・依存ライブラリ・FFmpeg を自動セットアップ
   - 2回目以降はアップデートとして動作
3. **`start_win.bat`** をダブルクリックして起動

### macOS

1. **`install_mac.command`** をダブルクリック
   - Git・Python・依存ライブラリ・FFmpeg を自動セットアップ
   - 2回目以降はアップデートとして動作
2. **`start_mac.command`** をダブルクリックして起動

> **macOS初回実行時**: Finder で右クリック →「開く」を選択してください（Gatekeeper対応）

---

## ファイル構成

```
VideoConverter.exe           Windows: ランチャー（推奨・β）

install_win.bat              Windows: 初回セットアップ＆アップデート
start_win.bat                Windows: 起動
start_debug_win.bat          Windows: デバッグ起動（エラーログ確認用）
setup_win.bat                Windows: 依存関係のみ再セットアップ

install_mac.command          macOS: 初回セットアップ＆アップデート
start_mac.command            macOS: 起動
start_debug_mac.command      macOS: デバッグ起動（エラーログ確認用）
setup_mac.command            macOS: 依存関係のみ再セットアップ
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
- **上書き**: 選択中のユーザープリセットを現在の設定で即時上書き
- **エクスポート/インポート**: プリセットファイルの共有
- **自動記憶**: 最後に選択したプリセットを次回起動時に自動適用
- ユーザープリセットにはFPS・出力形式も保存される
- **プリセット管理ダイアログ**（ツールメニュー）: 並び替え・編集・削除・エクスポート/インポート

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

### Windows ランチャー exe でアプリが起動しない

`ドキュメント\videoConverter\logs\launcher.log` と `app_stdout.log` を確認してください。

---

## ディレクトリ構造

```
videoConverter/
├── install_win.bat / install_mac.command   # セットアップ＆アップデート
├── start_win.bat / start_mac.command       # 起動
├── start_debug_*.bat / *.command           # デバッグ起動
├── setup_win.bat / setup_mac.command       # 依存関係のみ再セットアップ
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

- **Python** 3.10以上（3.11推奨）
- **tkinterdnd2** — ドラッグ&ドロップ対応（自動インストール）
- **FFmpeg** — 動画変換エンジン（自動ダウンロード）

## ライセンス

MIT License

FFmpegのライセンスについては `LICENSE_FFMPEG.txt` を参照してください。

---

## リリースノート

### v2.1.0-beta
- Windows ランチャー exe 追加（初回セットアップ・アップデート・起動を自動管理）
  - Python・依存ライブラリ・FFmpeg をすべて自動取得
  - セットアップ先: `ドキュメント\videoConverter\`（管理者権限不要）
  - ※ベータ版: 他環境でのテスト中

### v2.0.2
- セットアップ失敗時のエラーメッセージを改善（venv作成失敗の原因を詳細表示）
- Windows Store Pythonスタブの検出と案内を追加
- Python バージョン検出を 3.10〜3.14 に拡張

### v2.0.1
- プリセット管理ダイアログ追加（ツールメニュー → プリセットを管理...）
  - ユーザープリセットの並び替え・編集・削除・エクスポート/インポート
- プリセット行に「上書き」ボタン追加
- インポートが旧フォーマット（user_presetsキー）のファイルにも対応

### v2.0.0
- UI全面改修
- 複数フォーマット（WebM/MP4/WebP/HLS）の一括変換に対応
- FPS削減オプション追加
- ffprobeによる映像情報表示（解像度・fps・コーデック）
- 圧縮統計のフォーマット別表示、HLSサイズ計算修正
- ユーザープリセットの旧フォーマット自動マイグレーション
- ワンクリックセットアップ（install_win.bat / install_mac.command）
