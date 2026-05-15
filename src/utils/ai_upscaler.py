"""
AI超解像度アップスケーラーモジュール
Real-ESRGAN-ncnn-vulkanを使用した高品質アップスケーリング
"""
import os
import subprocess
import tempfile
import platform
from .config import get_resource_path
from .extension_downloader import extension_downloader
from ..utils.logger import logger

class AIUpscaler:
    def __init__(self):
        self.executable_path = None
        self._find_executable()
    
    def refresh(self):
        """利用可能性を再確認"""
        self.executable_path = None
        self._find_executable()
    
    def _find_executable(self):
        """実行ファイルのパスを特定"""
        # プラットフォームに応じてキーを決定
        platform_key = extension_downloader.get_platform_key("realesrgan")
        if not platform_key:
            logger.log("AI超解像度: 対応していないプラットフォームです", "WARNING")
            return
        
        # 実行ファイルが存在するかチェック
        if extension_downloader.is_downloaded(platform_key):
            download_info = extension_downloader.get_download_info(platform_key)
            executable_path = get_resource_path(download_info["executable"])
            
            if os.path.exists(executable_path):
                self.executable_path = executable_path
                logger.log(f"AI超解像度実行ファイルを確認: {executable_path}", "DEBUG")
            else:
                logger.log("AI超解像度実行ファイルが見つかりません", "WARNING")
        else:
            logger.log("Real-ESRGANがインストールされていません", "DEBUG")
    
    def is_available(self):
        """AI超解像度が利用可能かチェック"""
        return self.executable_path is not None and os.path.exists(self.executable_path)
    
    def get_models_path(self):
        """モデルファイルのパスを取得"""
        if not self.is_available():
            return None
        
        # 実行ファイルと同じディレクトリにmodelsフォルダがある
        models_dir = os.path.join(os.path.dirname(self.executable_path), "models")
        if os.path.exists(models_dir):
            return models_dir
        return None
    
    def get_available_models(self):
        """利用可能なモデルリストを取得"""
        models_path = self.get_models_path()
        if not models_path:
            return []
        
        models = []
        try:
            for file in os.listdir(models_path):
                if file.endswith('.bin'):
                    model_name = file.replace('.bin', '')
                    models.append(model_name)
        except Exception as e:
            logger.log(f"モデルリスト取得エラー: {e}", "ERROR")
        
        return models
    
    def select_best_model(self, content_type="auto"):
        """コンテンツタイプに応じて最適なモデルを選択"""
        available_models = self.get_available_models()
        if not available_models:
            return None
        
        # コンテンツタイプ別の優先順位
        model_priority = {
            "auto": ["realesrgan-x4plus", "realesrgan-x4plus-anime", "realesr-animevideov3"],
            "photo": ["realesrgan-x4plus", "realesr-general-x4v3"],
            "anime": ["realesrgan-x4plus-anime", "realesr-animevideov3", "realesrgan-x4plus"]
        }
        
        priority_list = model_priority.get(content_type, model_priority["auto"])
        
        # 優先順位に従って利用可能なモデルを選択
        for preferred_model in priority_list:
            if preferred_model in available_models:
                return preferred_model
        
        # 見つからない場合は最初の利用可能なモデル
        return available_models[0] if available_models else None
    
    def upscale_image(self, input_path, output_path, scale=4, model=None, content_type="auto"):
        """
        画像をAI超解像度処理
        
        Args:
            input_path: 入力画像パス
            output_path: 出力画像パス
            scale: スケール倍率 (2, 3, 4)
            model: 使用するモデル名 (None=自動選択)
            content_type: コンテンツタイプ ("auto", "photo", "anime")
        
        Returns:
            bool: 成功時True
        """
        if not self.is_available():
            logger.log("AI超解像度が利用できません", "ERROR")
            return False
        
        # モデル選択
        if model is None:
            model = self.select_best_model(content_type)
        
        if not model:
            logger.log("利用可能なAIモデルが見つかりません", "ERROR")
            return False
        
        try:
            # コマンド構築
            cmd = [
                self.executable_path,
                "-i", input_path,
                "-o", output_path,
                "-n", model,
                "-s", str(scale),
                "-f", "png"  # 中間処理では高品質PNG使用
            ]
            
            # GPU使用設定
            if platform.system() != "Darwin":  # macOSではVulkan設定をスキップ
                cmd.extend(["-g", "0"])  # GPU ID 0を使用
            
            logger.log(f"AI超解像度実行: {model} (x{scale})", "DEBUG")
            
            # プラットフォーム別でウィンドウ非表示設定
            startupinfo = None
            if platform.system() == "Windows":
                # Windowsでコンソールウィンドウを非表示
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            # 実行
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5分タイムアウト
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            if result.returncode == 0:
                logger.log(f"AI超解像度処理完了: {output_path}", "DEBUG")
                return True
            else:
                logger.log(f"AI超解像度エラー: {result.stderr}", "ERROR")
                return False
                
        except subprocess.TimeoutExpired:
            logger.log("AI超解像度処理がタイムアウトしました", "ERROR")
            return False
        except Exception as e:
            logger.log(f"AI超解像度実行エラー: {e}", "ERROR")
            return False
    
    def process_video_frames_batch(self, input_dir, output_dir, scale=2, model=None, progress_callback=None):
        """
        複数フレームを効率的にバッチ処理
        
        Args:
            input_dir: 入力フレームディレクトリ
            output_dir: 出力フレームディレクトリ
            scale: スケール倍率
            model: モデル名
            progress_callback: プログレスコールバック
        
        Returns:
            tuple: (成功数, 総フレーム数)
        """
        if not self.is_available():
            logger.log("AI超解像度が利用できません", "ERROR")
            return 0, 0
        
        # モデル選択
        if model is None:
            model = self.select_best_model("auto")
        
        if not model:
            logger.log("利用可能なAIモデルが見つかりません", "ERROR")
            return 0, 0
        
        # 入力フレームを取得
        frame_files = [f for f in os.listdir(input_dir) if f.endswith('.png')]
        frame_files.sort()
        
        if not frame_files:
            logger.log("処理するフレームがありません", "ERROR")
            return 0, 0
        
        # VRAMに応じて動的にバッチサイズを決定
        total_frames = len(frame_files)
        
        # 解像度に基づいてバッチサイズを調整
        try:
            # 最初のフレームから解像度を推定
            first_frame_path = os.path.join(input_dir, frame_files[0])
            from PIL import Image
            with Image.open(first_frame_path) as img:
                width, height = img.size
                pixels = width * height
                
                # 解像度に応じてバッチサイズを調整
                if pixels <= 640 * 480:
                    batch_size = 10  # SD: 大きめバッチ
                elif pixels <= 1280 * 720:
                    batch_size = 6   # HD: 中程度バッチ
                elif pixels <= 1920 * 1080:
                    batch_size = 3   # FHD: 小さめバッチ
                else:
                    batch_size = 2   # 4K+: 最小バッチ
        except:
            batch_size = 5  # フォールバック
        
        logger.log(f"AI処理バッチサイズ: {batch_size} (最適化)", "DEBUG")
        processed_count = 0
        
        for i in range(0, total_frames, batch_size):
            batch_files = frame_files[i:i + batch_size]
            
            # バッチ内の各フレームを処理
            for j, frame_file in enumerate(batch_files):
                # キャンセルチェック（動的インポートでサイクル依存を回避）
                try:
                    from ..converter.video_converter import VideoConverter
                    if VideoConverter._cancel_flag:
                        logger.log("AI処理がキャンセルされました")
                        return processed_count, total_frames
                except ImportError:
                    pass  # インポートエラーは無視
                    logger.log("AI処理がキャンセルされました")
                    return processed_count, total_frames
                
                frame_path = os.path.join(input_dir, frame_file)
                output_path = os.path.join(output_dir, frame_file)
                
                success = self.upscale_image(
                    frame_path, output_path, scale=scale,
                    model=model, content_type="auto"
                )
                
                if success:
                    processed_count += 1
                else:
                    # AI処理に失敗した場合は元フレームをコピー
                    import shutil
                    shutil.copy2(frame_path, output_path)
                
                # プログレス更新
                if progress_callback:
                    current_frame = i + j + 1
                    progress = int((current_frame / total_frames) * 50)  # AI処理で50%使用
                    progress_callback(progress)
            
            # バッチ間の最小待機（GPU温度管理と効率のバランス）
            if i + batch_size < total_frames:
                import time
                # 解像度に応じて待機時間を調整
                if pixels <= 1280 * 720:
                    time.sleep(0.1)  # HD以下: 最小待機
                elif pixels <= 1920 * 1080:
                    time.sleep(0.2)  # FHD: 短い待機
                else:
                    time.sleep(0.3)  # 4K+: 少し長めの待機
        
        return processed_count, total_frames

    def process_video_frame(self, frame_path, output_path, scale=2, model=None):
        """
        動画フレーム用の最適化されたAI処理（単一フレーム用）
        
        Args:
            frame_path: フレーム画像パス
            output_path: 出力画像パス
            scale: スケール倍率
            model: モデル名
        
        Returns:
            bool: 成功時True
        """
        # 動画フレーム用に最適化された設定
        return self.upscale_image(
            frame_path, 
            output_path, 
            scale=scale,
            model=model,
            content_type="auto"  # 動画は一般的にautoで良い結果
        )
    
    def create_temp_processing_dir(self):
        """一時処理ディレクトリを作成"""
        try:
            temp_dir = tempfile.mkdtemp(prefix="ai_upscale_")
            return temp_dir
        except Exception as e:
            logger.log(f"一時ディレクトリ作成エラー: {e}", "ERROR")
            return None
    
    def cleanup_temp_dir(self, temp_dir):
        """一時ディレクトリをクリーンアップ"""
        try:
            if os.path.exists(temp_dir):
                import shutil
                shutil.rmtree(temp_dir)
                logger.log(f"一時ディレクトリを削除: {temp_dir}", "DEBUG")
        except Exception as e:
            logger.log(f"一時ディレクトリ削除エラー: {e}", "WARNING")
    
    def estimate_processing_time(self, width, height, fps=30, duration=10):
        """処理時間を推定"""
        if not self.is_available():
            return 0
        
        # フレーム数計算
        total_frames = int(fps * duration)
        
        # 解像度に基づく処理時間推定（秒/フレーム）
        pixels = width * height
        if pixels <= 640 * 480:
            time_per_frame = 0.5  # SD品質
        elif pixels <= 1280 * 720:
            time_per_frame = 1.0  # HD品質
        elif pixels <= 1920 * 1080:
            time_per_frame = 2.0  # FHD品質
        else:
            time_per_frame = 4.0  # 4K以上
        
        total_time = total_frames * time_per_frame
        return total_time
    
    def get_status_info(self):
        """AI超解像度の状態情報を取得"""
        info = {
            "available": self.is_available(),
            "executable_path": self.executable_path,
            "models_count": len(self.get_available_models()) if self.is_available() else 0,
            "models": self.get_available_models() if self.is_available() else []
        }
        return info

# シングルトンインスタンス
ai_upscaler = AIUpscaler()