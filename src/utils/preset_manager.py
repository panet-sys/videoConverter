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
        self.user_presets_file = os.path.join(CONFIG_DIR, "user-presets.json")
        self.settings_file = os.path.join(CONFIG_DIR, "settings.json")
        self.default_presets = {}
        self.user_presets = {}
        self.last_selected_preset = "カスタム"  # デフォルトは「カスタム」
        self.load_presets()
        self.load_user_presets()
        self.load_settings()


    def load_presets(self):
        """デフォルトプリセット設定を読み込み"""
        try:
            print(f"デフォルトプリセットファイル確認: {self.presets_file}")
            if os.path.exists(self.presets_file):
                with open(self.presets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.default_presets = data.get('default_presets', {})
                logger.log(f"デフォルトプリセット設定を読み込みました: {len(self.default_presets)}個")
                print(f"読み込み完了: {list(self.default_presets.keys())}")
            else:
                # 初回起動時は空のデフォルトプリセット
                self.default_presets = {}
                logger.log(f"デフォルトプリセットファイルが見つかりません: {self.presets_file}")
                print(f"プリセットファイルが見つかりません: {self.presets_file}")
                # CONFIG_DIRの内容を確認
                config_dir = os.path.dirname(self.presets_file)
                if os.path.exists(config_dir):
                    print(f"CONFIGディレクトリの内容: {os.listdir(config_dir)}")
                else:
                    print(f"CONFIGディレクトリが存在しません: {config_dir}")
        except Exception as e:
            logger.log(f"デフォルトプリセット設定の読み込みに失敗: {str(e)}", "ERROR")
            print(f"プリセット読み込みエラー: {e}")
            self.default_presets = {}

    def load_user_presets(self):
        """ユーザープリセット設定を読み込み"""
        try:
            if os.path.exists(self.user_presets_file):
                with open(self.user_presets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_presets = data.get('user_presets', {})
                logger.log(f"ユーザープリセット設定を読み込みました: {len(self.user_presets)}個")
            else:
                # ユーザープリセットが存在しない場合は空で初期化
                self.user_presets = {}
                logger.log("ユーザープリセットファイルが見つかりません（正常）")
        except Exception as e:
            logger.log(f"ユーザープリセット設定の読み込みに失敗: {str(e)}", "ERROR")
            self.user_presets = {}

    def save_user_presets(self):
        """ユーザープリセット設定を保存"""
        try:
            # 設定ディレクトリが存在しない場合は作成
            os.makedirs(os.path.dirname(self.user_presets_file), exist_ok=True)

            data = {
                "version": "1.0",
                "user_presets": self.user_presets,
                "metadata": {
                    "created": "2025-08-05",
                    "description": "動画変換ツール ユーザープリセット設定ファイル"
                }
            }

            with open(self.user_presets_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.log("ユーザープリセット設定を保存しました")
        except Exception as e:
            logger.log(f"ユーザープリセット設定の保存に失敗: {str(e)}", "ERROR")

    def get_all_presets(self) -> Dict[str, Dict[str, Any]]:
        """すべてのプリセット（デフォルト+ユーザー）を取得"""
        all_presets = self.default_presets.copy()
        all_presets.update(self.user_presets)
        return all_presets

    def get_preset_names(self) -> List[str]:
        """プリセット名のリストを取得（JSONの順番を維持）"""
        result = []

        # 1. ユーザープリセットを先頭に追加（JSONの順番を維持）
        for name in self.user_presets.keys():
            result.append(name)

        # 2. デフォルトプリセットを追加（JSONの順番を維持）
        for name in self.default_presets.keys():
            result.append(name)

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

        # trim_modeが設定されていない場合はデフォルトで"pad"を設定
        if 'trim_mode' not in preset_data:
            preset_data['trim_mode'] = 'pad'

        self.user_presets[name] = preset_data
        self.save_user_presets()
        logger.log(f"ユーザープリセット '{name}' を追加しました")

    def delete_user_preset(self, name: str):
        """ユーザープリセットを削除"""
        if name in self.default_presets:
            raise ValueError(f"デフォルトプリセット '{name}' は削除できません")

        if name in self.user_presets:
            del self.user_presets[name]
            self.save_user_presets()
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
                self.save_user_presets()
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
        if not isinstance(preset['bitrate'], int) or preset['bitrate'] < 0 or preset['bitrate'] > 10000:
            return False

        if preset['format'] not in ['WebM', 'MP4', 'WebP', 'HLS']:
            return False

        # trim_modeの妥当性チェック（オプション）
        if 'trim_mode' in preset and preset['trim_mode'] not in ['pad', 'crop']:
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
