"""CLI interface for duwatch."""

import argparse
import sys
from typing import Optional

from duwatch import __version__
from duwatch.database import get_connection
from duwatch.display import (
    format_alert,
    format_diff_report,
    format_history_table,
    format_report_table,
    format_top_table,
)
from duwatch.scanner import scan_directory
from duwatch.utils import normalize_path, parse_size_string


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="duwatch",
        description="Directory size time-series tracker -- record, trend, and alert on disk usage",
    )
    parser.add_argument("--version", action="version", version=f"duwatch {__version__}")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # track
    track_parser = subparsers.add_parser("track", help="Scan and record directory size")
    track_parser.add_argument("path", help="Directory path to scan")
    track_parser.add_argument("--db", default=None, help="Path to SQLite database")

    # history
    history_parser = subparsers.add_parser("history", help="Show size trend with sparkline")
    history_parser.add_argument("path", help="Directory path")
    history_parser.add_argument(
        "--limit", type=int, default=30, help="Number of records (default: 30)"
    )
    history_parser.add_argument("--db", default=None, help="Path to SQLite database")

    # diff
    diff_parser = subparsers.add_parser("diff", help="Compare sizes between two points")
    diff_parser.add_argument("path", help="Directory path")
    diff_parser.add_argument("--days", type=int, default=7, help="Days ago to compare (default: 7)")
    diff_parser.add_argument("--db", default=None, help="Path to SQLite database")

    # report
    report_parser = subparsers.add_parser("report", help="Overview of all tracked directories")
    report_parser.add_argument("--db", default=None, help="Path to SQLite database")

    # top
    top_parser = subparsers.add_parser("top", help="Largest/growing directories")
    top_parser.add_argument("--limit", type=int, default=10, help="Number of entries (default: 10)")
    top_parser.add_argument(
        "--by", choices=["size", "growth"], default="size", help="Sort by (default: size)"
    )
    top_parser.add_argument("--db", default=None, help="Path to SQLite database")

    # alert
    alert_parser = subparsers.add_parser("alert", help="Check thresholds (exit 1 if exceeded)")
    alert_parser.add_argument(
        "--threshold", required=True, help="Size threshold (e.g., 1GB, 500MB)"
    )
    alert_parser.add_argument("--path", default=None, help="Check specific path only")
    alert_parser.add_argument("--db", default=None, help="Path to SQLite database")

    return parser


def cmd_track(args: argparse.Namespace) -> str:
    """Execute the track command."""
    path = normalize_path(args.path)
    result = scan_directory(path)

    conn = get_connection(args.db)
    try:
        from duwatch.database import record_scan

        row_id = record_scan(
            conn, result.path, result.size_bytes, result.file_count, result.dir_count
        )
        return (
            f"Tracked: {result.path}\n"
            f"  Size: {result.size_bytes:,} bytes\n"
            f"  Files: {result.file_count}\n"
            f"  Dirs: {result.dir_count}\n"
            f"  Record ID: {row_id}"
        )
    finally:
        conn.close()


def cmd_history(args: argparse.Namespace) -> str:
    """Execute the history command."""
    from duwatch.database import get_history
    from duwatch.display import format_size

    path = normalize_path(args.path)
    conn = get_connection(args.db)
    try:
        rows = get_history(conn, path, limit=args.limit)
        if not rows:
            return f"No history for {path}. Run 'duwatch track {path}' first."
        output = format_history_table(rows)
        latest = rows[0]
        output += f"\nLatest: {format_size(latest['size_bytes'])}"
        return output
    finally:
        conn.close()


def cmd_diff(args: argparse.Namespace) -> str:
    """Execute the diff command."""
    from duwatch.database import get_latest_scan, get_scan_at

    path = normalize_path(args.path)
    conn = get_connection(args.db)
    try:
        current = get_latest_scan(conn, path)
        if current is None:
            return f"No scans for {path}. Run 'duwatch track {path}' first."

        previous = get_scan_at(conn, path, days_ago=args.days)
        return format_diff_report(current, previous)
    finally:
        conn.close()


def cmd_report(args: argparse.Namespace) -> str:
    """Execute the report command."""
    from duwatch.database import get_all_tracked, get_scan_count, get_tracked_paths

    conn = get_connection(args.db)
    try:
        paths = get_tracked_paths(conn)
        if not paths:
            return "No tracked directories. Run 'duwatch track <path>' to start."

        total_scans = get_scan_count(conn)
        rows = get_all_tracked(conn)
        output = format_report_table(rows)
        output += f"\n\nTracked paths: {len(paths)} | Total scans: {total_scans}"
        return output
    finally:
        conn.close()


def cmd_top(args: argparse.Namespace) -> str:
    """Execute the top command."""
    from duwatch.database import get_top

    conn = get_connection(args.db)
    try:
        rows = get_top(conn, limit=args.limit, by=args.by)
        if not rows:
            return "No tracked directories. Run 'duwatch track <path>' to start."
        return format_top_table(rows, by=args.by)
    finally:
        conn.close()


def cmd_alert(args: argparse.Namespace) -> str:
    """Execute the alert command. Returns alert messages; caller should exit 1 if any."""
    from duwatch.database import get_all_tracked

    threshold = parse_size_string(args.threshold)
    conn = get_connection(args.db)
    try:
        rows = get_all_tracked(conn)
        if not rows:
            return "No tracked directories."

        alerts = []
        for r in rows:
            if args.path and normalize_path(args.path) != r["path"]:
                continue
            if r["size_bytes"] > threshold:
                alerts.append(format_alert(r["path"], r["size_bytes"], threshold))

        if alerts:
            return "\n".join(alerts)
        return "OK: All directories within threshold."
    finally:
        conn.close()


def main(argv: Optional[list[str]] = None) -> int:
    """Main entry point. Returns exit code (0=success, 1=alert triggered)."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    command_map = {
        "track": cmd_track,
        "history": cmd_history,
        "diff": cmd_diff,
        "report": cmd_report,
        "top": cmd_top,
        "alert": cmd_alert,
    }

    handler = command_map.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        output = handler(args)
        print(output)

        if args.command == "alert":
            if "ALERT:" in output:
                return 1
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except NotADirectoryError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
