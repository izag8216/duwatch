# Changelog

All notable changes to duwatch will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-04-15

### Added
- Initial release of duwatch
- `track` command - Scan and record directory sizes to SQLite
- `history` command - Display size trends with ASCII sparklines
- `diff` command - Compare current vs past snapshots
- `report` command - Overview of all tracked directories
- `top` command - Rank directories by size or growth rate
- `alert` command - Check thresholds and exit 1 if exceeded
- Automatic skipping of hidden directories (.git, .venv, node_modules, etc.)
- Human-readable size formatting (KB, MB, GB, TB)
- Unicode sparkline rendering (U+2581-U+2588 block characters)
- Database with indexed scans table
- 80%+ test coverage
- Python 3.9+ support with zero external dependencies
