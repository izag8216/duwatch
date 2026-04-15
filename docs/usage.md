# duwatch Usage Guide

Complete guide to all duwatch commands and options.

## Commands

### track

Scan a directory and record its size to the database.

```bash
duwatch track <path> [--db PATH]
```

**Arguments:**
- `path` - Directory path to scan (required)

**Options:**
- `--db PATH` - Path to SQLite database (default: `~/duwatch.db`)

**Examples:**

```bash
# Track current directory
duwatch track .

# Track specific directory
duwatch track ~/projects

# Track with custom database location
duwatch track /var/log --db /tmp/duwatch.db
```

**Output:**

```
Tracked: /Users/john/projects
  Size: 3,145,728,000 bytes
  Files: 42,150
  Dirs: 3,200
  Record ID: 1
```

**What it does:**
- Walks the entire directory tree
- Counts files and directories
- Sums up file sizes
- Skips hidden directories (.git, .venv, node_modules, etc.)
- Records timestamp, path, size, file count, directory count to database

---

### history

Display size trends over time with ASCII sparklines.

```bash
duwatch history <path> [--limit N] [--db PATH]
```

**Arguments:**
- `path` - Directory path to show history for (required)

**Options:**
- `--limit N` - Number of records to display (default: 30)
- `--db PATH` - Path to SQLite database

**Examples:**

```bash
# Show last 30 records
duwatch history ~/projects

# Show last 7 days
duwatch history ~/projects --limit 7

# Show last 100 records
duwatch history ~/projects --limit 100
```

**Output:**

```
Path: /Users/john/projects
Records: 30 (2026-04-08 to 2026-04-15)

 2026-04-08 | 2.1 GB |
 2026-04-09 | 2.1 GB |
 2026-04-10 | 2.2 GB |
 2026-04-11 | 2.4 GB | |
 2026-04-12 | 2.5 GB | |
 2026-04-13 | 2.7 GB | | |
 2026-04-14 | 2.8 GB | | | |
 2026-04-15 | 3.1 GB | | | | |

Latest: 3.1 GB
```

**What it does:**
- Retrieves last N scan records for the path
- Normalizes sizes to 8-block sparkline scale
- Displays date, size, and sparkline bar for each record
- Shows latest size at bottom

---

### diff

Compare directory size between two points in time.

```bash
duwatch diff <path> [--days N] [--db PATH]
```

**Arguments:**
- `path` - Directory path to compare (required)

**Options:**
- `--days N` - Days ago to compare (default: 7)
- `--db PATH` - Path to SQLite database

**Examples:**

```bash
# Compare with 7 days ago
duwatch diff ~/projects

# Compare with yesterday
duwatch diff ~/projects --days 1

# Compare with 30 days ago
duwatch diff ~/projects --days 30
```

**Output:**

```
Comparison: /Users/john/projects
Current: 3.1 GB (2026-04-15 10:30)
Previous: 2.1 GB (2026-04-08 10:30)
Change: +1.0 GB (+47%)
```

**What it does:**
- Gets the most recent scan for the path
- Gets the scan from N days ago
- Calculates size difference and percentage change
- Displays comparison in human-readable format

---

### report

Overview of all tracked directories.

```bash
duwatch report [--db PATH]
```

**Options:**
- `--db PATH` - Path to SQLite database

**Examples:**

```bash
# Show all tracked directories
duwatch report
```

**Output:**

```
/path/to/dir1        3.1 GB    42,150 files    3,200 dirs    2026-04-15 10:30
/path/to/dir2        1.2 GB    15,300 files    1,100 dirs    2026-04-15 09:15
/path/to/dir3        800 MB    8,500 files     900 dirs      2026-04-14 23:45

Tracked paths: 3 | Total scans: 45
```

**What it does:**
- Lists all unique paths in database
- Shows latest scan data for each path
- Displays summary statistics

---

### top

Rank directories by size or growth rate.

```bash
duwatch top [--limit N] [--by size|growth] [--db PATH]
```

**Options:**
- `--limit N` - Number of entries to show (default: 10)
- `--by size` - Sort by current size (default)
- `--by growth` - Sort by growth rate (percentage change)
- `--db PATH` - Path to SQLite database

**Examples:**

