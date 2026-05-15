"""
高品質スケーリング設定管理モジュール
"""
import os
import json
from .config import CONFIG_DIR

SCALING_CONFIG_FILE = os.path.join(CONFIG_DIR, "scaling_config.json")

class ScalingConfig:
    def __init__(self):
        # デフォルト設定
        self.enabled = False  # 負荷を考慮してデフォルトはOFF
        self.method = "optimized"  # "lanczos", "nnedi", "optimized" - 最適化された単一スケーリングを推奨
        self.ai_use_gpu = True
        self.ai_model = "auto"  # "auto", "real_esrgan", "anime"
        self.cpu_threads = 0  # 0 = auto
        self.load_config()

    def load_config(self):
        """設定ファイルから設定を読み込み"""
        try:
            if os.path.exists(SCALING_CONFIG_FILE):
                with open(SCALING_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.enabled = config.get('enabled', False)
                    self.method = config.get('method', 'lanczos')
                    self.ai_use_gpu = config.get('ai_use_gpu', True)
                    self.ai_model = config.get('ai_model', 'auto')
                    self.cpu_threads = config.get('cpu_threads', 0)
        except Exception as e:
            print(f"スケーリング設定読み込みエラー: {e}")
            # デフォルト値を使用

    def save_config(self):
        """設定ファイルに設定を保存"""
        try:
            config = {
                'enabled': self.enabled,
                'method': self.method,
                'ai_use_gpu': self.ai_use_gpu,
                'ai_model': self.ai_model,
                'cpu_threads': self.cpu_threads
            }
            with open(SCALING_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"スケーリング設定保存エラー: {e}")
            return False

    def get_config(self):
        """現在の設定を取得"""
        return {
            'enabled': self.enabled,
            'method': self.method,
            'ai_use_gpu': self.ai_use_gpu,
            'ai_model': self.ai_model,
            'cpu_threads': self.cpu_threads
        }

    def update_config(self, enabled=None, method=None, ai_use_gpu=None, 
                     ai_model=None, cpu_threads=None):
        """設定を更新"""
        if enabled is not None:
            self.enabled = enabled
        if method is not None:
            self.method = method
        if ai_use_gpu is not None:
            self.ai_use_gpu = ai_use_gpu
        if ai_model is not None:
            self.ai_model = ai_model
        if cpu_threads is not None:
            self.cpu_threads = cpu_threads
        
        return self.save_config()

    def get_scaling_flags(self, output_format=""):
        """フォーマットに応じたスケーリングフラグを取得"""
        if not self.enabled:
            return "flags=lanczos"
        
        if self.method == "lanczos":
            return "flags=lanczos"
        elif self.method == "nnedi":
            # NNEDIは別途フィルターチェーンで処理
            return "flags=lanczos"
        elif self.method == "ai":
            # AIは前処理で実行、ここでは高品質フラグ
            return "flags=spline"
        elif self.method == "optimized":
            # 最適化処理用の高品質フラグ（ブロックノイズ軽減）
            return "flags=lanczos"
        else:
            return "flags=lanczos"

    def should_use_nnedi(self, output_format=""):
        """NNEDIを使用すべきかを判定"""
        return (self.enabled and 
                self.method == "nnedi" and 
                output_format.lower() == "webp")


    def should_use_optimized(self, output_format=""):
        """最適化された処理を使用すべきかを判定（ブロックノイズ軽減）"""
        return (self.enabled and 
                (self.method == "optimized" or self.method == "two_stage") and  # 互換性維持
                output_format.lower() == "webp")
    
    def should_use_two_stage(self, output_format=""):
        """二段階処理を使用すべきかを判定（互換性のため残存、内部では最適化処理を使用）"""
        return self.should_use_optimized(output_format)

    def get_method_description(self, method=None):
        """スケーリング方式の説明を取得"""
        if method is None:
            method = self.method
            
        descriptions = {
            "lanczos": "標準品質 (Lanczos)",
            "nnedi": "高品質 (NNEDI) - 重みファイル必要",
            "optimized": "高品質 (最適化) - ブロックノイズ軽減、推奨",
            "two_stage": "高品質 (最適化) - ブロックノイズ軽減、推奨"  # 互換性維持
        }
        return descriptions.get(method, "不明")

    def estimate_processing_time_multiplier(self):
        """処理時間の倍率を推定（最適化後）"""
        multipliers = {
            "lanczos": 1.0,
            "nnedi": 2.5,
            "optimized": 1.2,  # 最適化により処理時間も改善
            "two_stage": 1.2   # 互換性維持（最適化処理と同等）
        }
        
        if not self.enabled:
            return 1.0
            
        return multipliers.get(self.method, 1.0)

# シングルトンインスタンス
scaling_config = ScalingConfig()