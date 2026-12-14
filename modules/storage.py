"""Small JSON storage helpers shared by the application modules."""

import json
import os
from pathlib import Path
from typing import Any


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
DATA_FILES = {
    "students": DATA_DIR / "students.json",
    "attendance": DATA_DIR / "attendance.json",
    "marks": DATA_DIR / "marks.json",
}
COMBINED_DATA_FILE = DATA_DIR / "student_data.json"


class DataStoreError(Exception):
    """Raised when a JSON data file cannot be read or written."""


def ensure_project_structure() -> None:
    """Create the runtime folders and JSON files when they are missing."""
    for folder in (DATA_DIR, PROJECT_DIR / "tests", PROJECT_DIR / "screenshots"):
        os.makedirs(folder, exist_ok=True)

    combined_data: dict[str, Any] = {}
    if COMBINED_DATA_FILE.exists() and COMBINED_DATA_FILE.stat().st_size:
        combined_data = JsonFileStore(COMBINED_DATA_FILE).read()
        if not isinstance(combined_data, dict):
            raise DataStoreError(f"Combined data in {COMBINED_DATA_FILE} must be a JSON object.")

    migrating_combined_file = bool(combined_data)
    separate_files_preexisting = any(
        data_file.exists() and data_file.stat().st_size for data_file in DATA_FILES.values()
    )
    for collection, data_file in DATA_FILES.items():
        if data_file.exists() and data_file.stat().st_size:
            continue
        records = combined_data.get(collection, [])
        if not isinstance(records, list):
            raise DataStoreError(f"Combined {collection} data must be a JSON list.")
        JsonFileStore(data_file).write(records)

    if migrating_combined_file and not separate_files_preexisting and all(
        data_file.exists() and data_file.stat().st_size for data_file in DATA_FILES.values()
    ):
        try:
            COMBINED_DATA_FILE.unlink(missing_ok=True)
        except OSError as error:
            raise DataStoreError(
                f"Could not remove migrated data file {COMBINED_DATA_FILE}: {error}"
            ) from error


class JsonFileStore:
    """Read and write one JSON file, treating an empty file as an empty list."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        os.makedirs(self.path.parent, exist_ok=True)
        if not self.path.exists():
            self.write([])

    def read(self) -> Any:
        try:
            contents = self.path.read_text(encoding="utf-8")
            if not contents.strip():
                return []
            return json.loads(contents)
        except (OSError, json.JSONDecodeError) as error:
            raise DataStoreError(f"Could not read {self.path}: {error}") from error

    def write(self, data: Any) -> None:
        try:
            self.path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        except (OSError, json.JSONDecodeError) as error:
            raise DataStoreError(f"Could not write {self.path}: {error}") from error
