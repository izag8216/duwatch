"""Shared test fixtures for duwatch."""

import sqlite3
import tempfile
from pathlib import Path

import pytest

from duwatch.database import SCHEMA


@pytest.fixture
def db_conn():
    """In-memory SQLite connection with schema initialized."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    yield conn
    conn.close()


@pytest.fixture
def temp_dir_with_files():
    """Temporary directory with known file structure for scanner tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)

        (root / "file1.txt").write_text("hello")
        (root / "file2.txt").write_text("world! this is longer")

        subdir = root / "subdir"
        subdir.mkdir()
        (subdir / "nested.txt").write_text("nested content here")

        yield root


@pytest.fixture
def populated_db(db_conn):
    """Database with sample scan data."""
    from duwatch.database import record_scan

    record_scan(db_conn, "/tmp/project", 1024000, 50, 5)
    record_scan(db_conn, "/tmp/project", 2048000, 75, 8)
    record_scan(db_conn, "/tmp/project", 1536000, 60, 6)
    record_scan(db_conn, "/var/log", 512000, 30, 3)
    record_scan(db_conn, "/var/log", 768000, 35, 3)
    return db_conn
