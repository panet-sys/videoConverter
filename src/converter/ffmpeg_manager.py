"""
FFmpeg管理モジュール
"""
import os
import subprocess
import threading
import urllib.request
import zipfile
import shutil
import traceback
import platform

from ..utils.config import FFMPEG_EXE, FFPROBE_EXE, FFMPEG_DIR, TOOLS_DIR, FFMPEG_DOWNLOAD_URL
from ..utils.logger import logger


class FFmpegManager:
    @staticmethod
    def check_ffmpeg():
        """FFmpegが利用可能かチェック"""
        ffmpeg_exists = os.path.exists(FFMPEG_EXE)
        ffprobe_exists = os.path.exists(FFPROBE_EXE)
        
        print(f"FFmpeg確認: {FFMPEG_EXE} -> {'✓' if ffmpeg_exists else '✗'}")
        print(f"FFprobe確認: {FFPROBE_EXE} -> {'✓' if ffprobe_exists else '✗'}")
        
        # ディレクトリ構造の確認（デバッグ用）
        if not ffmpeg_exists or not ffprobe_exists:
            ffmpeg_dir = os.path.dirname(FFMPEG_EXE)
            if os.path.exists(ffmpeg_dir):
                print(f"FFmpegディレクトリ内容: {os.listdir(ffmpeg_dir)}")
            else:
                print(f"FFmpegディレクトリが存在しません: {ffmpeg_dir}")
                # 上位ディレクトリの確認
                parent_dir = os.path.dirname(ffmpeg_dir)
                if os.path.exists(parent_dir):
                    print(f"親ディレクトリ内容: {os.listdir(parent_dir)}")
        
        return ffmpeg_exists and ffprobe_exists

    @staticmethod
    def download_ffmpeg(progress_callback=None, completion_callback=None):
        """FFmpegをダウンロードしてインストール"""
        def run_download():
            try:
                logger.log("FFmpegのダウンロードを開始")
                print(f"TOOLSディレクトリ: {TOOLS_DIR}")
                print(f"FFMPEGディレクトリ: {FFMPEG_DIR}")

                # TOOLSディレクトリの確認・作成
                os.makedirs(TOOLS_DIR, exist_ok=True)
                print(f"TOOLSディレクトリ作成完了: {TOOLS_DIR}")

                # ダウンロード
                temp_zip = os.path.join(TOOLS_DIR, "ffmpeg.zip")
                logger.log(f"FFmpegをダウンロード中: {FFMPEG_DOWNLOAD_URL}")
                print(f"一時ファイル: {temp_zip}")
                urllib.request.urlretrieve(FFMPEG_DOWNLOAD_URL, temp_zip)
                
                # ダウンロードファイルの確認
                if os.path.exists(temp_zip):
                    zip_size = os.path.getsize(temp_zip)
                    print(f"ダウンロード完了: {zip_size} bytes")
                else:
                    raise FileNotFoundError(f"ダウンロードファイルが見つかりません: {temp_zip}")

                # 既存のディレクトリを削除
                if os.path.exists(FFMPEG_DIR):
                    logger.log(f"既存のFFmpegディレクトリを削除: {FFMPEG_DIR}")
                    shutil.rmtree(FFMPEG_DIR)

                # 展開
                logger.log(f"FFmpegを展開中: {temp_zip}")
                with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
                    zip_ref.extractall(TOOLS_DIR)

                # フォルダ名の修正
                extracted_dir = None
                for item in os.listdir(TOOLS_DIR):
                    if item.startswith("ffmpeg-") and os.path.isdir(os.path.join(TOOLS_DIR, item)):
                        extracted_dir = os.path.join(TOOLS_DIR, item)
                        break

                if extracted_dir and os.path.exists(extracted_dir):
                    logger.log(f"FFmpegフォルダ名を変更: {extracted_dir} -> {FFMPEG_DIR}")
                    os.rename(extracted_dir, FFMPEG_DIR)

                # 一時ファイルの削除
                if os.path.exists(temp_zip):
                    os.remove(temp_zip)

                logger.log("FFmpegのダウンロードが完了しました")

                if completion_callback:
                    completion_callback(True, "FFmpegのダウンロードが完了しました")

            except Exception as e:
                error_message = f"FFmpegのダウンロード中にエラーが発生: {str(e)}"
                logger.log(error_message, "ERROR")
                logger.log(traceback.format_exc(), "ERROR")

                if completion_callback:
                    completion_callback(False, error_message)

        # ダウンロードスレッドを開始
        download_thread = threading.Thread(target=run_download)
        download_thread.daemon = True
        download_thread.start()

    @staticmethod
    def get_video_info(input_file):
        """動画ファイルの情報を取得（映像・音声含む）"""
        try:
            # FFprobeで映像情報を取得
            video_command = f'"{FFPROBE_EXE}" -v error -select_streams v:0 -show_entries stream=width,height,duration,bit_rate -of csv=p=0 "{input_file}"'

            # プラットフォーム別でウィンドウ非表示設定
            startupinfo = None
            creation_flags = 0
            if platform.system() == "Windows":
                # Windowsでコンソールウィンドウを非表示
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creation_flags = subprocess.CREATE_NO_WINDOW

            video_result = subprocess.run(
                video_command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo,
                creationflags=creation_flags
            )

            # FFprobeで音声情報を取得
            audio_command = f'"{FFPROBE_EXE}" -v error -select_streams a:0 -show_entries stream=bit_rate,channels,sample_rate -of csv=p=0 "{input_file}"'

            audio_result = subprocess.run(
                audio_command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo,
                creationflags=creation_flags
            )

            video_info = {
                'width': 0,
                'height': 0,
                'duration': 0,
                'bitrate': 0,
                'audio_bitrate': 0,
                'audio_channels': 0,
                'audio_sample_rate': 0
            }

            # 映像情報の解析
            if video_result.returncode == 0 and video_result.stdout:
                parts = video_result.stdout.strip().split(',')
                if len(parts) >= 3:
                    width = parts[0] if parts[0] and parts[0] != 'N/A' else '0'
                    height = parts[1] if parts[1] and parts[1] != 'N/A' else '0'
                    duration = parts[2] if parts[2] and parts[2] != 'N/A' else '0'
                    bitrate = parts[3] if len(parts) > 3 and parts[3] and parts[3] != 'N/A' else '0'

                    video_info.update({
                        'width': int(width) if width.isdigit() else 0,
                        'height': int(height) if height.isdigit() else 0,
                        'duration': float(duration) if duration and duration.replace('.', '').isdigit() else 0,
                        'bitrate': int(bitrate) if bitrate.isdigit() else 0
                    })

            # 音声情報の解析
            if audio_result.returncode == 0 and audio_result.stdout:
                parts = audio_result.stdout.strip().split(',')
                if len(parts) >= 1:
                    audio_bitrate = parts[0] if parts[0] and parts[0] != 'N/A' else '0'
                    audio_channels = parts[1] if len(parts) > 1 and parts[1] and parts[1] != 'N/A' else '0'
                    audio_sample_rate = parts[2] if len(parts) > 2 and parts[2] and parts[2] != 'N/A' else '0'

                    video_info.update({
                        'audio_bitrate': int(audio_bitrate) if audio_bitrate.isdigit() else 0,
                        'audio_channels': int(audio_channels) if audio_channels.isdigit() else 0,
                        'audio_sample_rate': int(audio_sample_rate) if audio_sample_rate.isdigit() else 0
                    })

            return video_info

        except Exception as e:
            logger.log(f"動画情報取得エラー: {str(e)}", "ERROR")
            return {
                'width': 0,
                'height': 0,
                'duration': 0,
                'bitrate': 0,
                'audio_bitrate': 0,
                'audio_channels': 0,
                'audio_sample_rate': 0
            }

    @staticmethod
    def get_color_info(input_file):
        """動画ファイルのカラー情報を取得"""
        try:
            # FFprobeでカラー情報を取得
            color_command = f'"{FFPROBE_EXE}" -v error -select_streams v:0 -show_entries stream=color_space,color_primaries,color_transfer -of csv=p=0 "{input_file}"'

            # プラットフォーム別でウィンドウ非表示設定
            startupinfo = None
            creation_flags = 0
            if platform.system() == "Windows":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creation_flags = subprocess.CREATE_NO_WINDOW

            result = subprocess.run(
                color_command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo,
                creationflags=creation_flags
            )

            color_info = {
                'color_space': None,
                'color_primaries': None,
                'color_transfer': None
            }

            # カラー情報の解析
            if result.returncode == 0 and result.stdout:
                parts = result.stdout.strip().split(',')
                if len(parts) >= 3:
                    color_space = parts[0] if parts[0] and parts[0] != 'N/A' else None
                    color_primaries = parts[1] if parts[1] and parts[1] != 'N/A' else None
                    color_transfer = parts[2] if parts[2] and parts[2] != 'N/A' else None

                    color_info.update({
                        'color_space': color_space,
                        'color_primaries': color_primaries,
                        'color_transfer': color_transfer
                    })

            return color_info

        except Exception as e:
            logger.log(f"カラー情報取得エラー: {str(e)}", "ERROR")
            return {
                'color_space': None,
                'color_primaries': None,
                'color_transfer': None
            }
