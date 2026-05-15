"""
ファイルサイズ予測機能モジュール
"""
from ..utils.logger import logger


class SizeEstimator:
    @staticmethod
    def estimate_file_size(video_info, bitrate_kbps, output_format, quality, output_size="原寸",
                          original_file_size=0, audio_bitrate=128, audio_channels="自動"):
        """変換設定に基づいてファイルサイズを予測（元ファイルサイズを超えないよう制限）"""
        try:
            if not video_info or video_info['duration'] <= 0:
                return 0, "動画情報が不足しています"

            duration = video_info['duration']
            original_width = video_info.get('width', 0)
            original_height = video_info.get('height', 0)
            original_bitrate = video_info.get('bitrate', 0) // 1000  # bpsからkbpsに変換
            original_audio_bitrate = video_info.get('audio_bitrate', 0) // 1000  # bpsからkbpsに変換
            original_audio_channels = video_info.get('audio_channels', 2)

            # 出力解像度の計算
            if output_size == "原寸":
                output_width, output_height = original_width, original_height
            else:
                output_width, output_height = map(int, output_size.split('x'))

            # 解像度による影響係数を計算
            if original_width > 0 and original_height > 0:
                original_pixels = original_width * original_height
                output_pixels = output_width * output_height
                resolution_ratio = output_pixels / original_pixels
            else:
                resolution_ratio = 1.0

            # 音声ビットレートの決定
            try:
                final_audio_bitrate = int(audio_bitrate)
            except (ValueError, TypeError):
                final_audio_bitrate = 128

            # 音声チャンネル数による調整
            if audio_channels == "モノラル":
                # モノラルの場合、ビットレートを約半分に
                final_audio_bitrate = int(final_audio_bitrate * 0.6)
            elif audio_channels == "ステレオ":
                # ステレオは設定値のまま
                pass
            else:  # "自動"
                # 元の音声チャンネル数に基づいて調整
                if original_audio_channels == 1:
                    final_audio_bitrate = int(final_audio_bitrate * 0.6)

            # 元ファイルサイズから逆算した最大許可ビットレート
            max_allowed_bitrate_from_size = float('inf')
            if original_file_size > 0 and duration > 0:
                # 元ファイルサイズから音声分を除いて映像のみの最大ビットレートを計算
                original_total_bitrate = (original_file_size * 8) / (duration * 1000)  # kbps
                max_allowed_bitrate_from_size = max(200, original_total_bitrate - final_audio_bitrate)

            # ビットレートの決定
            if bitrate_kbps > 0:
                # 指定ビットレートを使用
                if resolution_ratio != 1.0:
                    # 解像度変更を考慮した調整
                    base_adjusted_bitrate = bitrate_kbps * resolution_ratio

                    # 最小・最大制限
                    min_bitrate = min(bitrate_kbps * 0.4, 500)
                    max_bitrate = min(bitrate_kbps * 1.2, max_allowed_bitrate_from_size)  # 元ファイル制限を適用

                    final_video_bitrate = max(min_bitrate, min(base_adjusted_bitrate, max_bitrate))
                else:
                    # 解像度変更なしの場合も元ファイル制限を適用
                    final_video_bitrate = min(bitrate_kbps, max_allowed_bitrate_from_size)
            else:
                # 自動ビットレート算出
                final_video_bitrate = SizeEstimator._calculate_auto_bitrate(
                    output_width, output_height, quality, output_format,
                    original_bitrate, resolution_ratio, max_allowed_bitrate_from_size
                )

            # 合計ビットレート
            total_bitrate = final_video_bitrate + final_audio_bitrate

            # ファイルサイズ計算
            estimated_size_bytes = (total_bitrate * 1000 * duration / 8) * 1.05

            # 元ファイルサイズを超える場合は制限
            if original_file_size > 0 and estimated_size_bytes > original_file_size:
                # 元ファイルサイズの95%に制限
                estimated_size_bytes = original_file_size * 0.95
                # 逆算でビットレートを調整
                total_bitrate = (estimated_size_bytes / 1.05) * 8 / (duration * 1000)
                final_video_bitrate = max(200, total_bitrate - final_audio_bitrate)

            # 人間が読みやすい形式に変換
            size_str = SizeEstimator._format_file_size(estimated_size_bytes)

            # デバッグ情報
            SizeEstimator._log_estimation_details(
                original_width, original_height, output_width, output_height,
                resolution_ratio, final_video_bitrate, final_audio_bitrate,
                audio_channels, total_bitrate, size_str, original_file_size,
                max_allowed_bitrate_from_size
            )

            return estimated_size_bytes, size_str

        except Exception as e:
            logger.log(f"ファイルサイズ予測エラー: {str(e)}", "ERROR")
            return 0, "計算エラー"

    @staticmethod
    def _calculate_auto_bitrate(output_width, output_height, quality, output_format,
                               original_bitrate, resolution_ratio, max_allowed_bitrate_from_size):
        """自動ビットレート算出"""
        output_pixels = output_width * output_height

        # 解像度別基準ビットレート（保守的な値に調整）
        base_bitrate_by_resolution = {
            (3840, 2160): 6000,  # 4K UHD
            (2560, 1440): 3000,  # 1440p
            (1920, 1080): 2000,  # フルHD
            (1600, 900): 1400,   # 900p
            (1366, 768): 1000,   # WXGA
            (1280, 720): 800,    # HD
            (1024, 576): 650,    # 1024x576
            (854, 480): 500,     # SD
            (640, 360): 350,     # 360p
            (480, 270): 250,     # 270p (追加)
            (426, 240): 150      # 240p
        }

        # 出力解像度に最も近い基準を見つける
        closest_bitrate = 1000  # デフォルト値
        min_diff = float('inf')
        for (w, h), bitrate in base_bitrate_by_resolution.items():
            diff = abs(output_pixels - (w * h))
            if diff < min_diff:
                min_diff = diff
                closest_bitrate = bitrate

        # 品質による調整係数
        quality_factors = {
            "高": 1.2,   # 高品質は20%増
            "中": 1.0,   # 標準
            "低": 0.8    # 低品質は20%減
        }
        quality_factor = quality_factors.get(quality, 1.0)

        # フォーマットによる効率係数
        if output_format.lower() == "webm":
            format_efficiency = 0.85  # WebM効率
        else:
            format_efficiency = 1.0

        # 推定ビットレートを計算
        estimated_bitrate = closest_bitrate * quality_factor * format_efficiency

        # 元動画のビットレートとの比較
        if original_bitrate > 0:
            adjusted_original_bitrate = original_bitrate * resolution_ratio
            # 元動画ビットレートを超えないよう制限（5%のマージンのみ）
            max_from_original = adjusted_original_bitrate * 1.05
            estimated_bitrate = min(estimated_bitrate, max_from_original)

        # 元ファイルサイズからの制限も適用
        final_bitrate = min(estimated_bitrate, max_allowed_bitrate_from_size)

        # 最小・最大値での制限
        return max(200, min(final_bitrate, 8000))

    @staticmethod
    def _format_file_size(size_bytes):
        """ファイルサイズを人間が読みやすい形式に変換"""
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

    @staticmethod
    def _log_estimation_details(original_width, original_height, output_width, output_height,
                               resolution_ratio, final_video_bitrate, final_audio_bitrate,
                               audio_channels, total_bitrate, size_str, original_file_size,
                               max_allowed_bitrate_from_size):
        """サイズ予測の詳細をログに出力"""
        original_pixels = original_width * original_height
        output_pixels = output_width * output_height

        size_limit_info = ""
        if original_file_size > 0:
            size_limit_info = f", 元ファイル={original_file_size / (1024*1024):.1f}MB, 制限={max_allowed_bitrate_from_size:.0f}kbps"

        logger.log(f"サイズ予測詳細: 元解像度={original_width}x{original_height}({original_pixels:,}px), "
                  f"出力解像度={output_width}x{output_height}({output_pixels:,}px), "
                  f"解像度比={resolution_ratio:.3f}, 映像ビットレート={final_video_bitrate:.0f}kbps, "
                  f"音声={final_audio_bitrate}kbps({audio_channels}), 合計={total_bitrate:.0f}kbps, "
                  f"予想サイズ={size_str}{size_limit_info}")
