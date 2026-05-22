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
        """ユーザープリセット設定を読み込み（旧フォーマットは自動マイグレーション）"""
        try:
            if os.path.exists(self.user_presets_file):
                with open(self.user_presets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                raw_presets = data.get('user_presets', {})

                # 旧フォーマット検出：いずれかのプリセットに format フィールドがある、
                # または fps / formats フィールドが欠けている場合にマイグレーションを実行
                needs_migration = any(
                    'format' in p or 'formats' not in p or 'fps' not in p
                    for p in raw_presets.values()
                )

                if needs_migration:
                    self.user_presets = {
                        name: self._migrate_preset(preset)
                        for name, preset in raw_presets.items()
                    }
                    self.save_user_presets()
                    logger.log(f"ユーザープリセットを新フォーマットへ移行しました: {len(self.user_presets)}個")
                else:
                    self.user_presets = raw_presets
                    logger.log(f"ユーザープリセット設定を読み込みました: {len(self.user_presets)}個")
            else:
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

        # デフォルトプリセットと同じキー順序で構築
        preset_data: Dict[str, Any] = {
            'description': f"ユーザー定義: {name}",
            'size': settings.get('size', '原寸'),
            'bitrate': settings.get('bitrate', 0),
            'quality': settings.get('quality', '中 (CRF 25)'),
            'audio_bitrate': settings.get('audio_bitrate', '128'),
            'audio_channels': settings.get('audio_channels', '自動'),
            'keep_aspect': settings.get('keep_aspect', True),
            'trim_mode': settings.get('trim_mode', 'pad'),
            'fps': settings.get('fps', '元のまま'),
        }

        # formatsフィールドは存在する場合のみ追加
        if 'formats' in settings:
            preset_data['formats'] = settings['formats']

        # webp_presetフィールドは存在する場合のみ追加
        if 'webp_preset' in settings:
            preset_data['webp_preset'] = settings['webp_preset']

        preset_data['category'] = 'ユーザー'

        self.user_presets[name] = preset_data
        self.save_user_presets()
        logger.log(f"ユーザープリセット '{name}' を追加しました")

    def update_user_preset(self, name: str, preset_data: dict):
        """既存ユーザープリセットを上書き更新"""
        if name not in self.user_presets:
            raise ValueError(f"プリセット '{name}' が見つかりません")
        self.user_presets[name] = preset_data
        self.save_user_presets()
        logger.log(f"ユーザープリセット '{name}' を更新しました")

    def reorder_user_presets(self, new_order: list):
        """ユーザープリセットの表示順を変更"""
        reordered = {name: self.user_presets[name] for name in new_order if name in self.user_presets}
        for name, data in self.user_presets.items():
            if name not in reordered:
                reordered[name] = data
        self.user_presets = reordered
        self.save_user_presets()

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
        """プリセットをインポート（旧フォーマットは自動マイグレーション）"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            imported_presets = data.get('exported_presets') or data.get('user_presets', {})
            imported_count = 0

            for name, preset in imported_presets.items():
                if name not in self.default_presets:
                    self.user_presets[name] = self._migrate_preset(preset)
                    imported_count += 1

            if imported_count > 0:
                self.save_user_presets()
                logger.log(f"プリセットをインポートしました: {imported_count}個")
            else:
                logger.log("インポート可能な新しいプリセットがありませんでした")

        except Exception as e:
            logger.log(f"プリセットのインポートに失敗: {str(e)}", "ERROR")
            raise

    @staticmethod
    def _migrate_preset(preset: Dict[str, Any]) -> Dict[str, Any]:
        """旧フォーマットのプリセットを現行フォーマットに変換"""
        migrated = dict(preset)

        # format (文字列・小文字) → formats (リスト・大文字)
        fmt_map = {'webm': 'WebM', 'mp4': 'MP4', 'webp': 'WebP', 'hls': 'HLS'}
        if 'format' in migrated:
            if 'formats' not in migrated:
                old_fmt = migrated['format'].lower()
                migrated['formats'] = [fmt_map.get(old_fmt, 'WebM')]
            del migrated['format']

        # fps フィールドがなければデフォルト値を補完
        if 'fps' not in migrated:
            migrated['fps'] = '元のまま'

        # quality の正規化（短縮形 → フルラベル）
        quality_map = {
            '高': '高 (CRF 15)',
            '中': '中 (CRF 25)',
            '低': '低 (CRF 35)',
            'Lossless': '最高品質 (Lossless)',
        }
        if migrated.get('quality') in quality_map:
            migrated['quality'] = quality_map[migrated['quality']]

        return migrated

    def validate_preset(self, preset: Dict[str, Any]) -> bool:
        """プリセット設定の妥当性を検証"""
        required_fields = ['size', 'bitrate', 'quality', 'audio_bitrate', 'audio_channels']

        for field in required_fields:
            if field not in preset:
                return False

        # 値の範囲チェック
        if not isinstance(preset['bitrate'], int) or preset['bitrate'] < 0 or preset['bitrate'] > 10000:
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
