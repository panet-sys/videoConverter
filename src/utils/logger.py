"""
ロギング機能モジュール
"""
import os
import datetime


class Logger:
    def __init__(self, clear_on_init=False):
        self.log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'conversion_log.txt')
        self.gui_callback = None
        self.initialized = False

        # 初期化時にログクリアを指定された場合
        if clear_on_init:
            self.clear_log_file()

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

        # コンソール出力
        print(log_message)

        # GUIへの出力
        if self.gui_callback:
            self.gui_callback(message)

        # ファイルに記録
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_message + "\n")
        except Exception as e:
            print(f"ログファイルへの書き込みエラー: {e}")


# ロガーのシングルトンインスタンス
logger = Logger()
