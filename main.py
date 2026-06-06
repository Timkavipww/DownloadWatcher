import re
import shutil
import threading
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

WATCH_FOLDER = Path.home() / "Downloads"

TEMP_EXTENSIONS = {".part", ".crdownload", ".tmp"}
TEMP_NAME_PATTERN = re.compile(r"^_[A-Za-z0-9]{6,}$")

LOG_FILE = WATCH_FOLDER / "file_mover.log"

SPOTIDOWN_PREFIX = "SpotiDown.App"

RULES = {
    "Documents": (".pdf", ".docx", ".txt", ".xlsx"),
    "Installation": (".exe", ".msi"),
    "Images": (".jpg", ".jpeg", ".png", ".gif", ".bmp"),
    "Video": (".mp4", ".mkv", ".mov", ".avi"),
    "Archives": (".zip", ".rar"),
    "Music": (".mp3", ".wav", ".flac"),
}

IGNORED_FILES = {
    LOG_FILE.name,
}

OTHERS = "Others"

processing = set()
processed = set()
lock = threading.Lock()
log_lock = threading.Lock()

last_event_time = defaultdict(float)


def log(message: str):
    timestamp = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

    line = f"[{timestamp}] {message}\n"

    with log_lock:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)


def file_key(path: Path) -> str:
    return path.name.lower()


def is_temp(path: Path) -> bool:
    return path.suffix.lower() in TEMP_EXTENSIONS or bool(
        TEMP_NAME_PATTERN.match(path.stem)
    )


def clean_name(name: str) -> str:
    return name.replace(SPOTIDOWN_PREFIX + " - ", "", 1).strip()


def safe_move(src: Path, dest: Path):
    counter = 1
    original = dest

    while dest.exists():
        dest = original.with_stem(f"copy_{original.stem}_{counter}")
        counter += 1

    log(f"[MOVE] {src} -> {dest}")

    shutil.move(str(src), str(dest))


def wait_until_ready(path: Path) -> bool:
    stable = 0
    last_size = -1

    while True:
        if not path.exists():
            return False

        try:
            size = path.stat().st_size
        except OSError:
            return False

        if size == last_size:
            stable += 1
            if stable >= 3:
                return True
        else:
            stable = 0
            last_size = size

        time.sleep(1)


class DownloadProcessor:
    @staticmethod
    def already_processed(path: Path) -> bool:
        return file_key(path) in processed

    @staticmethod
    def mark_processed(path: Path):
        processed.add(file_key(path))

    @staticmethod
    def process(path: Path):

        key = file_key(path)

        with lock:
            if key in processing:
                return
            processing.add(key)

        try:
            if is_temp(path):
                return

            if not wait_until_ready(path):
                return

            log(f"[READY] {path}")

            DownloadProcessor.mark_processed(path)

            # rename SpotiDown
            if path.name.startswith(SPOTIDOWN_PREFIX):
                new_name = clean_name(path.name)
                new_path = path.with_name(new_name)

                try:
                    path.rename(new_path)
                    path = new_path
                except Exception as e:
                    log(f"[ERROR] rename failed: {e}")

            FileOrganizer.organize()

        finally:
            with lock:
                processing.discard(key)


class FileOrganizer:
    @staticmethod
    def organize():
        for folder in (*RULES.keys(), OTHERS):
            (WATCH_FOLDER / folder).mkdir(exist_ok=True)

        for item in WATCH_FOLDER.iterdir():
            if item.is_dir():
                continue

            if item.suffix.lower() in TEMP_EXTENSIONS:
                continue

            if item.name in IGNORED_FILES:
                continue

            if item.suffix == ".log":
                continue

            ext = item.suffix.lower()
            moved = False

            for folder, exts in RULES.items():
                if ext in exts:
                    safe_move(item, WATCH_FOLDER / folder / item.name)
                    moved = True
                    break

            if not moved:
                safe_move(item, WATCH_FOLDER / OTHERS / item.name)


def to_path(value: str | bytes) -> Path:
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="ignore")
    return Path(value)


class Handler(FileSystemEventHandler):
    def on_moved(self, event):
        if event.is_directory:
            return

        if event.src_path and LOG_FILE.name in str(event.src_path):
            return

        dst = to_path(event.dest_path)
        src = to_path(event.src_path)

        if src.suffix == ".part" and dst.suffix == ".part":
            return

        if src.suffix == ".part" and dst.suffix != ".part":
            DownloadProcessor.process(dst)


def main():
    observer = Observer()

    observer.schedule(
        Handler(),
        str(WATCH_FOLDER),
        recursive=False,
    )

    observer.start()

    print(f"Monitoring: {WATCH_FOLDER.resolve()}")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()


if __name__ == "__main__":
    main()
