"""Tests for CLI module."""

import tempfile
from pathlib import Path

import pytest

from duwatch.cli import (
    cmd_alert,
    cmd_diff,
    cmd_history,
    cmd_report,
    cmd_top,
    cmd_track,
    create_parser,
    main,
)
from duwatch.database import record_scan
from duwatch.utils import normalize_path


@pytest.fixture
def cli_db():
    """Temporary database for CLI tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = str(Path(tmpdir) / "test.db")
        yield db_path


@pytest.fixture
def populated_cli_db(cli_db):
    """CLI db with sample data."""
    from duwatch.database import get_connection

    conn = get_connection(cli_db)
    record_scan(conn, normalize_path("/tmp/project"), 2048000, 75, 8)
    record_scan(conn, normalize_path("/tmp/project"), 1536000, 60, 6)
    record_scan(conn, normalize_path("/var/log"), 768000, 35, 3)
    conn.close()
    return cli_db


class TestCreateParser:
    def test_version_flag(self):
        parser = create_parser()
        with pytest.raises(SystemExit) as exc_info:
            parser.parse_args(["--version"])
        assert exc_info.value.code == 0

    def test_track_command(self):
        parser = create_parser()
        args = parser.parse_args(["track", "/tmp"])
        assert args.command == "track"
        assert args.path == "/tmp"

    def test_history_with_limit(self):
        parser = create_parser()
        args = parser.parse_args(["history", "/tmp", "--limit", "10"])
        assert args.command == "history"
        assert args.limit == 10

    def test_diff_with_days(self):
        parser = create_parser()
        args = parser.parse_args(["diff", "/tmp", "--days", "14"])
        assert args.command == "diff"
        assert args.days == 14

    def test_top_by_growth(self):
        parser = create_parser()
        args = parser.parse_args(["top", "--by", "growth"])
        assert args.command == "top"
        assert args.by == "growth"

    def test_alert_with_threshold(self):
        parser = create_parser()
        args = parser.parse_args(["alert", "--threshold", "1GB"])
        assert args.command == "alert"
        assert args.threshold == "1GB"


class TestCmdTrack:
    def test_track_real_directory(self, cli_db):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "test.txt").write_text("hello")
            args = create_parser().parse_args(["track", tmpdir, "--db", cli_db])
            output = cmd_track(args)
            assert "Tracked:" in output
            assert "Files:" in output

    def test_track_nonexistent(self, cli_db):
        args = create_parser().parse_args(["track", "/nonexistent/path/xyz", "--db", cli_db])
        with pytest.raises(FileNotFoundError):
            cmd_track(args)


class TestCmdHistory:
    def test_with_data(self, populated_cli_db):
        args = create_parser().parse_args(["history", "/tmp/project", "--db", populated_cli_db])
        output = cmd_history(args)
        assert "Trend:" in output

    def test_no_data(self, cli_db):
        args = create_parser().parse_args(["history", "/nonexistent", "--db", cli_db])
        output = cmd_history(args)
        assert "No history" in output


class TestCmdDiff:
    def test_with_data(self, populated_cli_db):
        args = create_parser().parse_args(
            ["diff", "/tmp/project", "--days", "0", "--db", populated_cli_db]
        )
        output = cmd_diff(args)
        assert "Current:" in output

    def test_no_scans(self, cli_db):
        args = create_parser().parse_args(["diff", "/nonexistent", "--db", cli_db])
        output = cmd_diff(args)
        assert "No scans" in output


class TestCmdReport:
    def test_with_data(self, populated_cli_db):
        args = create_parser().parse_args(["report", "--db", populated_cli_db])
        output = cmd_report(args)
        assert "project" in output
        assert "Tracked paths:" in output

    def test_empty(self, cli_db):
        args = create_parser().parse_args(["report", "--db", cli_db])
        output = cmd_report(args)
        assert "No tracked" in output


class TestCmdTop:
    def test_by_size(self, populated_cli_db):
        args = create_parser().parse_args(["top", "--by", "size", "--db", populated_cli_db])
        output = cmd_top(args)
        assert "project" in output

    def test_by_growth(self, populated_cli_db):
        args = create_parser().parse_args(["top", "--by", "growth", "--db", populated_cli_db])
        output = cmd_top(args)
        assert len(output) > 0

    def test_empty(self, cli_db):
        args = create_parser().parse_args(["top", "--db", cli_db])
        output = cmd_top(args)
        assert "No tracked" in output


class TestCmdAlert:
    def test_alert_triggered(self, populated_cli_db):
        args = create_parser().parse_args(["alert", "--threshold", "1MB", "--db", populated_cli_db])
        output = cmd_alert(args)
        assert "ALERT:" in output

    def test_all_ok(self, populated_cli_db):
        args = create_parser().parse_args(
            ["alert", "--threshold", "10GB", "--db", populated_cli_db]
        )
        output = cmd_alert(args)
        assert "OK:" in output

    def test_specific_path(self, populated_cli_db):
        args = create_parser().parse_args(
            ["alert", "--threshold", "500KB", "--path", "/var/log", "--db", populated_cli_db]
        )
        output = cmd_alert(args)
        assert "ALERT:" in output


class TestMain:
    def test_no_command_shows_help(self, capsys):
        exit_code = main([])
        assert exit_code == 0

    def test_track_and_alert_flow(self, cli_db):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "big.dat").write_text("x" * 2048)

            exit_code = main(["track", tmpdir, "--db", cli_db])
            assert exit_code == 0

            exit_code = main(["alert", "--threshold", "1KB", "--db", cli_db])
            assert exit_code == 1

            exit_code = main(["alert", "--threshold", "1GB", "--db", cli_db])
            assert exit_code == 0
