import sqlite3
from pathlib import Path
import hashlib
import shutil
from datetime import datetime
from typing import Optional


class FileStore:
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        hash TEXT UNIQUE,
        time TEXT
    );
    CREATE TABLE IF NOT EXISTS log_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        hash TEXT,
        issues TEXT,
        id_key TEXT,
        time TEXT
    );
    """

    def __init__(self, db_file: str = "meddata.db", archive_dir: str = "archive"):
        self.db_file = Path(db_file)
        self.archive_folder = Path(archive_dir)

        self.conn = sqlite3.connect(str(self.db_file))
        self.conn.executescript(self.SCHEMA)
        self.conn.commit()

        self.archive_folder.mkdir(parents=True, exist_ok=True)

    def create_hash(self, file_path: Path) -> str:
        md5 = hashlib.md5()

        with file_path.open("rb") as file:
            for block in iter(lambda: file.read(8192), b""):
                md5.update(block)

        return md5.hexdigest()

    def hash_exists(self, hash_value: str) -> bool:
        cursor = self.conn.execute(
            "SELECT 1 FROM records WHERE hash = ?",
            (hash_value,),
        )
        return cursor.fetchone() is not None

    def save_record(self, name: str, hash_value: str):
        self.conn.execute(
            "INSERT OR IGNORE INTO records (name, hash, time) VALUES (?, ?, datetime('now'))",
            (name, hash_value),
        )
        self.conn.commit()

    def archive_data(self, source_path: Path) -> Path:
        folder_time = datetime.utcnow().strftime("%Y/%m/%d/%H%M%S")

        destination_folder = self.archive_folder.joinpath(*folder_time.split("/"))
        destination_folder.mkdir(parents=True, exist_ok=True)

        destination_path = destination_folder / source_path.name

        shutil.copy2(source_path, destination_path)

        hash_value = self.create_hash(destination_path)
        self.save_record(destination_path.name, hash_value)

        return destination_path

    def save_error(self, source_path: Path, issues: list, id_key: Optional[str] = None):
        hash_value = self.create_hash(source_path) if source_path.exists() else None

        issue_text = "\n".join(issues)

        self.conn.execute(
            "INSERT INTO log_entries (name, hash, issues, id_key, time) VALUES (?, ?, ?, ?, datetime('now'))",
            (source_path.name, hash_value, issue_text, id_key),
        )
        self.conn.commit()

        log_file = source_path.with_suffix(".log")

        with log_file.open("w", encoding="utf-8") as file:
            file.write(f"GUID: {id_key or 'N/A'}\n")
            file.write("Issues:\n")

            for issue in issues:
                file.write(f"- {issue}\n")

        return log_file