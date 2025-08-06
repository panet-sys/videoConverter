"""
ロギング機能モジュール
"""
import os
import datetime
from .config import LOG_DIR


class Logger:
    def __init__(self, clear_on_init=False):
        # 現在のタイムスタンプでログファイル名を生成
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # ログファイルパス設定（config.pyのLOG_DIRを使用）
        self.session_log_file = os.path.join(LOG_DIR, f'conversion_{timestamp}.log')
        self.latest_log_file = os.path.join(LOG_DIR, 'latest_conversion.log')
        
        # 旧形式互換用（プロジェクトルート）
        try:
            from .config import APP_DIR
            self.log_file = os.path.join(APP_DIR, 'conversion_log.txt')
        except ImportError:
            # フォールバック：相対パス
            self.log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'conversion_log.txt')
        
        self.gui_callback = None
        self.initialized = False
        self.session_logs = []  # セッション中のログを保持

        # ログディレクトリの存在確認・作成
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            print(f"ログディレクトリ確認: {LOG_DIR}")
        except Exception as e:
            print(f"ログディレクトリ作成エラー: {e}")

        # 初期化時にログクリアを指定された場合
        if clear_on_init:
            self.clear_log_file()
        
        # セッション開始ログ
        self.log("=" * 80, "SESSION")
        self.log(f"動画変換セッション開始 - {timestamp}", "SESSION")
        self.log(f"ログファイル: {self.session_log_file}", "SESSION")
        self.log("=" * 80, "SESSION")

    def clear_log_file(self):
        """ログファイルをクリアする"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("")
        except Exception as e:
            print(f"ログファイルのクリアエラー: {e}")

    def set_gui_callback(self, callback):
        """GUIにログを表示するコールバック関数を設定"""
        self.gui_callback = callback
        # 初回のGUI設定時にログファイルをクリア
        if not self.initialized:
            self.clear_log_file()
            self.initialized = True

    def log(self, message, level="INFO"):
        """ログを記録する"""
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] [{level}] {message}"

        # セッションログに追加
        self.session_logs.append(log_message)

        # コンソール出力
        print(log_message)

        # GUIへの出力
        if self.gui_callback:
            self.gui_callback(message)

        # ファイルに記録（複数箇所）
        log_files = [
            self.log_file,          # 旧形式（互換性）
            self.session_log_file,  # セッション専用ログ
            self.latest_log_file    # 最新ログ（上書き用）
        ]
        
        for log_file in log_files:
            try:
                mode = 'a' if log_file != self.latest_log_file else 'w'
                with open(log_file, mode, encoding='utf-8') as f:
                    if log_file == self.latest_log_file:
                        # 最新ログファイルは全セッションログを書き直し
                        f.write('\n'.join(self.session_logs) + '\n')
                    else:
                        # 通常ログファイルは追記
                        f.write(log_message + "\n")
            except Exception as e:
                print(f"ログファイル({log_file})への書き込みエラー: {e}")

    def start_conversion_log(self, input_file, output_file):
        """個別変換ログファイルを開始"""
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            base_name = os.path.splitext(os.path.basename(input_file))[0]
            self.conversion_log_file = os.path.join(LOG_DIR, f'conversion_{base_name}_{timestamp}.log')
            
            with open(self.conversion_log_file, 'w', encoding='utf-8') as f:
                f.write(f"変換ログ: {input_file} -> {output_file}\n")
                f.write(f"開始時刻: {timestamp}\n")
                f.write("=" * 80 + "\n")
            
            return self.conversion_log_file
        except Exception as e:
            print(f"個別変換ログ作成エラー: {e}")
            return None

    def log_conversion(self, message, level="INFO"):
        """個別変換ログに記録"""
        if hasattr(self, 'conversion_log_file') and self.conversion_log_file:
            try:
                timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                log_message = f"[{timestamp}] [{level}] {message}"
                
                with open(self.conversion_log_file, 'a', encoding='utf-8') as f:
                    f.write(log_message + "\n")
            except Exception as e:
                print(f"個別変換ログ書き込みエラー: {e}")
        
        # 通常ログにも記録
        self.log(message, level)

    def save_session_log(self):
        """セッション終了時にログを保存"""
        try:
            # セッション終了ログ
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.log("=" * 80, "SESSION")
            self.log(f"動画変換セッション終了 - {timestamp}", "SESSION")
            self.log("=" * 80, "SESSION")
            
            # セッションログファイルの最終保存
            with open(self.session_log_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.session_logs) + '\n')
            
            print(f"セッションログを保存しました: {self.session_log_file}")
            return self.session_log_file
        except Exception as e:
            print(f"セッションログ保存エラー: {e}")
            return None

    def get_session_logs(self):
        """セッション中のログを取得"""
        return self.session_logs.copy()

    def cleanup_old_logs(self, keep_days=7):
        """古いログファイルを削除（デフォルト7日保持）"""
        try:
            import glob
            import time
            
            log_pattern = os.path.join(LOG_DIR, 'conversion_*.log')
            log_files = glob.glob(log_pattern)
            
            cutoff_time = time.time() - (keep_days * 24 * 60 * 60)
            deleted_count = 0
            
            for log_file in log_files:
                try:
                    if os.path.getctime(log_file) < cutoff_time:
                        os.remove(log_file)
                        deleted_count += 1
                except:
                    continue
            
            if deleted_count > 0:
                print(f"{deleted_count}個の古いログファイルを削除しました")
            
            return deleted_count
                
        except Exception as e:
            print(f"ログクリーンアップエラー: {e}")
            return 0

    def cleanup_logs_by_count(self, max_files=50):
        """ログファイル数による削除（古いものから削除）"""
        try:
            import glob
            
            log_pattern = os.path.join(LOG_DIR, 'conversion_*.log')
            log_files = glob.glob(log_pattern)
            
            if len(log_files) <= max_files:
                return 0
            
            # ファイルを作成時間でソート（古い順）
            log_files.sort(key=lambda x: os.path.getctime(x))
            
            # 古いファイルから削除
            files_to_delete = log_files[:len(log_files) - max_files]
            deleted_count = 0
            
            for log_file in files_to_delete:
                try:
                    os.remove(log_file)
                    deleted_count += 1
                except:
                    continue
            
            if deleted_count > 0:
                print(f"{deleted_count}個のログファイルを削除しました（ファイル数制限）")
            
            return deleted_count
                
        except Exception as e:
            print(f"ログファイル数制限クリーンアップエラー: {e}")
            return 0

    def auto_cleanup_logs(self):
        """設定に基づく自動ログクリーンアップ"""
        try:
            from .log_config import log_config
            
            if not log_config.auto_cleanup_enabled:
                return 0
            
            total_deleted = 0
            
            # ファイル数による削除
            total_deleted += self.cleanup_logs_by_count(log_config.max_log_files)
            
            # 日数による削除
            total_deleted += self.cleanup_old_logs(log_config.cleanup_days)
            
            return total_deleted
            
        except Exception as e:
            print(f"自動ログクリーンアップエラー: {e}")
            return 0


# ロガーのシングルトンインスタンス
logger = Logger()
