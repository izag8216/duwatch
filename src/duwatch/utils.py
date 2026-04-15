"""Utility functions for duwatch."""

import re
from pathlib import Path


def parse_size_string(size_str: str) -> int:
    """Parse a human-readable size string into bytes.

    Supports: B, KB, MB, GB, TB (case-insensitive).
    Examples: '1GB', '500MB', '1024', '2.5TB'
    """
    size_str = size_str.strip().upper()

    match = re.match(r"^([\d.]+)\s*(B|KB|MB|GB|TB|PB)?$", size_str)
    if not match:
        raise ValueError(f"Invalid size string: {size_str!r}")

    value = float(match.group(1))
    unit = match.group(2) or "B"

    multipliers = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4, "PB": 1024**5}
    return int(value * multipliers[unit])


def parse_time_period(period: str) -> int:
    """Parse a time period string into days.

    Supports: N (bare number = days), Nd (days), Nw (weeks), Nm (months).
    Returns the number of days as an integer.
    """
    period = period.strip().lower()

    match = re.match(r"^(\d+)\s*(d|w|m)?$", period)
    if not match:
        raise ValueError(f"Invalid time period: {period!r}")

    value = int(match.group(1))
    unit = match.group(2) or "d"

    multipliers = {"d": 1, "w": 7, "m": 30}
    return value * multipliers[unit]


def normalize_path(path: str) -> str:
    """Normalize a filesystem path (resolve symlinks, remove trailing slash)."""
    return str(Path(path).resolve())
