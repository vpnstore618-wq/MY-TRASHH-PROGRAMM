import threading
import heapq
from collections import defaultdict

from jnius import autoclass


Uri = autoclass("android.net.Uri")
DocumentsContract = autoclass(
    "android.provider.DocumentsContract"
)
Document = autoclass(
    "android.provider.DocumentsContract$Document"
)

PythonActivity = autoclass(
    "org.kivy.android.PythonActivity"
)


class SAFScanner:

    def __init__(self):
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def scan(self, tree_uri, on_progress=None):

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
        largest_files = []
        folder_sizes = {}
        visited = set()
        sequence = 0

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

        resolver = (
            PythonActivity.mActivity
            .getContentResolver()
        )

        tree = Uri.parse(tree_uri)

        def get_column(cursor, name):
            index = cursor.getColumnIndex(name)
            return index

        def scan_directory(document_id, folder_name):

            nonlocal sequence

            if self.stop_event.is_set():
                result["stopped"] = True
                return 0

            if document_id in visited:
                return 0

            visited.add(document_id)

            total = 0

            try:
                children_uri = (
                    DocumentsContract
                    .buildChildDocumentsUriUsingTree(
                        tree,
                        document_id
                    )
                )

                cursor = resolver.query(
                    children_uri,
                    None,
                    None,
                    None,
                    None
                )

                if cursor is None:
                    result["errors"] += 1
                    return 0

                try:
                    name_col = get_column(
                        cursor,
                        Document.COLUMN_DISPLAY_NAME
                    )

                    id_col = get_column(
                        cursor,
                        Document.COLUMN_DOCUMENT_ID
                    )

                    mime_col = get_column(
                        cursor,
                        Document.COLUMN_MIME_TYPE
                    )

                    size_col = get_column(
                        cursor,
                        Document.COLUMN_SIZE
                    )

                    if min(
                        name_col,
                        id_col,
                        mime_col
                    ) < 0:
                        result["errors"] += 1
                        return 0

                    if cursor.moveToFirst():

                        while not cursor.isAfterLast():

                            if self.stop_event.is_set():
                                result["stopped"] = True
                                break

                            try:
                                name = cursor.getString(
                                    name_col
                                )

                                child_id = cursor.getString(
                                    id_col
                                )

                                mime = cursor.getString(
                                    mime_col
                                )

                                if mime == Document.MIME_TYPE_DIR:

                                    result["folders"] += 1

                                    child_size = scan_directory(
                                        child_id,
                                        name
                                    )

                                    total += child_size

                                else:

                                    size = 0

                                    if size_col >= 0:
                                        value = cursor.getLong(
                                            size_col
                                        )

                                        if value > 0:
                                            size = value

                                    result["files"] += 1
                                    result["total_size"] += size
                                    total += size

                                    extension = (
                                        name.rsplit(".", 1)[-1]
                                        .lower()
                                        if "." in name
                                        else ""
                                    )

                                    category = extensions.get(
                                        "." + extension,
                                        "Другие файлы"
                                    )

                                    categories[category] += size

                                    sequence += 1

                                    item = {
                                        "name": name,
                                        "path": str(
                                            DocumentsContract
                                            .buildDocumentUriUsingTree(
                                                tree,
                                                child_id
                                            )
                                        ),
                                        "size": size
                                    }

                                    entry = (
                                        size,
                                        sequence,
                                        item
                                    )

                                    if len(largest_files) < 100:
                                        heapq.heappush(
                                            largest_files,
                                            entry
                                        )

                                    elif size > largest_files[0][0]:
                                        heapq.heapreplace(
                                            largest_files,
                                            entry
                                        )

                            except Exception:
                                result["errors"] += 1

                            cursor.moveToNext()

                finally:
                    cursor.close()

            except Exception:
                result["errors"] += 1

            folder_sizes[folder_name] = total

            if on_progress:
                on_progress(
                    result["files"],
                    result["folders"],
                    result["total_size"]
                )

            return total

        try:
            root_id = (
                DocumentsContract.getTreeDocumentId(tree)
            )

            scan_directory(
                root_id,
                "Выбранная папка"
            )

        except Exception as error:
            result["errors"] += 1
            print("SAF scan error:", error)

        result["largest_files"] = [
            entry[2]
            for entry in sorted(
                largest_files,
                reverse=True
            )
        ]

        result["largest_folders"] = [
            {
                "name": name,
                "path": name,
                "size": size
            }
            for name, size in sorted(
                folder_sizes.items(),
                key=lambda item: item[1],
                reverse=True
            )[:50]
        ]

        result["categories"] = dict(categories)

        return result
