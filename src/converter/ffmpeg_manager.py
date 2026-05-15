"""
FFmpeg管理モジュール
"""
import json
import os
import subprocess
import threading
import urllib.request
import zipfile
import shutil
import traceback
import platform
import sys
import tempfile

from ..utils.config import FFMPEG_EXE, FFPROBE_EXE, FFMPEG_DIR, TOOLS_DIR, FFMPEG_DOWNLOAD_URL
from ..utils.logger import logger


class FFmpegManager:
    # 内蔵FFmpegバイナリの一時展開パス
    _embedded_ffmpeg_path = None
    _embedded_ffprobe_path = None
    
    @staticmethod
    def _extract_embedded_binaries():
        """PyInstallerで内蔵されたFFmpegバイナリを一時展開"""
        if not getattr(sys, 'frozen', False):
            return False  # PyInstallerで実行されていない場合
            
        try:
            # PyInstallerの一時ディレクトリ
            bundle_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            
            # 内蔵FFmpegバイナリのパス
            embedded_ffmpeg = os.path.join(bundle_dir, 'ffmpeg', 'ffmpeg.exe')
            embedded_ffprobe = os.path.join(bundle_dir, 'ffmpeg', 'ffprobe.exe')
            
            if os.path.exists(embedded_ffmpeg) and os.path.exists(embedded_ffprobe):
                # 一時ディレクトリに展開
                temp_dir = tempfile.mkdtemp(prefix='video_converter_ffmpeg_')
                temp_ffmpeg = os.path.join(temp_dir, 'ffmpeg.exe')
                temp_ffprobe = os.path.join(temp_dir, 'ffprobe.exe')
                
                shutil.copy2(embedded_ffmpeg, temp_ffmpeg)
                shutil.copy2(embedded_ffprobe, temp_ffprobe)
                
                FFmpegManager._embedded_ffmpeg_path = temp_ffmpeg
                FFmpegManager._embedded_ffprobe_path = temp_ffprobe
                
                logger.log(f"内蔵FFmpegを一時展開: {temp_dir}")
                return True
                
        except Exception as e:
            logger.log(f"内蔵FFmpeg展開エラー: {e}", "WARNING")
            
        return False
    
    @staticmethod
    def get_ffmpeg_path():
        """FFmpegの実行パスを取得（内蔵版優先）"""
        # 内蔵版を優先
        if FFmpegManager._embedded_ffmpeg_path and os.path.exists(FFmpegManager._embedded_ffmpeg_path):
            return FFmpegManager._embedded_ffmpeg_path
            
        # 通常の外部ファイル
        if os.path.exists(FFMPEG_EXE):
            return FFMPEG_EXE
            
        # 内蔵版の展開を試行
        if FFmpegManager._extract_embedded_binaries():
            return FFmpegManager._embedded_ffmpeg_path
            
        return FFMPEG_EXE  # フォールバック
    
    @staticmethod
    def get_ffprobe_path():
        """FFprobeの実行パスを取得（内蔵版優先）"""
        # 内蔵版を優先
        if FFmpegManager._embedded_ffprobe_path and os.path.exists(FFmpegManager._embedded_ffprobe_path):
            return FFmpegManager._embedded_ffprobe_path
            
        # 通常の外部ファイル
        if os.path.exists(FFPROBE_EXE):
            return FFPROBE_EXE
            
        # 内蔵版の展開を試行
        if FFmpegManager._extract_embedded_binaries():
            return FFmpegManager._embedded_ffprobe_path
            
        return FFPROBE_EXE  # フォールバック

    @staticmethod
    def check_ffmpeg():
        """FFmpegが利用可能かチェック（内蔵版優先）"""
        ffmpeg_path = FFmpegManager.get_ffmpeg_path()
        ffprobe_path = FFmpegManager.get_ffprobe_path()
        
        ffmpeg_exists = os.path.exists(ffmpeg_path)
        ffprobe_exists = os.path.exists(ffprobe_path)
        
        if getattr(sys, 'frozen', False):
            # EXE版では内蔵バイナリの状態を表示
            if ffmpeg_exists and ffprobe_exists:
                logger.log("内蔵FFmpegを使用中")
                return True
            else:
                logger.log("内蔵FFmpegが見つかりません", "WARNING")
        else:
            # 開発版では従来の表示
            ffmpeg_status = '[OK]' if ffmpeg_exists else '[NG]'
            ffprobe_status = '[OK]' if ffprobe_exists else '[NG]'
            print(f"FFmpeg確認: {ffmpeg_path} -> {ffmpeg_status}")
            print(f"FFprobe確認: {ffprobe_path} -> {ffprobe_status}")
        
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
        empty = {
            'width': 0, 'height': 0, 'duration': 0, 'bitrate': 0,
            'fps': None, 'codec': None,
            'audio_bitrate': 0, 'audio_channels': 0, 'audio_sample_rate': 0
        }
        try:
            ffprobe_path = FFmpegManager.get_ffprobe_path()
            cmd = (f'"{ffprobe_path}" -v error -show_streams -show_format '
                   f'-of json "{input_file}"')

            startupinfo = None
            creation_flags = 0
            if platform.system() == "Windows":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                creation_flags = subprocess.CREATE_NO_WINDOW

            result = subprocess.run(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                startupinfo=startupinfo,
                creationflags=creation_flags
            )

            if result.returncode != 0 or not result.stdout.strip():
                return empty

            data = json.loads(result.stdout)
            video_info = dict(empty)

            fmt = data.get('format', {})
            fmt_duration = fmt.get('duration')
            fmt_bitrate = fmt.get('bit_rate')

            for stream in data.get('streams', []):
                codec_type = stream.get('codec_type')

                if codec_type == 'video' and video_info['width'] == 0:
                    video_info['width'] = stream.get('width', 0) or 0
                    video_info['height'] = stream.get('height', 0) or 0
                    video_info['codec'] = stream.get('codec_name')

                    avg_fr = stream.get('avg_frame_rate', '')
                    if avg_fr and '/' in avg_fr:
                        try:
                            num, den = avg_fr.split('/')
                            fps_val = float(num) / float(den) if float(den) != 0 else 0
                            if fps_val > 0:
                                video_info['fps'] = round(fps_val, 2)
                        except (ValueError, ZeroDivisionError):
                            pass

                    # stream-levelのduration/bitrateはMP4等でN/Aになりやすいのでformat-levelをフォールバックに使う
                    s_dur = stream.get('duration')
                    s_br = stream.get('bit_rate')
                    dur_str = s_dur if s_dur and s_dur != 'N/A' else fmt_duration
                    br_str = s_br if s_br and s_br != 'N/A' else fmt_bitrate
                    try:
                        if dur_str:
                            video_info['duration'] = float(dur_str)
                    except ValueError:
                        pass
                    try:
                        if br_str:
                            video_info['bitrate'] = int(br_str)
                    except ValueError:
                        pass

                elif codec_type == 'audio' and video_info['audio_channels'] == 0:
                    try:
                        ab = stream.get('bit_rate')
                        if ab and ab != 'N/A':
                            video_info['audio_bitrate'] = int(ab)
                    except ValueError:
                        pass
                    video_info['audio_channels'] = stream.get('channels', 0) or 0
                    try:
                        sr = stream.get('sample_rate', '0')
                        video_info['audio_sample_rate'] = int(sr) if sr else 0
                    except ValueError:
                        pass

            # durationがまだ0の場合はformat-levelで補完
            if video_info['duration'] == 0 and fmt_duration:
                try:
                    video_info['duration'] = float(fmt_duration)
                except ValueError:
                    pass

            return video_info

        except Exception as e:
            logger.log(f"動画情報取得エラー: {str(e)}", "ERROR")
            return empty

    @staticmethod
    def get_color_info(input_file):
        """動画ファイルのカラー情報を取得"""
        try:
            ffprobe_path = FFmpegManager.get_ffprobe_path()
            # FFprobeでカラー情報を取得
            color_command = f'"{ffprobe_path}" -v error -select_streams v:0 -show_entries stream=color_space,color_primaries,color_transfer -of csv=p=0 "{input_file}"'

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
