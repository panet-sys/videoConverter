"""
動画変換エンジンモジュール
"""
import os
import subprocess
import threading
import traceback
import re
import platform

from .ffmpeg_manager import FFmpegManager
from ..utils.config import FFMPEG_EXE
from ..utils.logger import logger
from ..utils.scaling_config import scaling_config


class VideoConverter:
    _current_process = None  # 現在実行中のプロセスを保持
    _cancel_flag = False     # キャンセルフラグ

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
                      scaling_mode="pad", progress_callback=None, completion_callback=None):
        """動画をWebM/MP4/HLS形式に変換"""
        def run_conversion():
            try:
                # キャンセルフラグをリセット
                VideoConverter._cancel_flag = False

                # 個別変換ログ開始
                logger.start_conversion_log(input_file, output_file)
                
                # 変換開始時にログの自動クリーンアップを実行
                logger.auto_cleanup_logs()
                
                logger.log_conversion(f"変換開始: {input_file} -> {output_file}")
                logger.log_conversion(f"  サイズ: {size}, ビットレート: {bitrate}kbps, 品質: {quality}, "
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
                    output_format, audio_bitrate, audio_channels, scaling_mode, video_info
                )

                logger.log_conversion(f"FFmpegコマンド: {command}")

                # NNEDIスケーリング使用時は作業ディレクトリを変更
                original_cwd = None
                if "nnedi=" in command and "weights=" in command:
                    from ..utils.config import get_resource_path
                    tools_dir = get_resource_path("tools")
                    if os.path.exists(tools_dir):
                        original_cwd = os.getcwd()
                        os.chdir(tools_dir)
                        logger.log_conversion(f"NNEDI処理のため作業ディレクトリを変更: {tools_dir}")

                # 変換実行
                # プラットフォーム別でウィンドウ非表示設定
                startupinfo = None
                creation_flags = 0
                if platform.system() == "Windows":
                    # Windowsでコンソールウィンドウを非表示
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = subprocess.SW_HIDE
                    creation_flags = subprocess.CREATE_NO_WINDOW
                
                try:
                    process = subprocess.Popen(
                        command,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        universal_newlines=True,
                        encoding='utf-8',
                        errors='replace',
                        startupinfo=startupinfo,
                        creationflags=creation_flags
                    )
                finally:
                    # 作業ディレクトリを元に戻す
                    if original_cwd:
                        os.chdir(original_cwd)
                        logger.log_conversion(f"作業ディレクトリを復元: {original_cwd}")

                # 現在のプロセスを保存
                VideoConverter._current_process = process

                # プログレス監視
                VideoConverter._monitor_progress(process, video_info['duration'], progress_callback)

                # 結果処理
                if VideoConverter._cancel_flag:
                    logger.log("変換がキャンセルされました")
                    if completion_callback:
                        completion_callback(False, "変換がキャンセルされました", None)
                elif process.returncode == 0:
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
            finally:
                # プロセスをクリア
                VideoConverter._current_process = None

        # 変換スレッド開始
        convert_thread = threading.Thread(target=run_conversion)
        convert_thread.daemon = True
        convert_thread.start()
        return convert_thread

    @staticmethod
    def _add_nnedi_scaling_filters(video_filters, width, height, keep_aspect, scaling_mode):
        """NNEDI高品質スケーリングフィルターを追加"""
        # NNEDI重みファイルのパスを取得
        from ..utils.config import get_resource_path
        import os
        
        weights_path = get_resource_path("tools/nnedi3_weights.bin")
        
        # 重みファイルが存在しない場合は標準スケーリングにフォールバック
        if not os.path.exists(weights_path):
            logger.log_conversion("NNEDI重みファイルが見つかりません。標準スケーリングを使用します。")
            logger.log_conversion(f"探索パス: {weights_path}")
            # 標準の高品質スケーリングにフォールバック
            scale_flags = "flags=lanczos"
            if keep_aspect:
                if scaling_mode == "crop":
                    # 確実にクロップする（シンプル方式）
                    aspect_ratio = width / height
                    video_filters.append(f"scale='if(gt(a,{aspect_ratio}),{width},-1)':'if(gt(a,{aspect_ratio}),-1,{height})':force_original_aspect_ratio=increase:{scale_flags}")
                    video_filters.append(f"crop={width}:{height}")
                else:
                    video_filters.append(f"scale='min({width},iw)':'min({height},ih)':force_original_aspect_ratio=decrease:{scale_flags}")
                    video_filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black")
            else:
                video_filters.append(f"scale={width}:{height}:{scale_flags}")
            return
        
        # NNEDI重みファイルのファイル名のみを使用（作業ディレクトリ方式）
        weights_filename = os.path.basename(weights_path)
        nnedi_params = f"weights='{weights_filename}':nsize=s32x4:nns=n32:qual=slow"
        
        logger.log_conversion(f"NNEDI重みファイル使用: {weights_path}")
        logger.log_conversion(f"NNEDIパラメータ: {nnedi_params}")
        
        if keep_aspect:
            if scaling_mode == "crop":
                # NNEDI + 確実にクロップする（シンプル方式）
                video_filters.append(f"nnedi={nnedi_params}")
                video_filters.append(f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos")
                video_filters.append(f"crop={width}:{height}")
            else:
                # NNEDI + アスペクト比維持パッド
                video_filters.append(f"nnedi={nnedi_params}")
                video_filters.append(f"scale='min({width},iw)':'min({height},ih)':force_original_aspect_ratio=decrease:flags=lanczos")
                video_filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black")
        else:
            # NNEDI + アスペクト比無視
            video_filters.append(f"nnedi={nnedi_params}")
            video_filters.append(f"scale={width}:{height}:flags=lanczos")

    @staticmethod 
    def _add_two_stage_scaling_filters(video_filters, width, height, keep_aspect, scaling_mode):
        """二段階高品質スケーリングフィルターを追加"""
        # 目標解像度の2倍でオーバーサンプリング
        stage1_width = width * 2
        stage1_height = height * 2
        
        if keep_aspect:
            if scaling_mode == "crop":
                # 確実にクロップする二段階スケーリング（シンプル方式）
                # 第1段階：大きめにスケール
                video_filters.append(f"scale={stage1_width}:{stage1_height}:force_original_aspect_ratio=increase:flags=spline")
                # 第2段階：最終サイズにスケール  
                video_filters.append(f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos")
                # クロップ
                video_filters.append(f"crop={width}:{height}")
            else:
                # 二段階 + アスペクト比維持パッド
                video_filters.append(f"scale='min({stage1_width},iw)':'min({stage1_height},ih)':force_original_aspect_ratio=decrease:flags=spline")
                video_filters.append(f"scale='min({width},iw)':'min({height},ih)':force_original_aspect_ratio=decrease:flags=lanczos")
                video_filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black")
        else:
            # 二段階 + アスペクト比無視
            video_filters.append(f"scale={stage1_width}:{stage1_height}:flags=spline")
            video_filters.append(f"scale={width}:{height}:flags=lanczos")

    @staticmethod
    def _build_ffmpeg_command(input_file, output_file, size, bitrate, quality, keep_aspect,
                              output_format, audio_bitrate, audio_channels, scaling_mode, video_info):
        """FFmpegコマンドを構築"""
        # パス形式を統一（スラッシュで統一）
        input_file = input_file.replace('\\', '/')
        output_file = output_file.replace('\\', '/')

        command_parts = [f'"{FFMPEG_EXE}"', "-y", "-i", f'"{input_file}"']

        # 映像フィルター設定
        video_filters = []

        if size != "原寸":
            width, height = map(int, size.split('x'))
            
            # 高品質スケーリング設定の適用
            if output_format.lower() == "webp" and scaling_config.should_use_nnedi(output_format):
                # NNEDI高品質スケーリング
                logger.log_conversion("WebP: NNEDI高品質スケーリングを使用")
                VideoConverter._add_nnedi_scaling_filters(video_filters, width, height, keep_aspect, scaling_mode)
            elif output_format.lower() == "webp" and scaling_config.should_use_two_stage(output_format):
                # 二段階高品質スケーリング
                logger.log_conversion("WebP: 二段階高品質スケーリングを使用")
                VideoConverter._add_two_stage_scaling_filters(video_filters, width, height, keep_aspect, scaling_mode)
            else:
                # 標準スケーリング（改良版）
                scale_flags = scaling_config.get_scaling_flags(output_format)
                if output_format.lower() == "webp":
                    logger.log_conversion(f"WebP: 高品質スケーリング({scale_flags})を使用")
                
                if keep_aspect:
                    if scaling_mode == "crop":
                        # 確実にクロップする（シンプル方式）
                        video_filters.append(f"scale={width}:{height}:force_original_aspect_ratio=increase:{scale_flags}")
                        video_filters.append(f"crop={width}:{height}")
                    else:
                        # アスペクト比維持してパッド（デフォルト）
                        video_filters.append(f"scale='min({width},iw)':'min({height},ih)':force_original_aspect_ratio=decrease:{scale_flags}")
                        video_filters.append(f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black")
                else:
                    # アスペクト比無視して拡縮
                    video_filters.append(f"scale={width}:{height}:{scale_flags}")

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
        elif output_format.lower() == "webp":
            command_parts.extend(["-c:v", "libwebp_anim"])

            # WebP品質設定（品質文字列をデバッグ出力）
            logger.log_conversion(f"WebP品質文字列: '{quality}'")
            
            if quality == "Lossless" or "Lossless" in quality or "最高品質" in quality:
                # ロスレス設定
                command_parts.extend(["-lossless", "1"])
                command_parts.extend(["-preset", "photo"])
                command_parts.extend(["-compression_level", "6"])  # 最高圧縮効率
                command_parts.extend(["-method", "6"])  # 最高品質アルゴリズム
                logger.log_conversion("WebP: losslessモード使用 (最高品質設定)")
            else:
                # 品質設定（数値が小さいほど高品質）
                if "Q15" in quality or "高品質" in quality or quality == "高":
                    q_value = "15"
                    preset = "photo"
                    method = "6"  # 最高品質
                elif "Q30" in quality or "中品質" in quality or quality == "中":
                    q_value = "30"
                    preset = "photo"
                    method = "4"  # 高品質
                elif "Q50" in quality or "低品質" in quality or quality == "低":
                    q_value = "50"
                    preset = "default"
                    method = "4"
                elif "Q75" in quality or "最低品質" in quality:
                    q_value = "75"
                    preset = "default"
                    method = "1"
                else:
                    q_value = "30"  # デフォルト
                    preset = "photo"
                    method = "4"

                command_parts.extend(["-quality", q_value])
                command_parts.extend(["-preset", preset])
                command_parts.extend(["-method", method])
                logger.log_conversion(f"WebP: 品質値 {q_value}, プリセット {preset}, method {method} 使用")

            command_parts.extend(["-loop", "0"])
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

        # 音声設定
        if output_format.lower() == "webp":
            # WebPは音声なし
            command_parts.extend(["-an"])
        elif audio_channels == "音声なし":
            # 音声を無効化
            command_parts.extend(["-an"])
        else:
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
            # キャンセルチェック
            if VideoConverter._cancel_flag:
                try:
                    process.terminate()
                    process.wait(timeout=3)
                except:
                    try:
                        process.kill()
                    except:
                        pass
                break

            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break

            if output:
                logger.log(f"FFmpeg: {output.strip()}")

                if progress_callback and duration > 0:
                    progress = VideoConverter.estimate_progress(output, duration)
                    if progress >= 0:
                        progress_callback(progress)

        if not VideoConverter._cancel_flag:
            process.wait()

    @staticmethod
    def cancel_conversion():
        """変換をキャンセル"""
        VideoConverter._cancel_flag = True
        if VideoConverter._current_process:
            try:
                VideoConverter._current_process.terminate()
            except:
                pass
