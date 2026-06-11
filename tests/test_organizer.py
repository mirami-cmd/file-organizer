"""Tests for file-organizer."""

import pytest
from pathlib import Path
import tempfile
import shutil

from file_organizer.organizer import FileOrganizer
from file_organizer.rules import DEFAULT_RULES


@pytest.fixture
def temp_dir():
    d = Path(tempfile.mkdtemp())
    yield d
    shutil.rmtree(d)


def test_scan_finds_files(temp_dir: Path):
    (temp_dir / "test.txt").touch()
    (temp_dir / "test.jpg").touch()
    org = FileOrganizer()
    files = org.scan(temp_dir)
    assert len(files) == 2


def plan_returns_pairs(temp_dir: Path):
    (temp_dir / "photo.jpg").touch()
    org = FileOrganizer()
    files = org.scan(temp_dir)
    plan = org.plan(files)
    assert len(plan) == 1
    assert "images" in str(plan[0][1])


def test_format_size():
    assert FileOrganizer.format_size(0) == "0.0 B"
    assert FileOrganizer.format_size(1024) == "1.0 KB"
    assert FileOrganizer.format_size(1048576) == "1.0 MB"


def test_resolve_conflict(temp_dir: Path):
    f1 = temp_dir / "file.txt"
    f1.touch()
    org = FileOrganizer()
    resolved = org._resolve_conflict(f1)
    assert resolved.name == "file_1.txt"