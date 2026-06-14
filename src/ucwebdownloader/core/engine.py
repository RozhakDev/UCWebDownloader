import re
import time
import warnings
from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore", category=urllib3.exceptions.InsecureRequestWarning)

from ..utils.helpers import format_duration, format_size

class UCWebDownloader:
    """
    Mesin inti untuk memproses tautan berbagi UCWeb.
    
    Kelas ini mengelola penelusuran folder dan mengekstrak tautan 
    unduhan video langsung dari direktori UCWeb Drive yang dibagikan.
    """

    def __init__(self):
        """Menyiapkan URL dasar dan header peniru perangkat seluler untuk permintaan API."""
        self.share_page_url = "https://drive.ucweb.com/s/"
        self.api_base_url = "https://m-intldrive.ucweb.com/1/clouddrive/share/sharepage"
        self.max_depth = 5
        self.headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
        }

    def extract_pwd_id(self, url: str) -> Optional[str]:
        """
        Mengekstrak ID kata sandi dari URL berbagi.
        
        Args:
            url (str): URL berbagi UCWeb lengkap.
            
        Returns:
            Optional[str]: ID yang diekstrak atau None jika tidak ditemukan.
        """
        match = re.search(r"/s/([a-z0-9]+)", url, re.IGNORECASE)
        if match:
            return match.group(1)
        return None

    def get_stoken_from_page(self, pwd_id: str) -> Optional[str]:
        """
        Mengambil token berbagi dari halaman publik.
        
        Args:
            pwd_id (str): ID folder yang dibagikan.
            
        Returns:
            Optional[str]: Token keamanan yang digunakan untuk panggilan API.
        """
        url = f"{self.share_page_url}{pwd_id}?la=id"

        try:
            response = requests.get(url, headers=self.headers, timeout=30, verify=False)

            if response.status_code != 200:
                return None

            match = re.search(r'"stoken"\s*:\s*"([^"]+)"', response.text, re.IGNORECASE)
            if match:
                return match.group(1)

            return None
        except Exception:
            return None

    def get_v2_detail(
        self,
        pwd_id: str,
        stoken: str,
        pdir_fid: str = "",
        page: int = 1,
        size: int = 100,
    ) -> Dict[str, Any]:
        """
        Mengambil konten folder dan detail file dari API.
        
        Args:
            pwd_id (str): ID folder yang dibagikan.
            stoken (str): Token berbagi yang aktif.
            pdir_fid (str): ID folder induk.
            page (int): Nomor halaman untuk paginasi.
            size (int): Jumlah item per halaman.
            
        Returns:
            Dict[str, Any]: Struktur folder dan daftar file.
        """
        url = f"{self.api_base_url}/detail"
        timestamp = int(time.time() * 1000)
        params = {
            "pr": "UCBrowser",
            "fr": "h5",
            "__t": timestamp,
            "pwd_id": pwd_id,
            "stoken": stoken,
            "pdir_fid": pdir_fid,
            "force": 0,
            "_page": page,
            "_size": size,
            "_fetch_banner": 0,
            "_fetch_share": 0,
            "_fetch_total": 1,
            "_sort": "file_type:asc,updated_at:desc",
            "ip_limit": "",
        }

        headers = self.headers.copy()
        headers.update(
            {
                "Origin": "https://drive.ucweb.com",
                "Referer": f"https://drive.ucweb.com/s/{pwd_id}",
            }
        )

        try:
            response = requests.get(
                url, params=params, headers=headers, timeout=30, verify=False
            )

            if response.status_code != 200:
                return {
                    "success": False,
                    "http_code": response.status_code,
                    "raw": response.text[:500],
                }

            data = response.json()

            if not data or data.get("code") != 0:
                return {
                    "success": False,
                    "error": data.get("message", "Galat tidak dikenal")
                    if data
                    else "Tidak ada data",
                    "data": data,
                }

            return {"success": True, "data": data.get("data", {})}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_download_url(
        self, pwd_id: str, stoken: str, fid: str, fid_token: str
    ) -> Dict[str, Any]:
        """
        Mendapatkan tautan unduhan langsung untuk sebuah file.
        
        Args:
            pwd_id (str): ID folder yang dibagikan.
            stoken (str): Token berbagi yang aktif.
            fid (str): ID file unik.
            fid_token (str): Token untuk file spesifik.
            
        Returns:
            Dict[str, Any]: Respons yang berisi URL target.
        """
        url = f"{self.api_base_url}/download_url"
        timestamp = int(time.time() * 1000)

        params = {
            "pr": "UCBrowser",
            "fr": "h5",
            "__t": timestamp,
            "pwd_id": pwd_id,
            "stoken": stoken,
            "fid": fid,
            "fid_token": fid_token,
        }

        headers = self.headers.copy()
        headers.update(
            {
                "Origin": "https://drive.ucweb.com",
                "Referer": f"https://drive.ucweb.com/s/{pwd_id}",
            }
        )

        try:
            response = requests.get(
                url, params=params, headers=headers, timeout=30, verify=False
            )

            return {
                "http_code": response.status_code,
                "data": response.json() if response.status_code == 200 else None,
                "raw": response.text[:500] if response.status_code != 200 else None,
            }
        except Exception as e:
            return {"http_code": 0, "data": None, "raw": str(e)}

    def get_video_info(
        self, pwd_id: str, stoken: str, fid: str, fid_token: str
    ) -> Dict[str, Any]:
        """
        Mengambil resolusi dan metadata untuk sebuah video.
        
        Args:
            pwd_id (str): ID folder yang dibagikan.
            stoken (str): Token berbagi yang aktif.
            fid (str): ID file unik.
            fid_token (str): Token untuk file spesifik.
            
        Returns:
            Dict[str, Any]: Metadata termasuk durasi dan kualitas.
        """
        url = f"{self.api_base_url}/video_preview"
        timestamp = int(time.time() * 1000)

        params = {
            "pr": "UCBrowser",
            "fr": "h5",
            "__t": timestamp,
            "pwd_id": pwd_id,
            "stoken": stoken,
            "fid": fid,
            "fid_token": fid_token,
        }

        headers = self.headers.copy()
        headers.update(
            {
                "Origin": "https://drive.ucweb.com",
                "Referer": f"https://drive.ucweb.com/s/{pwd_id}",
            }
        )

        try:
            response = requests.get(
                url, params=params, headers=headers, timeout=30, verify=False
            )

            return {
                "http_code": response.status_code,
                "data": response.json() if response.status_code == 200 else None,
                "raw": response.text[:500] if response.status_code != 200 else None,
            }
        except Exception as e:
            return {"http_code": 0, "data": None, "raw": str(e)}

    def is_folder(self, item: Dict[str, Any]) -> bool:
        """
        Memeriksa apakah sebuah item adalah direktori.
        
        Args:
            item (Dict[str, Any]): Entri item API.
            
        Returns:
            bool: True jika item tersebut adalah folder.
        """
        if item.get("dir") is True:
            return True
        if item.get("file") is False:
            return True
        return False

    def is_video_file(self, file: Dict[str, Any]) -> bool:
        """
        Memeriksa apakah sebuah file adalah video berdasarkan tipe atau ekstensi.
        
        Args:
            file (Dict[str, Any]): Entri file API.
            
        Returns:
            bool: True jika diidentifikasi sebagai file video.
        """
        format_type = file.get("format_type", "")
        if format_type.startswith("video/"):
            return True

        file_name = file.get("file_name", "")
        if file_name:
            ext = file_name.split(".")[-1].lower() if "." in file_name else ""
            video_exts = ["mp4", "mov", "avi", "mkv", "wmv", "flv", "m4v", "webm", "3gp"]
            if ext in video_exts:
                return True
        return False

    def get_all_files_recursive(
        self,
        pwd_id: str,
        stoken: str,
        pdir_fid: str = "",
        depth: int = 0,
        path: str = "",
        debug_info: Optional[Dict] = None,
        visited_fids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Memindai folder secara rekursif untuk mengumpulkan semua file.
        
        Args:
            pwd_id (str): ID folder yang dibagikan.
            stoken (str): Token berbagi yang aktif.
            pdir_fid (str): Folder saat ini yang akan dipindai.
            depth (int): Tingkat kedalaman penelusuran saat ini.
            path (str): String jalur internal.
            debug_info (Dict): Kamus untuk melacak loop.
            visited_fids (List): Daftar folder yang sudah dipindai.
            
        Returns:
            Dict[str, Any]: Daftar file yang ditemukan dan statistik pemindaian.
        """

        if visited_fids is None:
            visited_fids = []

        if depth > self.max_depth:
            return {"files": [], "folders_scanned": 0, "error": "Kedalaman maksimum tercapai"}

        if pdir_fid and pdir_fid in visited_fids:
            if debug_info is not None:
                debug_info["circular_detected"].append(
                    {"fid": pdir_fid, "depth": depth, "path": path}
                )
            return {
                "files": [],
                "folders_scanned": 0,
                "error": "Referensi sirkular terdeteksi",
            }

        if pdir_fid:
            visited_fids.append(pdir_fid)

        all_files = []
        folders_scanned = 0

        v2_result = self.get_v2_detail(pwd_id, stoken, pdir_fid)

        if not v2_result["success"]:
            return {
                "files": [],
                "folders_scanned": 0,
                "error": f"Gagal mengambil folder: {v2_result.get('error', 'Tidak dikenal')}",
            }

        v2_data = v2_result["data"]
        items = v2_data.get("list", [])

        for item in items:
            item_path = f"{path}/{item.get('file_name', 'tidak dikenal')}"
            item_fid = item.get("fid", "")

            is_folder = self.is_folder(item)

            if is_folder and item_fid not in visited_fids:
                folders_scanned += 1
                sub_result = self.get_all_files_recursive(
                    pwd_id, stoken, item_fid, depth + 1, item_path, debug_info, visited_fids
                )
                all_files.extend(sub_result["files"])
                folders_scanned += sub_result["folders_scanned"]
            else:
                item["path"] = item_path
                item["depth"] = depth
                all_files.append(item)

        return {"files": all_files, "folders_scanned": folders_scanned}

    def process_folder(
        self,
        folder_url: str,
        file_index: Optional[int] = None,
        fetch_all: bool = True,
        recursive: bool = True,
        on_progress = None
    ) -> Dict[str, Any]:
        """
        Mengatur alur ekstraksi dari URL hingga hasil akhir.
        
        Args:
            folder_url (str): Tautan berbagi UCWeb.
            file_index (int): Indeks opsional untuk file tunggal.
            fetch_all (bool): Proses semua video dalam folder.
            recursive (bool): Sertakan subfolder dalam pemindaian.
            on_progress (callable): Fungsi untuk pembaruan progres.
            
        Returns:
            Dict[str, Any]: Daftar metadata video dan tautan yang terorganisir.
        """

        try:
            pwd_id = self.extract_pwd_id(folder_url)
            if not pwd_id:
                return {"status": "error", "message": "Format URL folder tidak valid"}

            stoken = self.get_stoken_from_page(pwd_id)
            if not stoken:
                return {"status": "error", "message": "Gagal mendapatkan stoken dari halaman berbagi"}

            if recursive:
                recursive_result = self.get_all_files_recursive(pwd_id, stoken, "", 0, "", None, [])
                files = recursive_result["files"]
                folders_scanned = recursive_result["folders_scanned"]
            else:
                v2_result = self.get_v2_detail(pwd_id, stoken, "")
                if not v2_result["success"]:
                    return {"status": "error", "message": "Gagal mengambil detail folder"}
                files = v2_result["data"].get("list", [])
                folders_scanned = 0
                files = [f for f in files if not self.is_folder(f)]

            if not files:
                return {"status": "error", "message": "Tidak ada file ditemukan dalam folder"}

            video_files = [f for f in files if self.is_video_file(f)]
            if not video_files:
                video_files = files

            if fetch_all:
                all_videos = []
                success_count = 0
                failed_count = 0

                for idx, file in enumerate(video_files):
                    if on_progress:
                        on_progress(idx + 1, len(video_files), file.get("file_name", "tidak dikenal"))

                    fid = file.get("fid")
                    fid_token = file.get("share_fid_token") or file.get("fid_token")

                    base_info = {
                        "index": idx,
                        "name": file.get("file_name", "tidak dikenal"),
                        "path": file.get("path", f"/{file.get('file_name', 'tidak dikenal')}"),
                        "depth": file.get("depth", 0),
                        "fid": fid,
                        "size": file.get("size", 0),
                        "size_mb": format_size(file.get("size", 0)),
                        "type": file.get("format_type", "tidak dikenal"),
                    }

                    if not fid_token:
                        all_videos.append({**base_info, "status": "error", "error": "fid_token tidak ditemukan"})
                        failed_count += 1
                        continue

                    video_info_result = self.get_video_info(pwd_id, stoken, fid, fid_token)
                    if video_info_result["http_code"] == 404:
                        video_info_result = self.get_download_url(pwd_id, stoken, fid, fid_token)

                    if video_info_result["http_code"] != 200:
                        all_videos.append({**base_info, "status": "error", "error": f"HTTP Gagal {video_info_result['http_code']}"})
                        failed_count += 1
                        continue

                    video_info = video_info_result["data"]
                    if video_info.get("code") != 0:
                        all_videos.append({**base_info, "status": "error", "error": video_info.get("message", "Galat tidak dikenal")})
                        failed_count += 1
                        continue

                    data = video_info.get("data", {})
                    play_info = data.get("play_info", {})
                    download_url = play_info.get("url") or data.get("download_url") or data.get("url")
                    
                    created_at = None
                    if file.get("created_at"):
                        created_at = datetime.fromtimestamp(int(file["created_at"]) / 1000).strftime("%Y-%m-%d %H:%M:%S")

                    all_videos.append({
                        **base_info,
                        "status": "success",
                        "created_at": created_at,
                        "video_info": {
                            "duration": play_info.get("duration", 0),
                            "duration_formatted": format_duration(play_info.get("duration", 0)),
                            "resolution": {
                                "width": play_info.get("width", 0),
                                "height": play_info.get("height", 0),
                                "label": f"{play_info.get('height', 0)}p",
                            },
                        },
                        "download": {
                            "url": download_url,
                            "thumbnail": data.get("preview_url"),
                        },
                    })
                    success_count += 1
                    time.sleep(0.1)

                return {
                    "status": "success",
                    "mode": "fetch_all",
                    "videos": all_videos,
                }
            return {"status": "error", "message": "Hanya mode fetch_all yang didukung dalam versi modular ini"}

        except Exception as e:
            return {"status": "error", "message": str(e)}