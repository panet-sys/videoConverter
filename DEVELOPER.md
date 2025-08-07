# 開発者ガイド - 動画変換ツール（ポータブル版）

このドキュメントは、ポータブル対応動画変換ツールの開発・保守・拡張を行う開発者向けの技術情報をまとめています。

## 🏗️ アーキテクチャ概要

### レイヤー構造
```
┌─────────────────────────────────────┐
│           GUI層 (Tkinter)          │
├─────────────────────────────────────┤
│        ビジネスロジック層           │
│  ├── 変換エンジン                   │
│  ├── プリセット管理                 │
│  └── ファイルサイズ予測             │
├─────────────────────────────────────┤
│           データ層                  │
│  ├── 設定管理 (JSON)               │
│  ├── ログ管理                       │
│  └── FFmpeg バイナリ管理           │
└─────────────────────────────────────┘
```

### アーキテクチャの特徴
- **ポータブル設計**: Python埋め込み版による完全スタンドアロン動作
- **分離設計**: GUI、ビジネスロジック、データ層の明確な分離
- **外部設定**: JSONファイルによる設定の外部化
- **エラーハンドリング**: 包括的なエラー処理とログ記録
- **拡張性**: プリセット追加、新機能統合の容易性
- **テスタビリティ**: 各層の独立性により単体テストが容易

## 📁 モジュール構造

### GUI層 (`src/gui/`)
| ファイル | 責務 | 主要クラス/関数 |
|---------|------|----------------|
| `main_app.py` | メインアプリケーション、全体制御 | `VideoConverterApp` |
| `file_list_panel.py` | ファイル選択・一覧表示 | `FileListPanel` |
| `settings_panel.py` | 設定UI、プリセット管理UI | `SettingsPanel` |
| `progress_panel.py` | 変換進捗表示 | `ProgressPanel` |
| `log_panel.py` | ログ表示 | `LogPanel` |
| `info_panel.py` | ファイル情報・サイズ予測表示 | `InfoPanel` |

### 変換層 (`src/converter/`)
| ファイル | 責務 | 主要クラス/関数 |
|---------|------|----------------|
| `video_converter.py` | 動画変換メインロジック | `VideoConverter` |
| `ffmpeg_manager.py` | FFmpegバイナリ管理 | `FFmpegManager` |
| `size_estimator.py` | ファイルサイズ予測エンジン | `SizeEstimator` |

### ユーティリティ層 (`src/utils/`)
| ファイル | 責務 | 主要クラス/関数 |
|---------|------|----------------|
| `preset_manager.py` | プリセット管理、CRUD操作 | `PresetManager` |
| `config.py` | アプリケーション設定管理 | `ConfigManager` |
| `logger.py` | ログ機能 | `Logger` |

## 🔧 設定ファイル構造

### `config/presets.json`
```json
{
  "presets": [
    {
      "name": "プリセット名",
      "resolution": "1920x1080",
      "quality": "medium",
      "format": "webm",
      "audio_bitrate": 128,
      "audio_channels": "auto",
      "custom_bitrate": null,
      "is_user_preset": true
    }
  ]
}
```

### `config/settings.json`
```json
{
  "last_selected_preset": "プリセット名",
  "window_geometry": "800x600+100+100",
  "auto_clear_logs": true
}
```

## 🛠️ 開発環境セットアップ

### ポータブル版の仕組み
このツールは**Python埋め込み版**を使用してポータブル対応を実現しています：

