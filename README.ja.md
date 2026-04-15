# duwatch

```
  ____  _   _  ____   ___  ____   ___   __   ____
 |  _ \| \ | |/ ___| |_ _|/ ___| / _ \  \ \ / /_ |
 | |_) |  \| | |  _   | || |  _ | | | |  \ V / | |
 |  __/| |\  | |_| |  | || |_| || |_| |   | |  | |
 |_|   |_| \_|\____| |___|\____| \___/    |_|  |_|
```

ディレクトリサイズの時系列トラッカー -- ディスク使用量を記録、トレンド表示、警告通知。

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-passing-green.svg)](https://github.com/izag8216/duwatch/actions)
[![Coverage](https://img.shields.io/badge/coverage-80%25-brightgreen.svg)](https://github.com/izag8216/duwatch/actions)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Ruff](https://img.shields.io/badge/linted%20with-ruff-ffmpeg5500.svg)](https://github.com/astral-sh/ruff)

[English](./README.md) | **日本語** | [Chinese](./README.zh.md)

## 概要

duwatchはディレクトリサイズをローカルSQLiteデータベースに記録し、ASCIIスパークラインで履歴トレンドを表示します。時間の経過とともに何が増えたかを追跡し、しきい値を超えた際に警告を受け取り、ディスク容量がどこへ使われているかを理解できます。

外部依存関係ゼロ。Pure Python 3.9+。

### デモ出力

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

## 機能

| コマンド | 説明 |
|---------|-------------|
| `duwatch track <path>` | ディレクトリをスキャンしてデータベースに記録 |
| `duwatch history <path>` | ASCIIスパークラインでサイズトレンドを表示 |
| `duwatch diff <path> --days N` | 現在とN日前の比較 |
| `duwatch report` | トラッキング中の全ディレクトリ概要 |
| `duwatch top --by size|growth` | 最大または最も増加しているディレクトリ |
| `duwatch alert --threshold SIZE` | しきい値超過時に終了コード1を返す |

## インストール

### pip

```bash
pip install duwatch
```

### pipx (分離推奨)

```bash
pipx install duwatch
```

### ソースから

```bash
git clone https://github.com/izag8216/duwatch.git
cd duwatch
pip install -e .
```

## クイックスタート

### ディレクトリをトラッキング

```bash
duwatch track ~/projects
# 出力:
# Tracked: /Users/john/projects
#   Size: 3,145,728,000 bytes
#   Files: 42,150
#   Dirs: 3,200
#   Record ID: 1
```

### スパークラインで履歴を表示

```bash
duwatch history ~/projects --limit 30
```

### 過去のスナップショットと比較

```bash
duwatch diff ~/projects --days 7
# 出力:
# Comparison: /Users/john/projects
# Current: 3.1 GB (2026-04-15 10:30)
# Previous: 2.1 GB (2026-04-08 10:30)
# Change: +1.0 GB (+47%)
```

### しきい値アラート

```bash
duwatch alert --threshold 5GB
# 出力:
# OK: All directories within threshold.
# 終了コード: 0

# 超過時:
# ALERT: /Users/john/projects (6.2 GB > 5.0 GB threshold)
# 終了コード: 1
```

### トラッキング中の全ディレクトリを表示

```bash
duwatch report
```

### 最大ディレクトリを検索

```bash
duwatch top --limit 10 --by size
duwatch top --limit 10 --by growth
```

## Cron設定

cronで自動トラッキング:

```bash
# crontabを編集
crontab -e

# 毎日9時にトラッキングを追加
0 9 * * * /usr/local/bin/duwatch track ~/projects

# 毎週アラートチェックを追加
0 10 * * 1 /usr/local/bin/duwatch alert --threshold 10GB || echo "Disk alert!" | mail -s "duwatch alert" admin@example.com
```

## 仕組み

```
                    duwatch track ~/projects
                                 |
                                 v
  +------------------+    +----------------+    +------------------+
  |   スキャナー      | -> |   データベース  | -> |   表示           |
  |   (Scanner)      |    |   (SQLite)     |    |   (Display)      |
  |  - ツリー走査     |    |  - scans table |    |  - Unicodeバー   |
  |  - ファイル数     |    |  - インデックス  |    |  - サイズ形式    |
  |  - 隠しファイル  |    |  - タイムスタンプ|    |  - テーブル       |
  |    スキップ       |    |                |    |                  |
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

### データベーススキーマ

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

### 隠しディレクトリ

スキャナーは以下の一般的なディレクトリを自動的にスキップします:
- `.git/`
- `.venv/`
- `venv/`
- `node_modules/`
- `__pycache__/`
- `.pytest_cache/`
- `.` で始まるすべてのディレクトリ

## コントリビューション

コントリビューションを歓迎します！ガイドラインは [CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。

## ライセンス

MIT License - 詳細は [LICENSE](LICENSE) をご覧ください。

## リポジトリ

https://github.com/izag8216/duwatch

## 作者

izag8216
