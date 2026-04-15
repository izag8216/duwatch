"""SQLite database operations for duwatch."""

import sqlite3
from pathlib import Path
from typing import Optional

DEFAULT_DB_PATH = Path.home() / ".duwatch" / "duwatch.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    file_count INTEGER NOT NULL,
    dir_count INTEGER NOT NULL,
    scanned_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_scans_path ON scans(path);
CREATE INDEX IF NOT EXISTS idx_scans_scanned_at ON scans(scanned_at);
"""


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Return a connection to the database, creating it if needed."""
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(SCHEMA)
    return conn


def record_scan(
    conn: sqlite3.Connection,
    path: str,
    size_bytes: int,
    file_count: int,
    dir_count: int,
) -> int:
    """Insert a scan record. Returns the row id."""
    cursor = conn.execute(
        "INSERT INTO scans (path, size_bytes, file_count, dir_count) VALUES (?, ?, ?, ?)",
        (path, size_bytes, file_count, dir_count),
    )
    conn.commit()
    return cursor.lastrowid  # type: ignore[return-value]


def get_history(
    conn: sqlite3.Connection,
    path: str,
    limit: int = 30,
) -> list[sqlite3.Row]:
    """Get recent scan records for a path, newest first."""
    rows = conn.execute(
        "SELECT * FROM scans WHERE path = ? ORDER BY scanned_at DESC LIMIT ?",
        (path, limit),
    ).fetchall()
    return rows


def get_latest_scan(conn: sqlite3.Connection, path: str) -> Optional[sqlite3.Row]:
    """Get the most recent scan for a path."""
    row = conn.execute(
        "SELECT * FROM scans WHERE path = ? ORDER BY scanned_at DESC LIMIT 1",
        (path,),
    ).fetchone()
    return row


def get_scan_at(
    conn: sqlite3.Connection,
    path: str,
    days_ago: int,
) -> Optional[sqlite3.Row]:
    """Get the nearest scan for a path N days ago."""
    row = conn.execute(
        "SELECT * FROM scans WHERE path = ? AND scanned_at <= datetime('now', 'localtime', ?) "
        "ORDER BY scanned_at DESC LIMIT 1",
        (path, f"-{days_ago} days"),
    ).fetchone()
    return row


def get_all_tracked(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Get all tracked paths with their latest scan info."""
    rows = conn.execute(
        "SELECT s1.* FROM scans s1 "
        "INNER JOIN (SELECT path, MAX(id) as max_id FROM scans GROUP BY path) s2 "
        "ON s1.id = s2.max_id "
        "ORDER BY s1.size_bytes DESC"
    ).fetchall()
    return rows


def get_top(
    conn: sqlite3.Connection,
    limit: int = 10,
    by: str = "size",
) -> list[sqlite3.Row]:
    """Get top directories by size or growth."""
    if by == "growth":
        rows = conn.execute(
            "SELECT curr.path, curr.size_bytes as curr_size, "
            "COALESCE(prev.size_bytes, curr.size_bytes) as prev_size, "
            "curr.size_bytes - COALESCE(prev.size_bytes, curr.size_bytes) as growth, "
            "curr.file_count, curr.dir_count, curr.scanned_at "
            "FROM scans curr "
            "INNER JOIN (SELECT path, MAX(id) as max_id FROM scans GROUP BY path) latest "
            "ON curr.id = latest.max_id "
            "LEFT JOIN scans prev ON prev.path = curr.path AND prev.id < curr.id "
            "ORDER BY growth DESC LIMIT ?",
            (limit,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT s1.* FROM scans s1 "
            "INNER JOIN (SELECT path, MAX(id) as max_id FROM scans GROUP BY path) s2 "
            "ON s1.id = s2.max_id "
            "ORDER BY s1.size_bytes DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return rows


def get_scan_count(conn: sqlite3.Connection, path: Optional[str] = None) -> int:
    """Count total scans, optionally filtered by path."""
    if path:
        row = conn.execute("SELECT COUNT(*) as cnt FROM scans WHERE path = ?", (path,)).fetchone()
    else:
        row = conn.execute("SELECT COUNT(*) as cnt FROM scans").fetchone()
    return row["cnt"] if row else 0


def get_tracked_paths(conn: sqlite3.Connection) -> list[str]:
    """Get all unique tracked paths."""
    rows = conn.execute("SELECT DISTINCT path FROM scans ORDER BY path").fetchall()
    return [r["path"] for r in rows]
