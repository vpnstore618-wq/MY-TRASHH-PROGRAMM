import os
import threading
from collections import defaultdict


class DiskScanner:

    def __init__(self):
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def scan(self, path, on_progress=None):
        self.stop_event.clear()

        result = {
            "files": 0,
            "folders": 0,
            "total_size": 0,
            "errors": 0,
            "largest_files": [],
            "categories": defaultdict(int),
            "stopped": False
        }

        extensions = {
            ".jpg": "Изображения",
            ".jpeg": "Изображения",
            ".png": "Изображения",
            ".webp": "Изображения",
            ".mp4": "Видео",
            ".mkv": "Видео",
            ".avi": "Видео",
            ".mp3": "Музыка",
            ".wav": "Музыка",
            ".flac": "Музыка",
            ".pdf": "Документы",
            ".doc": "Документы",
            ".docx": "Документы",
            ".txt": "Документы",
            ".zip": "Архивы",
            ".rar": "Архивы",
            ".7z": "Архивы",
            ".apk": "Приложения"
        }

        def handle_error(error):
            result["errors"] += 1

        for current, dirs, filenames in os.walk(
            path,
            onerror=handle_error
        ):
            if self.stop_event.is_set():
                result["stopped"] = True
                break

            result["folders"] += len(dirs)

            for filename in filenames:
                if self.stop_event.is_set():
                    result["stopped"] = True
                    break

                full_path = os.path.join(current, filename)

                try:
                    size = os.path.getsize(full_path)
                    extension = os.path.splitext(filename)[1].lower()

                    result["files"] += 1
                    result["total_size"] += size

                    category = extensions.get(
                        extension,
                        "Другие файлы"
                    )

                    result["categories"][category] += size

                    result["largest_files"].append({
                        "name": filename,
                        "path": full_path,
                        "size": size
                    })

                    if len(result["largest_files"]) > 100:
                        result["largest_files"].sort(
                            key=lambda item: item["size"],
                            reverse=True
                        )
                        result["largest_files"] = (
                            result["largest_files"][:50]
                        )

                except OSError:
                    result["errors"] += 1

            if on_progress:
                on_progress(
                    result["files"],
                    result["folders"],
                    result["total_size"]
                )

        result["largest_files"].sort(
            key=lambda item: item["size"],
            reverse=True
        )

        result["categories"] = dict(result["categories"])

        return result