1. **setup_portable.bat**: Python 3.11.9埋め込み版の自動ダウンロード・設定
2. **run_cui.bat**: ポータブル版Python環境でのアプリケーション実行
3. **python-portable/**: Python埋め込み版とライブラリの格納ディレクトリ

### 前提条件
- **開発時**: Python 3.7以上
- **エンドユーザー**: Python環境不要（自動セットアップ）
- Git
- Windows環境推奨（FFmpegバイナリ同梱）

### 開発環境構築
```bash
# リポジトリクローン
git clone <repository-url>
cd 2webm

# ポータブル版セットアップ（エンドユーザー向け）
setup_portable.bat

# または開発用仮想環境作成
python -m venv venv
source venv/Scripts/activate  # Windows (Git Bash)

# 依存関係インストール（標準ライブラリのみ使用のため不要）
# pip install -r requirements.txt

# アプリケーション起動（ポータブル版）
run_cui.bat

# または開発用起動
python main.py
```

### 推奨開発ツール
- **IDE**: Visual Studio Code, PyCharm
- **リンター**: flake8, pylint
- **フォーマッター**: black, autopep8
- **型チェック**: mypy

## 📝 コーディング規約

### Pythonスタイル
- PEP 8準拠
- 関数名・変数名: `snake_case`
- クラス名: `PascalCase`
- 定数: `UPPER_CASE`
- プライベート属性: `_private`

### ドキュメント規約
```python
def convert_video(input_path: str, output_path: str, settings: dict) -> bool:
    """
    動画ファイルを変換する
    
    Args:
        input_path (str): 入力ファイルパス
        output_path (str): 出力ファイルパス
        settings (dict): 変換設定
        
    Returns:
        bool: 変換成功時True、失敗時False
        
    Raises:
        FileNotFoundError: 入力ファイルが見つからない場合
        ValueError: 設定値が不正な場合
    """
    pass
```

### ログ使用規約
```python
# ログレベル使い分け
logger.debug("詳細なデバッグ情報")
logger.info("一般的な実行情報")
logger.warning("警告（続行可能）")
logger.error("エラー（機能停止）")
logger.critical("致命的エラー（アプリ停止）")
```

## 🧪 テスト戦略

### テスト構造
```
tests/
├── unit/           # 単体テスト
│   ├── test_preset_manager.py
│   ├── test_size_estimator.py
│   └── test_config.py
├── integration/    # 統合テスト
│   ├── test_conversion_flow.py
│   └── test_gui_integration.py
└── fixtures/       # テストデータ
    ├── sample_videos/
    └── test_configs/
```

### テスト実行
```bash
# 全テスト実行
python -m pytest

# カバレッジ測定
python -m pytest --cov=src

# 特定モジュールテスト
python -m pytest tests/unit/test_preset_manager.py
```

## 🔄 新機能追加ガイド

### 1. プリセット拡張
新しい設定項目をプリセットに追加する場合：

1. `preset_manager.py`の`DEFAULT_PRESETS`に新項目追加
2. `settings_panel.py`でUI要素追加
3. `video_converter.py`で変換ロジック更新
4. `size_estimator.py`でサイズ予測ロジック更新

### 2. GUI拡張
新しいパネルを追加する場合：

1. `src/gui/`に新パネルファイル作成
2. `main_app.py`で新パネルをレイアウトに追加
3. 必要に応じてイベントハンドリング実装

### 3. 変換エンジン拡張
新しい出力フォーマット追加：

1. `video_converter.py`に新フォーマット処理追加
2. `size_estimator.py`でサイズ予測対応
3. `settings_panel.py`でUI選択肢追加
4. テストケース追加

## 🐛 デバッグガイド

### ログ確認
```bash
# リアルタイムログ監視
tail -f config/logs/app.log

# エラーログフィルタ
grep -i error config/logs/app.log
```

### 一般的な問題と解決法

#### プリセット読み込みエラー
```python
# config/presets.jsonのバックアップ確認
# JSONシンタックス検証
import json
with open('config/presets.json', 'r', encoding='utf-8') as f:
    data = json.load(f)  # パースエラーが表示される
```

#### FFmpeg実行エラー
```python
# FFmpegパス確認
from src.converter.ffmpeg_manager import FFmpegManager
manager = FFmpegManager()
print(manager.get_ffmpeg_path())  # パス確認
```

#### GUI応答停止
- 長時間処理は別スレッドで実行
- `threading.Thread`または`concurrent.futures`使用
- GUIスレッドでの重い処理を避ける

## 📦 リリース・デプロイ

### ビルド手順
```bash
# 依存関係確認
pip freeze > requirements.txt

# 実行ファイル作成（PyInstaller使用予定）
pyinstaller --onefile --windowed main.py

# アーカイブ作成
zip -r video-converter-v1.0.zip src/ config/ tools/ main.py README.md
```

### バージョン管理
- セマンティックバージョニング採用
- タグ形式: `v1.0.0`
- ブランチ戦略: Git Flow

## 🔒 セキュリティ考慮事項

### ファイルパス処理
- パストラバーサル攻撃防止
- 入力ファイルパス検証
- 出力ディレクトリ制限

### 外部コマンド実行
- FFmpegコマンドインジェクション防止
- 引数のエスケープ処理
- 実行権限の最小化

## 🤝 コントリビューション

### プルリクエスト手順
1. フォーク・ブランチ作成
2. 機能実装・テスト追加
3. ドキュメント更新
4. プルリクエスト作成

### コードレビュー観点
- 機能性：要件を満たしているか
- 保守性：可読性・拡張性
- 安全性：エラーハンドリング
- パフォーマンス：効率性
- テスト：カバレッジ・品質

## 📚 参考資料

### 外部ライブラリドキュメント
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [Python Threading](https://docs.python.org/3/library/threading.html)

### 関連技術資料
- [VP9 Encoding Guide](https://developers.google.com/media/vp9)
- [H.264 Best Practices](https://trac.ffmpeg.org/wiki/Encode/H.264)
- [Audio Codec Comparison](https://trac.ffmpeg.org/wiki/AudioChannelManipulation)

---

このドキュメントは開発の進行に合わせて更新されます。質問や改善提案があれば、Issueまたはプルリクエストでお知らせください。