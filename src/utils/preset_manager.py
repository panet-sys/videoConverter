"""
プリセット管理モジュール
"""
import json
import os
from typing import Dict, List, Any, Optional
from ..utils.config import CONFIG_DIR
from ..utils.logger import logger


class PresetManager:
    """プリセット設定の管理クラス"""

    def __init__(self):
        self.presets_file = os.path.join(CONFIG_DIR, "presets.json")
        self.settings_file = os.path.join(CONFIG_DIR, "settings.json")
        self.default_presets = self._get_default_presets()
        self.user_presets = {}
        self.last_selected_preset = "カスタム"  # デフォルトは「カスタム」
        self.load_presets()
        self.load_settings()

    def _get_default_presets(self) -> Dict[str, Dict[str, Any]]:
        """デフォルトプリセット設定"""
        return {
            "軽量化": {
                "description": "軽量化 (640x360, 500kbps, 中品質)",
                "size": "640x360",
                "bitrate": 500,
                "quality": "中 (CRF 25)",
                "format": "WebM",
                "audio_bitrate": "128",
                "audio_channels": "自動",
                "keep_aspect": True,
                "category": "軽量"
            },
            "標準軽量": {
                "description": "標準軽量 (854x480, 750kbps, 中品質)",
                "size": "854x480",
                "bitrate": 750,
                "quality": "中 (CRF 25)",
                "format": "WebM",
                "audio_bitrate": "128",
                "audio_channels": "自動",
                "keep_aspect": True,
                "category": "標準"
            },
            "標準": {
                "description": "標準 (1280x720, 1000kbps, 中品質)",
                "size": "1280x720",
                "bitrate": 1000,
                "quality": "中 (CRF 25)",
                "format": "WebM",
                "audio_bitrate": "128",
                "audio_channels": "自動",
                "keep_aspect": True,
                "category": "標準"
            },
            "高品質": {
                "description": "高品質 (1280x720, 1500kbps, 高品質)",
                "size": "1280x720",
                "bitrate": 1500,
                "quality": "高 (CRF 15)",
                "format": "WebM",
                "audio_bitrate": "160",
                "audio_channels": "自動",
                "keep_aspect": True,
                "category": "高品質"
            },
            "YouTube用": {
                "description": "YouTube用 (1280x720, 2000kbps, 高品質)",
                "size": "1280x720",
                "bitrate": 2000,
                "quality": "高 (CRF 15)",
                "format": "MP4",
                "audio_bitrate": "192",
                "audio_channels": "ステレオ",
                "keep_aspect": True,
                "category": "配信"
            },
            "モバイル用": {
                "description": "モバイル用 (640x360, 400kbps, 低品質)",
                "size": "640x360",
                "bitrate": 400,
                "quality": "低 (CRF 35)",
                "format": "MP4",
                "audio_bitrate": "96",
                "audio_channels": "モノラル",
                "keep_aspect": True,
                "category": "モバイル"
            },
            "WebP 実写動画": {
                "description": "WebP 実写動画 (1280x720, 高品質, 実写最適化)",
                "size": "1280x720",
                "bitrate": 0,
                "quality": "高品質 (Q15)",
                "format": "WebP",
                "audio_bitrate": "128",
                "audio_channels": "音声なし",
                "keep_aspect": True,
                "webp_preset": "実写動画",
                "category": "WebP"
            },
            "WebP アニメ": {
                "description": "WebP アニメ (1280x720, 高品質, アニメ最適化)",
                "size": "1280x720",
                "bitrate": 0,
                "quality": "高品質 (Q15)",
                "format": "WebP",
                "audio_bitrate": "128",
                "audio_channels": "音声なし",
                "keep_aspect": True,
                "webp_preset": "アニメ",
                "category": "WebP"
            },
            "WebP 汎用": {
                "description": "WebP 汎用 (1280x720, 中品質, 標準設定)",
                "size": "1280x720",
                "bitrate": 0,
                "quality": "中品質 (Q30)",
                "format": "WebP",
                "audio_bitrate": "128",
                "audio_channels": "音声なし",
                "keep_aspect": True,
                "webp_preset": "汎用",
                "category": "WebP"
            }
        }

    def load_presets(self):
        """プリセット設定を読み込み"""
        try:
            if os.path.exists(self.presets_file):
                with open(self.presets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_presets = data.get('user_presets', {})
                logger.log(f"プリセット設定を読み込みました: {len(self.user_presets)}個のユーザープリセット")
            else:
                # 初回起動時はデフォルト設定で設定ファイルを作成
                self.save_presets()
                logger.log("デフォルトプリセット設定を作成しました")
        except Exception as e:
            logger.log(f"プリセット設定の読み込みに失敗: {str(e)}", "ERROR")
            self.user_presets = {}

    def save_presets(self):
        """プリセット設定を保存"""
        try:
            # 設定ディレクトリが存在しない場合は作成
            os.makedirs(os.path.dirname(self.presets_file), exist_ok=True)

            data = {
                "version": "1.0",
                "default_presets": self.default_presets,
                "user_presets": self.user_presets,
                "metadata": {
                    "created": "2025-05-31",
                    "description": "動画変換ツール プリセット設定ファイル"
                }
            }

            with open(self.presets_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.log("プリセット設定を保存しました")
        except Exception as e:
            logger.log(f"プリセット設定の保存に失敗: {str(e)}", "ERROR")

    def get_all_presets(self) -> Dict[str, Dict[str, Any]]:
        """すべてのプリセット（デフォルト+ユーザー）を取得"""
        all_presets = self.default_presets.copy()
        all_presets.update(self.user_presets)
        return all_presets

    def get_preset_names(self) -> List[str]:
        """プリセット名のリストを取得（ユーザープリセットを先頭に）"""
        presets = self.get_all_presets()
        # カテゴリごとに分類してソート
        categorized = {}
        for name, preset in presets.items():
            category = preset.get('category', 'その他')
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(name)

        # ユーザープリセットを先頭に、その後デフォルトプリセット
        result = []

        # 1. ユーザープリセットを先頭に追加
        if 'ユーザー' in categorized:
            result.extend(sorted(categorized['ユーザー']))

        # 2. デフォルトプリセットをカテゴリ順に追加
        default_category_order = ['軽量', '標準', '高品質', '配信', 'モバイル', 'WebP', 'その他']

        for category in default_category_order:
            if category in categorized and category != 'ユーザー':
                result.extend(sorted(categorized[category]))

        result.append("カスタム")  # 最後にカスタムを追加
        return result

    def get_preset(self, name: str) -> Optional[Dict[str, Any]]:
        """指定名のプリセットを取得"""
        if name == "カスタム":
            return None

        all_presets = self.get_all_presets()
        return all_presets.get(name)

    def add_user_preset(self, name: str, settings: Dict[str, Any]):
        """ユーザープリセットを追加"""
        if name in self.default_presets:
            raise ValueError(f"デフォルトプリセット名 '{name}' は使用できません")

        preset_data = settings.copy()
        preset_data['category'] = 'ユーザー'
        preset_data['description'] = f"ユーザー定義: {name}"

        self.user_presets[name] = preset_data
        self.save_presets()
        logger.log(f"ユーザープリセット '{name}' を追加しました")

    def delete_user_preset(self, name: str):
        """ユーザープリセットを削除"""
        if name in self.default_presets:
            raise ValueError(f"デフォルトプリセット '{name}' は削除できません")

        if name in self.user_presets:
            del self.user_presets[name]
            self.save_presets()
            logger.log(f"ユーザープリセット '{name}' を削除しました")

    def export_presets(self, file_path: str):
        """プリセットをエクスポート"""
        try:
            export_data = {
                "version": "1.0",
                "exported_presets": self.user_presets,
                "export_date": "2025-05-31"
            }

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            logger.log(f"プリセットをエクスポートしました: {file_path}")
        except Exception as e:
            logger.log(f"プリセットのエクスポートに失敗: {str(e)}", "ERROR")
            raise

    def import_presets(self, file_path: str):
        """プリセットをインポート"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            imported_presets = data.get('exported_presets', {})
            imported_count = 0

            for name, preset in imported_presets.items():
                if name not in self.default_presets:  # デフォルトプリセットと重複しない場合のみ
                    self.user_presets[name] = preset
                    imported_count += 1

            if imported_count > 0:
                self.save_presets()
                logger.log(f"プリセットをインポートしました: {imported_count}個")
            else:
                logger.log("インポート可能な新しいプリセットがありませんでした")

        except Exception as e:
            logger.log(f"プリセットのインポートに失敗: {str(e)}", "ERROR")
            raise

    def validate_preset(self, preset: Dict[str, Any]) -> bool:
        """プリセット設定の妥当性を検証"""
        required_fields = ['size', 'bitrate', 'quality', 'format', 'audio_bitrate', 'audio_channels']

        for field in required_fields:
            if field not in preset:
                return False

        # 値の範囲チェック
        if not isinstance(preset['bitrate'], int) or preset['bitrate'] < 100 or preset['bitrate'] > 10000:
            return False

        if preset['format'] not in ['WebM', 'MP4', 'WebP']:
            return False

        return True

    def load_settings(self):
        """アプリケーション設定を読み込み"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.last_selected_preset = data.get('last_selected_preset', 'カスタム')
                logger.log(f"設定を読み込みました: 最後に選択されたプリセット '{self.last_selected_preset}'")
            else:
                # 初回起動時はデフォルト設定で設定ファイルを作成
                self.last_selected_preset = "カスタム"
                self.save_settings()
                logger.log("デフォルト設定を作成しました")
        except Exception as e:
            logger.log(f"設定の読み込みに失敗: {str(e)}", "ERROR")
            self.last_selected_preset = "カスタム"

    def save_settings(self):
        """アプリケーション設定を保存"""
        try:
            # 設定ディレクトリが存在しない場合は作成
            os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)

            data = {
                "version": "1.0",
                "last_selected_preset": self.last_selected_preset,
                "metadata": {
                    "created": "2025-05-31",
                    "description": "動画変換ツール アプリケーション設定ファイル"
                }
            }

            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.log("設定を保存しました")
        except Exception as e:
            logger.log(f"設定の保存に失敗: {str(e)}", "ERROR")

    def set_last_selected_preset(self, preset_name: str):
        """最後に選択されたプリセットを設定"""
        self.last_selected_preset = preset_name
        self.save_settings()

    def get_last_selected_preset(self) -> str:
        """最後に選択されたプリセットを取得"""
        # プリセットが存在するかチェック
        if self.last_selected_preset != "カスタム":
            all_presets = self.get_all_presets()
            if self.last_selected_preset not in all_presets:
                # 存在しない場合はカスタムに戻す
                self.last_selected_preset = "カスタム"
                self.save_settings()

        return self.last_selected_preset
