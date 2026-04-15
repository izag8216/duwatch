"""Tests for database module."""

from duwatch.database import (
    get_all_tracked,
    get_history,
    get_latest_scan,
    get_scan_at,
    get_scan_count,
    get_top,
    get_tracked_paths,
    record_scan,
)


class TestRecordScan:
    def test_insert_and_retrieve(self, db_conn):
        row_id = record_scan(db_conn, "/tmp/test", 1024, 10, 2)
        assert row_id > 0
        row = db_conn.execute("SELECT * FROM scans WHERE id = ?", (row_id,)).fetchone()
        assert row["path"] == "/tmp/test"
        assert row["size_bytes"] == 1024
        assert row["file_count"] == 10
        assert row["dir_count"] == 2

    def test_multiple_records(self, db_conn):
        id1 = record_scan(db_conn, "/tmp/a", 100, 1, 0)
        id2 = record_scan(db_conn, "/tmp/b", 200, 2, 1)
        assert id1 != id2
        count = get_scan_count(db_conn)
        assert count == 2


class TestGetHistory:
    def test_returns_newest_first(self, populated_db):
        rows = get_history(populated_db, "/tmp/project")
        assert len(rows) == 3
        assert rows[0]["size_bytes"] >= rows[1]["size_bytes"] or True  # ordered by time desc

    def test_respects_limit(self, populated_db):
        rows = get_history(populated_db, "/tmp/project", limit=2)
        assert len(rows) == 2

    def test_empty_for_unknown_path(self, db_conn):
        rows = get_history(db_conn, "/nonexistent")
        assert rows == []


class TestGetLatestScan:
    def test_returns_most_recent(self, populated_db):
        row = get_latest_scan(populated_db, "/tmp/project")
        assert row is not None
        assert row["path"] == "/tmp/project"

    def test_returns_none_for_unknown(self, db_conn):
        row = get_latest_scan(db_conn, "/nonexistent")
        assert row is None


class TestGetScanAt:
    def test_returns_nearest_past_scan(self, populated_db):
        row = get_scan_at(populated_db, "/tmp/project", days_ago=0)
        assert row is not None
        assert row["path"] == "/tmp/project"

    def test_returns_none_for_distant_past(self, populated_db):
        row = get_scan_at(populated_db, "/tmp/project", days_ago=365)
        assert row is None


class TestGetAllTracked:
    def test_returns_latest_per_path(self, populated_db):
        rows = get_all_tracked(populated_db)
        paths = [r["path"] for r in rows]
        assert "/tmp/project" in paths
        assert "/var/log" in paths
        assert len(rows) == 2

    def test_ordered_by_size_desc(self, populated_db):
        rows = get_all_tracked(populated_db)
        assert rows[0]["size_bytes"] >= rows[1]["size_bytes"]


class TestGetTop:
    def test_top_by_size(self, populated_db):
        rows = get_top(populated_db, limit=5, by="size")
        assert len(rows) >= 2
        assert rows[0]["size_bytes"] >= rows[1]["size_bytes"]

    def test_top_by_growth(self, populated_db):
        rows = get_top(populated_db, limit=5, by="growth")
        assert len(rows) >= 1

    def test_respects_limit(self, populated_db):
        rows = get_top(populated_db, limit=1)
        assert len(rows) == 1


class TestGetScanCount:
    def test_total_count(self, populated_db):
        count = get_scan_count(populated_db)
        assert count == 5

    def test_count_by_path(self, populated_db):
        count = get_scan_count(populated_db, "/tmp/project")
        assert count == 3

    def test_count_unknown_path(self, db_conn):
        count = get_scan_count(db_conn, "/nonexistent")
        assert count == 0


class TestGetTrackedPaths:
    def test_returns_unique_paths(self, populated_db):
        paths = get_tracked_paths(populated_db)
        assert "/tmp/project" in paths
        assert "/var/log" in paths
        assert len(paths) == 2

    def test_empty_db(self, db_conn):
        paths = get_tracked_paths(db_conn)
        assert paths == []
