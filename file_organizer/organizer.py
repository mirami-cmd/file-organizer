"""Core file organization logic."""

import shutil
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import time

from .rules import DEFAULT_RULES


class FileOrganizer:
    """Organizes files based on rules."""

    def __init__(self, rules: dict[str, list[str]] | None = None, organize_by_date: bool = False):
        self.rules = rules or DEFAULT_RULES
        self.organize_by_date = organize_by_date
        self._ext_map: dict[str, str] = {}
        for category, extensions in self.rules.items():
            for ext in extensions:
                self._ext_map[ext.lower()] = category

    def scan(self, path: Path, recursive: bool = False) -> list[Path]:
        """Scan directory for files."""
        if recursive:
            return [f for f in path.rglob("*") if f.is_file()]
        return [f for f in path.iterdir() if f.is_file()]

    def plan(self, files: list[Path]) -> list[tuple[Path, Path]]:
        """Generate (source, destination) pairs."""
        result = []
        for src in files:
            dst = self._get_destination(src)
            if dst and dst != src:
                result.append((src, dst))
        return result

    def move(self, src: Path, dst: Path) -> None:
        """Move a file, handling conflicts."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst = self._resolve_conflict(dst)
        shutil.move(str(src), str(dst))

    def _get_destination(self, src: Path) -> Path | None:
        parent = src.parent
        ext = src.suffix.lower()
        category = self._ext_map.get(ext, "other")

        if self.organize_by_date:
            mtime = src.stat().st_mtime
            dt = datetime.fromtimestamp(mtime)
            folder_name = f"{dt.year}/{dt.month:02d}"
        else:
            folder_name = category

        return parent / folder_name / src.name

    def _resolve_conflict(self, path: Path) -> Path:
        if not path.exists():
            return path
        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        counter = 1
        while True:
            new_path = parent / f"{stem}_{counter}{suffix}"
            if not new_path.exists():
                return new_path
            counter += 1

    def get_stats(self, files: list[Path]) -> dict[str, dict]:
        """Get file statistics by category."""
        stats: dict[str, dict] = defaultdict(lambda: {"count": 0, "size": 0})
        for f in files:
            ext = f.suffix.lower()
            category = self._ext_map.get(ext, "other")
            stats[category]["count"] += 1
            try:
                stats[category]["size"] += f.stat().st_size
            except OSError:
                pass
        return dict(stats)

    @staticmethod
    def format_size(size: int) -> str:
        """Format bytes to human readable size."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"