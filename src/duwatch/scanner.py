"""Directory scanner for duwatch."""

import os
from dataclasses import dataclass
from pathlib import Path

# Directories to skip during scanning
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}


@dataclass
class ScanResult:
    """Result of scanning a directory."""

    path: str
    size_bytes: int
    file_count: int
    dir_count: int

    def to_dict(self) -> dict:
        return {
            "path": self.path,
            "size_bytes": self.size_bytes,
            "file_count": self.file_count,
            "dir_count": self.dir_count,
        }


def scan_directory(path: str, skip_dirs: frozenset = frozenset(SKIP_DIRS)) -> ScanResult:
    """Scan a directory and return size, file count, and dir count.

    Skips hidden directories and common large/irrelevant directories.
    Handles PermissionError gracefully by skipping inaccessible entries.
    """
    root = Path(path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"Directory not found: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory: {root}")

    total_size = 0
    file_count = 0
    dir_count = 0

    for dirpath, dirnames, filenames in os.walk(root, onerror=_walk_error_handler):
        # Filter out skipped directories in-place to prevent os.walk from descending
        dirnames[:] = [d for d in dirnames if d not in skip_dirs and not d.startswith(".")]

        dir_count += len(dirnames)

        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                total_size += os.path.getsize(filepath)
                file_count += 1
            except (OSError, PermissionError):
                continue

    return ScanResult(
        path=str(root),
        size_bytes=total_size,
        file_count=file_count,
        dir_count=dir_count,
    )


def _walk_error_handler(error: OSError) -> None:
    """Silently skip permission errors during os.walk."""
    pass
