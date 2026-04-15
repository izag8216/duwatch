# PRD: duwatch -- Directory Size Time-Series Tracker

## Problem

`du` gives a snapshot of disk usage. No existing tool tracks how directory sizes change over time. "Why is my disk full?" and "What grew?" have no good local answer.

Existing alternatives (ncdu, dust, dua-cli, duc, diskus) are all snapshot-only.

## Solution

A CLI that records directory sizes to a local SQLite database and shows historical trends with ASCII sparklines. Zero external dependencies. Pure Python 3.9+.

## Architecture

```
Scanner -> Database -> Display -> CLI
```

- **Scanner**: Walk directory tree, count files/dirs, sum sizes. Skip hidden dirs (.git, .venv, node_modules, __pycache__).
- **Database**: SQLite single-table (`scans`). Store path, size_bytes, file_count, dir_count, scanned_at.
- **Display**: Unicode sparklines (U+2581-U+2588), human-readable sizes, formatted tables.
- **CLI**: argparse with 6 subcommands.

## Commands (6)

| Command | Description |
|---------|-------------|
| `track <path>` | Scan directory and record to database |
| `history <path>` | Show size trend with ASCII sparkline |
| `diff <path> --days N` | Compare current vs N days ago |
| `report` | Overview of all tracked directories |
| `top` | Largest/growing directories ranked |
| `alert --threshold SIZE` | Exit 1 if any tracked dir exceeds threshold |

## Database Schema

```sql
CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    file_count INTEGER NOT NULL,
    dir_count INTEGER NOT NULL,
    scanned_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_scans_path ON scans(path);
CREATE INDEX IF NOT EXISTS idx_scans_scanned_at ON scans(scanned_at);
```

## Milestones

- **M1**: Scaffold + Database (pyproject.toml, database.py, tests)
- **M2**: Scanner Module (scanner.py, tests)
- **M3**: Display + Utils (display.py, utils.py, tests)
- **M4**: CLI Integration (cli.py, __main__.py, tests)
- **M5**: Coverage + Edge Cases (80%+ coverage, integration test)
- **M6**: Docs + CI + README i18n

## Testing

- pytest, 80%+ coverage target
- Unit tests per module
- Integration test: track -> modify -> track -> history -> diff -> report -> top -> alert

## Out of Scope

- Real-time watching (inotify/fsevents)
- GUI / TUI
- Network tracking (NFS, Samba)
- Duplicate file detection
- File-level granularity (directory-level only)
