import os
import time
from pathlib import Path
from typing import List
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent


class FolderWatcher(FileSystemEventHandler):
    def __init__(self, folder_path: str, callback):
        self.folder_path = folder_path
        self.callback = callback
        self.observer = None

    def on_created(self, event: FileCreatedEvent):
        if event.is_directory:
            return
        ext = event.src_path.lower().split(".")[-1]
        if ext in ["jpg", "jpeg", "png", "gif", "webp", "bmp"]:
            time.sleep(0.5)
            self.callback(event.src_path)


class FolderSyncService:
    def __init__(self):
        self.watchers: dict = {}

    def start_watching(self, folder_path: str, callback):
        if folder_path in self.watchers:
            return

        handler = FolderWatcher(folder_path, callback)
        observer = Observer()
        observer.schedule(handler, folder_path, recursive=False)
        observer.start()
        self.watchers[folder_path] = observer

    def stop_watching(self, folder_path: str):
        if folder_path in self.watchers:
            self.watchers[folder_path].stop()
            del self.watchers[folder_path]

    def scan_folder(self, folder_path: str, recursive: bool = False) -> List[str]:
        image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
        image_files = []

        path = Path(folder_path)
        pattern = "**/*" if recursive else "*"

        for file_path in path.glob(pattern):
            if file_path.suffix.lower() in image_extensions:
                image_files.append(str(file_path))

        return sorted(image_files)


folder_sync_service = FolderSyncService()