```bash
# Show 10 largest directories
duwatch top

# Show 20 largest directories
duwatch top --limit 20

# Show fastest growing directories
duwatch top --by growth

# Show top 5 by growth
duwatch top --limit 5 --by growth
```

**Output (by size):**

```
Rank  Path                         Size        Files      Dirs       Latest Scan
1     /path/to/large              10.2 GB     150,000    12,000     2026-04-15 10:30
2     /path/to/medium             5.1 GB      75,000     6,000      2026-04-15 09:15
3     /path/to/small              2.8 GB      40,000     3,200      2026-04-14 23:45
```

**Output (by growth):**

```
Rank  Path                         Current     Previous   Change     Latest Scan
1     /path/to/growing            5.1 GB      2.0 GB     +155%      2026-04-15 10:30
2     /path/to/expanding          3.1 GB      2.5 GB     +24%       2026-04-15 09:15
3     /path/to/stable             10.2 GB     9.8 GB     +4%        2026-04-14 23:45
```

**What it does:**
- Queries latest and previous scans for all paths
- Calculates growth rates
- Sorts by specified metric
- Displays ranked list

---

### alert

Check if any tracked directory exceeds a size threshold.

```bash
duwatch alert --threshold SIZE [--path PATH] [--db PATH]
```

**Options:**
- `--threshold SIZE` - Size threshold (required, e.g., 1GB, 500MB, 2TB)
- `--path PATH` - Check specific path only (optional)
- `--db PATH` - Path to SQLite database

**Examples:**

```bash
# Check all directories against 10GB threshold
duwatch alert --threshold 10GB

# Check all directories against 500MB threshold
duwatch alert --threshold 500MB

# Check specific path against 1TB threshold
duwatch alert --threshold 1TB --path ~/projects

# Use in cron with email alert on failure
duwatch alert --threshold 5GB || echo "Disk alert!" | mail -s "duwatch" admin@example.com
```

**Output (success):**

```
OK: All directories within threshold.
Exit code: 0
```

**Output (threshold exceeded):**

```
ALERT: /Users/john/projects (6.2 GB > 5.0 GB threshold)
ALERT: /Users/john/downloads (12.1 GB > 5.0 GB threshold)
Exit code: 1
```

**What it does:**
- Compares all tracked directories (or specific path) against threshold
- Exits with code 0 if all within threshold
- Exits with code 1 if any directory exceeds threshold
- Lists all exceeding directories

**Exit codes:**
- `0` - All directories within threshold
- `1` - One or more directories exceeded threshold

## Size Format

All size values accept these suffixes:
- `KB` - Kilobytes (1024 bytes)
- `MB` - Megabytes (1024 KB)
- `GB` - Gigabytes (1024 MB)
- `TB` - Terabytes (1024 GB)

Examples:
- `500MB`
- `1GB`
- `2TB`
- `1500KB`

## Database

Default location: `~/duwatch.db`

You can specify a custom database location with the `--db` option for any command:

```bash
duwatch track ~/projects --db /custom/path/duwatch.db
duwatch history ~/projects --db /custom/path/duwatch.db
```

All commands using the same `--db` path will share the same database.

## Tips

### Automated tracking

Use cron to track directories automatically:

```bash
# Edit crontab
crontab -e

# Add daily tracking at 9 AM
0 9 * * * /usr/local/bin/duwatch track ~/projects

# Add weekly tracking at 10 AM on Monday
0 10 * * 1 /usr/local/bin/duwatch track ~/downloads
```

### Alert automation

Combine alert with email or notifications:

```bash
# Daily alert check with email
0 11 * * * /usr/local/bin/duwatch alert --threshold 10GB || echo "Disk alert!" | mail -s "duwatch alert" admin@example.com

# Hourly check for critical threshold
0 * * * * /usr/local/bin/duwatch alert --threshold 20GB || notify-send "Disk space critical"
```

### Track multiple directories

Create a script to track multiple directories:

```bash
#!/bin/bash
# track-all.sh

duwatch track ~/projects
duwatch track ~/downloads
duwatch track ~/documents
duwatch track ~/videos

echo "All directories tracked."
```

Run it with cron:

```bash
0 9 * * * /path/to/track-all.sh
```
