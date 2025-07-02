"""
動画変換エンジンモジュール
"""
import os
import subprocess
import threading
import traceback
import re

from .ffmpeg_manager import FFmpegManager
from ..utils.config import FFMPEG_EXE
from ..utils.logger import logger


class VideoConverter:
    @staticmethod
    def estimate_progress(output_line, duration):
        """FFmpegの出力からプログレスを推定"""
        if duration <= 0:
            return -1

        # time=XX:XX:XX.XX のようなパターンを探す
        time_match = re.search(r'time=(\d+):(\d+):(\d+\.\d+)', output_line)
        if time_match:
            h, m, s = time_match.groups()
            current_time = int(h) * 3600 + int(m) * 60 + float(s)
            progress = min(int((current_time / duration) * 100), 100)
            return progress

        return -1

    @staticmethod
    def convert_video(input_file, output_file, size="原寸", bitrate=0, quality="中", keep_aspect=True,
                      output_format="webm", audio_bitrate=128, audio_channels="自動",
                      progress_callback=None, completion_callback=None):
        """動画をWebM/MP4/HLS形式に変換"""
        def run_conversion():
            try:
                logger.log(f"変換開始: {input_file} -> {output_file}")
                logger.log(f"  サイズ: {size}, ビットレート: {bitrate}kbps, 品質: {quality}, "
                          f"アスペクト比維持: {keep_aspect}, 出力形式: {output_format}, "
                          f"音声: {audio_bitrate}kbps({audio_channels})")

                # 動画情報を取得
                video_info = FFmpegManager.get_video_info(input_file)
                logger.log(f"  元動画情報: 幅={video_info['width']}px, 高さ={video_info['height']}px, "
                          f"長さ={video_info['duration']}秒, ビットレート={video_info['bitrate']}bps, "
                          f"音声: {video_info['audio_bitrate']}bps, {video_info['audio_channels']}ch")

                # 変換コマンドを構築
                command = VideoConverter._build_ffmpeg_command(
                    input_file, output_file, size, bitrate, quality, keep_aspect,
                    output_format, audio_bitrate, audio_channels, video_info
                )

                logger.log(f"FFmpegコマンド: {command}")

                # 変換実行
                process = subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    encoding='utf-8',
                    errors='replace'
                )

                # プログレス監視
                VideoConverter._monitor_progress(process, video_info['duration'], progress_callback)

                # 結果処理
                if process.returncode == 0:
                    if os.path.exists(output_file):
                        if output_format.lower() == 'hls':
                            logger.log(f"HLS変換完了: {output_file}")
                            if completion_callback:
                                completion_callback(True, "HLS変換が完了しました", output_file)
                        else:
                            output_size = os.path.getsize(output_file)
                            logger.log(f"変換完了: {output_file} (サイズ: {output_size / (1024*1024):.1f}MB)")
                            if completion_callback:
                                completion_callback(True, "変換が完了しました", output_file)
                    else:
                        error_msg = "出力ファイルが作成されませんでした"
                        logger.log(error_msg, "ERROR")
                        if completion_callback:
                            completion_callback(False, error_msg, None)
                else:
                    error_msg = f"変換エラー（リターンコード: {process.returncode}）"
                    logger.log(error_msg, "ERROR")
                    if completion_callback:
                        completion_callback(False, error_msg, None)

            except Exception as e:
                error_message = f"変換中にエラーが発生: {str(e)}"
                logger.log(error_message, "ERROR")
                logger.log(traceback.format_exc(), "ERROR")

                if completion_callback:
                    completion_callback(False, error_message, None)

        # 変換スレッド開始
        convert_thread = threading.Thread(target=run_conversion)
        convert_thread.daemon = True
        convert_thread.start()
        return convert_thread

    @staticmethod
    def _build_ffmpeg_command(input_file, output_file, size, bitrate, quality, keep_aspect,
                             output_format, audio_bitrate, audio_channels, video_info):
        """FFmpegコマンドを構築"""
        # パス形式を統一（スラッシュで統一）
        input_file = input_file.replace('\\', '/')
        output_file = output_file.replace('\\', '/')

        command_parts = [f'"{FFMPEG_EXE}"', "-y", "-i", f'"{input_file}"']

        # 映像フィルター設定
        video_filters = []

        if size != "原寸":
            width, height = map(int, size.split('x'))
            if keep_aspect:
                video_filters.append(f"scale={width}:{height}:force_original_aspect_ratio=decrease")
                video_filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2")
            else:
                video_filters.append(f"scale={width}:{height}")

        if video_filters:
            command_parts.extend(["-vf", ",".join(video_filters)])

        # 映像エンコード設定
        if output_format.lower() == "webm":
            command_parts.extend(["-c:v", "libvpx-vp9"])
            crf_values = {"高": "15", "中": "25", "低": "35"}
            crf = crf_values.get(quality, "25")
            command_parts.extend(["-crf", crf])
            command_parts.extend(["-c:a", "libopus"])
        elif output_format.lower() == "mp4":
            command_parts.extend(["-c:v", "libx264"])
            crf_values = {"高": "18", "中": "23", "低": "28"}
            crf = crf_values.get(quality, "23")
            command_parts.extend(["-crf", crf])
            command_parts.extend(["-c:a", "aac"])
        elif output_format.lower() == "hls":
            command_parts.extend(["-c:v", "libx264"])
            crf_values = {"高": "18", "中": "23", "低": "28"}
            crf = crf_values.get(quality, "23")
            command_parts.extend(["-crf", crf])
            command_parts.extend(["-c:a", "aac"])
            command_parts.extend(["-f", "hls"])
            command_parts.extend(["-hls_time", "10"])
            command_parts.extend(["-hls_list_size", "0"])
            command_parts.extend(["-hls_segment_filename", f'"{os.path.splitext(output_file)[0]}_%03d.ts"'])

        # ビットレート指定がある場合
        if bitrate > 0:
            command_parts.extend(["-b:v", f"{bitrate}k"])

        # 音声ビットレート設定
        command_parts.extend(["-b:a", f"{audio_bitrate}k"])

        # 音声チャンネル設定
        if audio_channels == "モノラル":
            command_parts.extend(["-ac", "1"])
        elif audio_channels == "ステレオ":
            command_parts.extend(["-ac", "2"])
        # "自動"の場合は元のチャンネル数を維持

        # 出力ファイル
        command_parts.append(f'"{output_file}"')

        return " ".join(command_parts)

    @staticmethod
    def _monitor_progress(process, duration, progress_callback):
        """プログレス監視"""
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break

            if output:
                logger.log(f"FFmpeg: {output.strip()}")

                if progress_callback and duration > 0:
                    progress = VideoConverter.estimate_progress(output, duration)
                    if progress >= 0:
                        progress_callback(progress)

        process.wait()
