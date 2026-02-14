"""
File-type scanner (Feature 2).

Recursively walks a directory, identifies every file by extension (and
optionally MIME type), and returns categorised statistics.
"""

from dataclasses import dataclass, field
from pathlib import Path

from config.settings import EXTENSION_CATEGORIES, CATEGORY_OTHER


@dataclass
class FileInfo:
    """Metadata for a single scanned file."""

    path: Path
    extension: str
    size: int  # bytes
    category: str


@dataclass
class ExtensionStats:
    """Aggregate statistics for one file extension."""

    extension: str
    category: str
    count: int = 0
    total_size: int = 0
    examples: list[str] = field(default_factory=list)


@dataclass
class ScanResult:
    """Full result of a directory scan."""

    total_files: int = 0
    total_size: int = 0
    total_extensions: int = 0
    by_extension: dict[str, ExtensionStats] = field(default_factory=dict)
    by_category: dict[str, list[ExtensionStats]] = field(default_factory=dict)
    files: list[FileInfo] = field(default_factory=list)


MAX_EXAMPLES = 5  # How many example file names to store per extension


def scan_directory(directory: Path) -> ScanResult:
    """Scan *directory* recursively and return categorised file statistics.

    Parameters
    ----------
    directory:
        Root directory to scan.

    Returns
    -------
    ScanResult
        Contains per-extension and per-category breakdowns.
    """
    directory = Path(directory).resolve()
    result = ScanResult()

    all_files = sorted(
        f for f in directory.rglob("*")
        if f.is_file() and not any(part.startswith(".") for part in f.parts)
    )

    ext_map: dict[str, ExtensionStats] = {}

    for fpath in all_files:
        ext = fpath.suffix.lower() if fpath.suffix else "(no extension)"
        size = fpath.stat().st_size

        category = EXTENSION_CATEGORIES.get(ext, CATEGORY_OTHER)

        info = FileInfo(path=fpath, extension=ext, size=size, category=category)
        result.files.append(info)
        result.total_files += 1
        result.total_size += size

        # Per-extension aggregation
        if ext not in ext_map:
            ext_map[ext] = ExtensionStats(extension=ext, category=category)
        stats = ext_map[ext]
        stats.count += 1
        stats.total_size += size
        if len(stats.examples) < MAX_EXAMPLES:
            stats.examples.append(fpath.name)

    # Finalise
    result.by_extension = ext_map
    result.total_extensions = len(ext_map)

    # Group by category
    cat_map: dict[str, list[ExtensionStats]] = {}
    for stats in ext_map.values():
        cat_map.setdefault(stats.category, []).append(stats)
    # Sort each category's entries by count descending
    for cat in cat_map:
        cat_map[cat].sort(key=lambda s: s.count, reverse=True)
    result.by_category = cat_map

    return result


def format_size(size_bytes: int) -> str:
    """Human-readable file size."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size_bytes) < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024  # type: ignore[assignment]
    return f"{size_bytes:.1f} PB"
