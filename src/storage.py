"""
Storage backend for persisting schedule data.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models import Event


class Storage:
    """JSON file-based storage for schedule events."""

    DEFAULT_DATA_DIR = Path.home() / ".timeslot"
    DATA_FILE = "schedule.json"

    def __init__(self, data_dir: Optional[Path] = None):
        """Initialize storage with optional custom data directory."""
        self._data_dir = data_dir or self.DEFAULT_DATA_DIR
        self._data_file = self._data_dir / self.DATA_FILE
        self._ensure_dir()

    def _ensure_dir(self):
        """Ensure data directory exists."""
        self._data_dir.mkdir(parents=True, exist_ok=True)

    def load_events(self) -> List[Event]:
        """Load events from storage file."""
        if not self._data_file.exists():
            return []

        try:
            with open(self._data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [Event.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Backup corrupted file and return empty
            backup_path = self._data_file.with_suffix(".json.bak")
            if self._data_file.exists():
                import shutil
                shutil.copy2(self._data_file, backup_path)
            return []

    def save_events(self, events: List[Event]) -> None:
        """Save events to storage file."""
        data = [event.to_dict() for event in events]
        with open(self._data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    def get_storage_path(self) -> str:
        """Get the path to the data file."""
        return str(self._data_file)

    def get_data_dir(self) -> str:
        """Get the data directory path."""
        return str(self._data_dir)

    def import_events(self, events: List[Event], merge: bool = True) -> int:
        """Import events from external source."""
        existing = self.load_events() if merge else []
        existing_ids = {e.id for e in existing}
        added_count = 0

        for event in events:
            if event.id not in existing_ids:
                existing.append(event)
                added_count += 1

        data = [event.to_dict() for event in existing]
        with open(self._data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        return added_count

    def export_raw(self) -> str:
        """Export raw JSON data."""
        if not self._data_file.exists():
            return "[]"
        return self._data_file.read_text(encoding="utf-8")
