import os
import threading
import heapq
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
            "largest_folders": [],
            "categories": {},
            "stopped": False
        }

        categories = defaultdict(int)
        folder_sizes = {}
        largest = []

        extensions = {
            ".jpg": "Изображения",
            ".jpeg": "Изображения",
            ".png": "Изображения",
            ".webp": "Изображения",
            ".gif": "Изображения",
            ".mp4": "Видео",
            ".mkv": "Видео",
            ".avi": "Видео",
            ".mov": "Видео",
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
            topdown=False,
            onerror=handle_error
        ):

            if self.stop_event.is_set():
                result["stopped"] = True
                break

            current_size = 0

            for filename in filenames:

                if self.stop_event.is_set():
                    result["stopped"] = True
                    break

                full_path = os.path.join(current, filename)

                try:
                    size = os.path.getsize(full_path)

                    result["files"] += 1
                    result["total_size"] += size
                    current_size += size

                    extension = os.path.splitext(
                        filename
                    )[1].lower()

                    category = extensions.get(
                        extension,
                        "Другие файлы"
                    )

                    categories[category] += size

                    item = {
                        "name": filename,
                        "path": full_path,
                        "size": size
                    }

                    if len(largest) < 100:
                        heapq.heappush(
                            largest,
                            (size, result["files"], item)
                        )
                    elif size > largest[0][0]:
                        heapq.heapreplace(
                            largest,
                            (size, result["files"], item)
                        )

                except OSError:
                    result["errors"] += 1

            for directory in dirs:
                folder_path = os.path.join(
                    current,
                    directory
                )

                current_size += folder_sizes.get(
                    folder_path,
                    0
                )

            folder_sizes[current] = current_size
            result["folders"] += len(dirs)

            if on_progress:
                on_progress(
                    result["files"],
                    result["folders"],
                    result["total_size"]
                )

        result["largest_files"] = [
            item[2]
            for item in sorted(
                largest,
                reverse=True
            )
        ]

        result["largest_folders"] = [
            {
                "path": folder,
                "name": os.path.basename(folder) or folder,
                "size": size
            }
            for folder, size in sorted(
                folder_sizes.items(),
                key=lambda item: item[1],
                reverse=True
            )[:50]
        ]

        result["categories"] = dict(categories)

        return result
