"""
拡張機能ダウンローダーモジュール
"""
import os
import platform
import urllib.request
import urllib.error
import hashlib
import zipfile
from .config import get_resource_path, CONFIG_DIR

class ExtensionDownloader:
    def __init__(self):
        self.downloads = {
            "nnedi3_weights": {
                "name": "NNEDI3 重みファイル",
                "description": "高品質スケーリング用のニューラルネットワーク重み (約2MB)",
                "url": "https://github.com/dubhater/vapoursynth-nnedi3/raw/master/src/nnedi3_weights.bin",
                "filename": "nnedi3_weights.bin",
                "path": "tools/nnedi3_weights.bin",
                "size": 2048576,  # 約2MB
                "sha256": None,  # オプション：チェックサム検証
                "required_for": "NNEDI高品質スケーリング"
            },
        }

    def get_download_info(self, key):
        """ダウンロード情報を取得"""
        return self.downloads.get(key)

    def get_all_downloads(self):
        """すべてのダウンロード可能な拡張機能を取得"""
        return self.downloads

    def get_platform_key(self, base_key):
        """プラットフォームに応じたキーを取得"""
        # Real-ESRGAN機能は削除済み
        return base_key

    def is_downloaded(self, key):
        """ファイルがダウンロード済みかチェック"""
        download_info = self.downloads.get(key)
        if not download_info:
            return False
        
        # アーカイブ形式の場合は実行ファイルの存在をチェック
        if download_info.get("type") == "archive":
            executable_path = get_resource_path(download_info["executable"])
            return os.path.exists(executable_path)
        else:
            file_path = get_resource_path(download_info["path"])
            return os.path.exists(file_path)

    def get_file_path(self, key):
        """ファイルの完全パスを取得"""
        download_info = self.downloads.get(key)
        if not download_info:
            return None
        
        return get_resource_path(download_info["path"])

    def download_file(self, key, progress_callback=None):
        """
        ファイルをダウンロード
        progress_callback: (current_bytes, total_bytes, percent) -> None
        """
        download_info = self.downloads.get(key)
        if not download_info:
            raise ValueError(f"不明なダウンロードキー: {key}")

        url = download_info["url"]
        file_path = get_resource_path(download_info["path"])
        
        # ディレクトリが存在しない場合は作成
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        try:
            # カスタムプログレスフック
            def progress_hook(block_num, block_size, total_size):
                if progress_callback:
                    downloaded = block_num * block_size
                    if total_size > 0:
                        percent = min(100, (downloaded * 100) // total_size)
                    else:
                        percent = 0
                    progress_callback(downloaded, total_size, percent)

            # ダウンロード実行
            urllib.request.urlretrieve(url, file_path, reporthook=progress_hook)

            # ファイルサイズ検証（オプション）
            if download_info.get("size"):
                actual_size = os.path.getsize(file_path)
                expected_size = download_info["size"]
                # サイズが大幅に異なる場合は警告（±10%の誤差は許容）
                if abs(actual_size - expected_size) > expected_size * 0.1:
                    print(f"警告: ファイルサイズが予想と異なります (実際: {actual_size}, 予想: {expected_size})")

            # チェックサム検証（オプション）
            if download_info.get("sha256"):
                if not self._verify_checksum(file_path, download_info["sha256"]):
                    os.remove(file_path)  # 破損ファイルを削除
                    raise ValueError("ダウンロードファイルのチェックサムが一致しません")

            # アーカイブの場合は展開
            if download_info.get("type") == "archive":
                extract_path = get_resource_path(download_info["extract_to"])
                self._extract_archive(file_path, extract_path)
                
                # 実行ファイルに実行権限を付与（Linux/macOS）
                executable_path = get_resource_path(download_info["executable"])
                if os.path.exists(executable_path) and platform.system() != "Windows":
                    os.chmod(executable_path, 0o755)

            return file_path

        except urllib.error.URLError as e:
            raise ConnectionError(f"ダウンロードに失敗しました: {str(e)}")
        except Exception as e:
            # 失敗時は部分ダウンロードファイルを削除
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
            raise Exception(f"ダウンロードエラー: {str(e)}")

    def delete_file(self, key):
        """ダウンロード済みファイルを削除"""
        download_info = self.downloads.get(key)
        if not download_info:
            return False

        try:
            # アーカイブの場合は展開フォルダを削除
            if download_info.get("type") == "archive":
                extract_path = get_resource_path(download_info["extract_to"])
                if os.path.exists(extract_path):
                    import shutil
                    shutil.rmtree(extract_path)
            
            # ダウンロードファイルを削除
            file_path = get_resource_path(download_info["path"])
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return True
        except Exception as e:
            raise Exception(f"ファイル削除エラー: {str(e)}")

    def _extract_archive(self, archive_path, extract_path):
        """アーカイブファイルを展開"""
        try:
            os.makedirs(extract_path, exist_ok=True)
            
            if archive_path.endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_path)
            else:
                raise ValueError(f"未対応のアーカイブ形式: {archive_path}")
                
        except Exception as e:
            raise Exception(f"アーカイブ展開エラー: {str(e)}")

    def get_file_size(self, key):
        """ダウンロード済みファイルのサイズを取得"""
        if not self.is_downloaded(key):
            return 0
        
        file_path = self.get_file_path(key)
        if file_path and os.path.exists(file_path):
            return os.path.getsize(file_path)
        return 0

    def _verify_checksum(self, file_path, expected_sha256):
        """ファイルのSHA256チェックサムを検証"""
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            actual_sha256 = sha256_hash.hexdigest()
            return actual_sha256.lower() == expected_sha256.lower()
        except Exception:
            return False

    def get_status_summary(self):
        """すべての拡張機能のステータスサマリーを取得"""
        summary = {}
        for key, info in self.downloads.items():
            summary[key] = {
                "name": info["name"],
                "downloaded": self.is_downloaded(key),
                "size": self.get_file_size(key) if self.is_downloaded(key) else info.get("size", 0),
                "required_for": info["required_for"]
            }
        return summary

# シングルトンインスタンス
extension_downloader = ExtensionDownloader()