# duwatch

```
  ____  _   _  ____   ___  ____   ___   __   ____
 |  _ \| \ | |/ ___| |_ _|/ ___| / _ \  \ \ / /_ |
 | |_) |  \| | |  _   | || |  _ | | | |  \ V / | |
 |  __/| |\  | |_| |  | || |_| || |_| |   | |  | |
 |_|   |_| \_|\____| |___|\____| \___/    |_|  |_|
```

目录大小时间序列追踪器 -- 记录、趋势和警报磁盘使用情况。

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-passing-green.svg)](https://github.com/izag8216/duwatch/actions)
[![Coverage](https://img.shields.io/badge/coverage-80%25-brightgreen.svg)](https://github.com/izag8216/duwatch/actions)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Ruff](https://img.shields.io/badge/linted%20with-ruff-ffmpeg5500.svg)](https://github.com/astral-sh/ruff)

[English](./README.md) | [Japanese](./README.ja.md) | **中文**

## 概述

duwatch 将目录大小记录到本地 SQLite 数据库，并使用 ASCII 火花图显示历史趋势。追踪随时间增长的内容，在超过阈值时获得警报，并了解磁盘空间去向。

零外部依赖。纯 Python 3.9+。

### 演示输出

```bash
$ duwatch history ~/projects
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

Latest: 3.1 GB (+47% from 7 days ago)
```

## 功能

| 命令 | 描述 |
|---------|-------------|
| `duwatch track <path>` | 扫描目录并记录到数据库 |
| `duwatch history <path>` | 显示 ASCII 火花图的大小趋势 |
| `duwatch diff <path> --days N` | 比较当前与 N 天前 |
| `duwatch report` | 所有追踪目录的概览 |
| `duwatch top --by size|growth` | 最大或增长最快的目录 |
| `duwatch alert --threshold SIZE` | 任何追踪目录超过阈值时退出 1 |

## 安装

### pip

```bash
pip install duwatch
```

### pipx（推荐用于隔离）

```bash
pipx install duwatch
```

### 从源码安装

```bash
git clone https://github.com/izag8216/duwatch.git
cd duwatch
pip install -e .
```

## 快速开始

### 追踪目录

```bash
duwatch track ~/projects
# 输出:
# Tracked: /Users/john/projects
#   Size: 3,145,728,000 bytes
#   Files: 42,150
#   Dirs: 3,200
#   Record ID: 1
```

### 使用火花图查看历史

```bash
duwatch history ~/projects --limit 30
```

### 与过去快照比较

```bash
duwatch diff ~/projects --days 7
# 输出:
# Comparison: /Users/john/projects
# Current: 3.1 GB (2026-04-15 10:30)
# Previous: 2.1 GB (2026-04-08 10:30)
# Change: +1.0 GB (+47%)
```

### 阈值警报

```bash
duwatch alert --threshold 5GB
# 输出:
# OK: All directories within threshold.
# 退出码: 0

# 超过阈值时:
# ALERT: /Users/john/projects (6.2 GB > 5.0 GB threshold)
# 退出码: 1
```

### 查看所有追踪目录

```bash
duwatch report
```

### 查找最大目录

```bash
duwatch top --limit 10 --by size
duwatch top --limit 10 --by growth
```

## Cron 设置

使用 cron 自动追踪:

```bash
# 编辑 crontab
crontab -e

# 添加每天 9 AM 的追踪
0 9 * * * /usr/local/bin/duwatch track ~/projects

# 添加每周警报检查
0 10 * * 1 /usr/local/bin/duwatch alert --threshold 10GB || echo "Disk alert!" | mail -s "duwatch alert" admin@example.com
```

## 工作原理

```
                    duwatch track ~/projects
                                 |
                                 v
  +------------------+    +----------------+    +------------------+
  |   扫描器          | -> |   数据库        | -> |   显示           |
  |   (Scanner)      |    |   (SQLite)     |    |   (Display)      |
  |  - 遍历树         |    |  - scans table |    |  - Unicode 条     |
  |  - 计数文件       |    |  - 索引         |    |  - 大小格式       |
  |  - 跳过隐藏       |    |  - 时间戳       |    |  - 表格           |
  +------------------+    +----------------+    +------------------+
                                 |
                                 v
                         +------------------+
                         |   CLI            |
                         |   (argparse)     |
                         |                  |
                         |  - track          |
                         |  - history        |
                         |  - diff           |
                         |  - report         |
                         |  - top            |
                         |  - alert          |
                         +------------------+
```

### 数据库架构

```sql
CREATE TABLE scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    file_count INTEGER NOT NULL,
    dir_count INTEGER NOT NULL,
    scanned_at TEXT NOT NULL
);

CREATE INDEX idx_scans_path ON scans(path);
CREATE INDEX idx_scans_scanned_at ON scans(scanned_at);
```

### 隐藏目录

扫描器自动跳过这些常见目录:
- `.git/`
- `.venv/`
- `venv/`
- `node_modules/`
- `__pycache__/`
- `.pytest_cache/`
- 任何以 `.` 开头的目录

## 贡献

欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

## 许可证

MIT License - 详情见 [LICENSE](LICENSE)。

## 仓库

https://github.com/izag8216/duwatch

## 作者

izag8216
