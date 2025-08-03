"""
ログ管理設定モジュール
"""
import os
import json
from .config import CONFIG_DIR

LOG_CONFIG_FILE = os.path.join(CONFIG_DIR, "log_config.json")

class LogConfig:
    def __init__(self):
        self.auto_cleanup_enabled = True
        self.max_log_files = 50
        self.cleanup_days = 7
        self.load_config()

    def load_config(self):
        """設定ファイルから設定を読み込み"""
        try:
            if os.path.exists(LOG_CONFIG_FILE):
                with open(LOG_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.auto_cleanup_enabled = config.get('auto_cleanup_enabled', True)
                    self.max_log_files = config.get('max_log_files', 50)
                    self.cleanup_days = config.get('cleanup_days', 7)
        except Exception as e:
            print(f"ログ設定読み込みエラー: {e}")
            # デフォルト値を使用

    def save_config(self):
        """設定ファイルに設定を保存"""
        try:
            config = {
                'auto_cleanup_enabled': self.auto_cleanup_enabled,
                'max_log_files': self.max_log_files,
                'cleanup_days': self.cleanup_days
            }
            with open(LOG_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"ログ設定保存エラー: {e}")
            return False

    def get_config(self):
        """現在の設定を取得"""
        return {
            'auto_cleanup_enabled': self.auto_cleanup_enabled,
            'max_log_files': self.max_log_files,
            'cleanup_days': self.cleanup_days
        }

    def update_config(self, auto_cleanup_enabled=None, max_log_files=None, cleanup_days=None):
        """設定を更新"""
        if auto_cleanup_enabled is not None:
            self.auto_cleanup_enabled = auto_cleanup_enabled
        if max_log_files is not None:
            self.max_log_files = max_log_files
        if cleanup_days is not None:
            self.cleanup_days = cleanup_days
        
        return self.save_config()

# シングルトンインスタンス
log_config = LogConfig()