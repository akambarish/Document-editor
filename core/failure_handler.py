"""
Failure handler: logs conversion failures to a JSON file and copies the
failed source file to a dedicated "failed" directory.
"""

import json
import shutil
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import FAILURE_LOG_FILENAME


class FailureHandler:
    """Manages conversion failure logging and failed-file storage."""

    def __init__(self, failed_dir: Path) -> None:
        self._failed_dir = Path(failed_dir)
        self._failed_dir.mkdir(parents=True, exist_ok=True)
        self._log_path = self._failed_dir / FAILURE_LOG_FILENAME
        self._entries: list[dict[str, Any]] = self._load_existing()

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def record_failure(
        self,
        source_file: Path,
        input_dir: Path,
        error_message: str,
        exception: Exception | None = None,
    ) -> None:
        """Log a failure and copy the file to the failed directory.

        The subfolder structure relative to *input_dir* is preserved inside
        the failed directory.
        """
        # Determine destination path (preserve subfolder hierarchy)
        try:
            rel = source_file.relative_to(input_dir)
        except ValueError:
            rel = Path(source_file.name)

        dest = self._failed_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)

        # Copy the file
        copied_to = ""
        try:
            shutil.copy2(source_file, dest)
            copied_to = str(dest)
        except Exception as copy_exc:
            copied_to = f"COPY FAILED: {copy_exc}"

        # Build log entry
        entry: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source_file": str(source_file),
            "file_type": source_file.suffix.lower(),
            "error_type": type(exception).__name__ if exception else "ConversionError",
            "error_message": error_message,
            "copied_to": copied_to,
        }
        if exception:
            entry["traceback"] = traceback.format_exception(exception)

        self._entries.append(entry)
        self._flush()

    def get_entries(self) -> list[dict[str, Any]]:
        """Return all recorded failure entries."""
        return list(self._entries)

    @property
    def count(self) -> int:
        return len(self._entries)

    @property
    def log_path(self) -> Path:
        return self._log_path

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #

    def _load_existing(self) -> list[dict[str, Any]]:
        """Load previously-written entries so we can append."""
        if self._log_path.exists():
            try:
                data = json.loads(self._log_path.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        return []

    def _flush(self) -> None:
        """Write all entries back to disk."""
        self._log_path.write_text(
            json.dumps(self._entries, indent=2, default=str),
            encoding="utf-8",
        )
