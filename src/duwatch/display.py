"""Display formatting for duwatch output."""

import sqlite3
from typing import Optional

# Unicode block characters for sparklines (8 levels)
SPARKLINE_CHARS = "\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588"


def sparkline(values: list[float]) -> str:
    """Render a list of numeric values as Unicode sparkline characters.

    Maps values to 8 levels using block characters U+2581-U+2588.
    Empty list returns empty string. Single value returns mid-level char.
    """
    if not values:
        return ""

    min_val = min(values)
    max_val = max(values)
    val_range = max_val - min_val

    if val_range == 0:
        return SPARKLINE_CHARS[3] * len(values)

    result = []
    for v in values:
        normalized = (v - min_val) / val_range
        index = min(int(normalized * 8), 7)
        result.append(SPARKLINE_CHARS[index])

    return "".join(result)


def format_size(size_bytes: int) -> str:
    """Format bytes into human-readable size string."""
    if size_bytes < 0:
        return f"-{_format_positive(-size_bytes)}"

    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(size_bytes)

    for unit in units:
        if abs(size) < 1024.0 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024.0

    return f"{size:.1f} PB"


def _format_positive(size_bytes: int) -> str:
    """Format positive bytes into human-readable size."""
    return format_size(size_bytes).lstrip("-")


def format_table(headers: list[str], rows: list[list[str]], min_col_width: int = 10) -> str:
    """Format a simple text table with aligned columns."""
    if not rows:
        return ""

    col_count = len(headers)
    col_widths = [max(min_col_width, len(h)) for h in headers]

    for row in rows:
        for i, cell in enumerate(row):
            if i < col_count:
                col_widths[i] = max(col_widths[i], len(cell))

    header_line = "  ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    separator = "  ".join("-" * col_widths[i] for i in range(col_count))
    data_lines = []
    for row in rows:
        padded = []
        for i in range(col_count):
            cell = row[i] if i < len(row) else ""
            padded.append(cell.ljust(col_widths[i]))
        data_lines.append("  ".join(padded))

    return "\n".join([header_line, separator] + data_lines)


def format_history_table(rows: list[sqlite3.Row]) -> str:
    """Format scan history rows as a table with sparkline."""
    if not rows:
        return "No scan history found."

    values = [r["size_bytes"] for r in reversed(rows)]
    spark = sparkline(values)

    headers = ["Date", "Size", "Files", "Dirs"]
    table_rows = []
    for r in rows:
        table_rows.append(
            [
                r["scanned_at"][:19],
                format_size(r["size_bytes"]),
                str(r["file_count"]),
                str(r["dir_count"]),
            ]
        )

    table = format_table(headers, table_rows)
    return f"{table}\n\nTrend: {spark}"


def format_diff_report(current: sqlite3.Row, previous: Optional[sqlite3.Row]) -> str:
    """Format a diff comparison between two scans."""
    lines = [f"Path: {current['path']}"]
    lines.append(f"Current: {format_size(current['size_bytes'])} ({current['scanned_at'][:19]})")

    if previous is None:
        lines.append("Previous: No previous scan found")
        lines.append("Diff: N/A (first scan)")
    else:
        diff = current["size_bytes"] - previous["size_bytes"]
        sign = "+" if diff >= 0 else ""
        prev_size = format_size(previous["size_bytes"])
        prev_date = previous["scanned_at"][:19]
        lines.append(f"Previous: {prev_size} ({prev_date})")
        lines.append(f"Diff: {sign}{format_size(diff)} ({sign}{diff:,} bytes)")
        if previous["size_bytes"] > 0:
            pct = (diff / previous["size_bytes"]) * 100
            lines.append(f"Change: {sign}{pct:.1f}%")

    return "\n".join(lines)


def format_report_table(rows: list[sqlite3.Row]) -> str:
    """Format a report of all tracked directories."""
    if not rows:
        return "No tracked directories."

    headers = ["Path", "Size", "Files", "Dirs", "Last Scanned"]
    table_rows = []
    for r in rows:
        table_rows.append(
            [
                r["path"],
                format_size(r["size_bytes"]),
                str(r["file_count"]),
                str(r["dir_count"]),
                r["scanned_at"][:19],
            ]
        )

    return format_table(headers, table_rows)


def format_top_table(rows: list[sqlite3.Row], by: str = "size") -> str:
    """Format top directories table."""
    if not rows:
        return "No tracked directories."

    if by == "growth":
        headers = ["Path", "Current", "Growth", "Last Scanned"]
        table_rows = []
        for r in rows:
            keys = r.keys()
            size = r["curr_size"] if "curr_size" in keys else r["size_bytes"]
            growth = r["growth"] if "growth" in keys else 0
            scanned = r["scanned_at"][:19] if "scanned_at" in keys else ""
            sign = "+" if growth >= 0 else ""
            table_rows.append(
                [
                    r["path"],
                    format_size(size),
                    f"{sign}{format_size(growth)}",
                    scanned,
                ]
            )
    else:
        headers = ["Path", "Size", "Files", "Dirs", "Last Scanned"]
        table_rows = []
        for r in rows:
            table_rows.append(
                [
                    r["path"],
                    format_size(r["size_bytes"]),
                    str(r["file_count"]),
                    str(r["dir_count"]),
                    r["scanned_at"][:19],
                ]
            )

    return format_table(headers, table_rows)


def format_alert(path: str, size_bytes: int, threshold: int) -> str:
    """Format an alert message."""
    return (
        f"ALERT: {path} is {format_size(size_bytes)}, exceeds threshold of {format_size(threshold)}"
    )
