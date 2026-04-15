"""Tests for display module."""

from duwatch.display import (
    SPARKLINE_CHARS,
    format_alert,
    format_diff_report,
    format_history_table,
    format_report_table,
    format_size,
    format_table,
    format_top_table,
    sparkline,
)


class TestSparkline:
    def test_empty_values(self):
        assert sparkline([]) == ""

    def test_single_value(self):
        result = sparkline([5])
        assert len(result) == 1
        assert result in SPARKLINE_CHARS

    def test_uniform_values(self):
        result = sparkline([10, 10, 10])
        assert len(result) == 3
        assert all(c == SPARKLINE_CHARS[3] for c in result)

    def test_increasing_values(self):
        result = sparkline([0, 1, 2, 3, 4, 5, 6, 7])
        assert len(result) == 8
        # Values should generally increase in level
        assert result[0] == SPARKLINE_CHARS[0]
        assert result[-1] == SPARKLINE_CHARS[7]

    def test_two_values(self):
        result = sparkline([0, 100])
        assert result[0] == SPARKLINE_CHARS[0]
        assert result[1] == SPARKLINE_CHARS[7]

    def test_negative_values(self):
        result = sparkline([-10, 0, 10])
        assert len(result) == 3


class TestFormatSize:
    def test_bytes(self):
        assert format_size(0) == "0 B"
        assert format_size(512) == "512 B"
        assert format_size(1023) == "1023 B"

    def test_kilobytes(self):
        assert format_size(1024) == "1.0 KB"
        assert format_size(1536) == "1.5 KB"

    def test_megabytes(self):
        assert format_size(1024 * 1024) == "1.0 MB"
        assert format_size(1024 * 1024 * 512) == "512.0 MB"

    def test_gigabytes(self):
        assert format_size(1024**3) == "1.0 GB"

    def test_terabytes(self):
        assert format_size(1024**4) == "1.0 TB"

    def test_negative(self):
        result = format_size(-1024)
        assert "-1.0 KB" == result

    def test_large_petabytes(self):
        result = format_size(1024**5)
        assert "1.0 PB" == result


class TestFormatTable:
    def test_basic_table(self):
        headers = ["Name", "Value"]
        rows = [["a", "1"], ["b", "2"]]
        result = format_table(headers, rows)
        assert "Name" in result
        assert "Value" in result
        lines = result.split("\n")
        assert len(lines) == 4  # header + separator + 2 data rows

    def test_empty_rows(self):
        result = format_table(["A", "B"], [])
        assert result == ""

    def test_min_col_width(self):
        headers = ["X", "Y"]
        rows = [["a", "b"]]
        result = format_table(headers, rows, min_col_width=5)
        lines = result.split("\n")
        assert len(lines[0]) >= 10  # at least 5+2+5

    def test_wide_content(self):
        headers = ["Name"]
        rows = [["very_long_name_here"]]
        result = format_table(headers, rows)
        assert "very_long_name_here" in result


class TestFormatHistoryTable:
    def test_with_data(self, populated_db):
        from duwatch.database import get_history

        rows = get_history(populated_db, "/tmp/project")
        result = format_history_table(rows)
        assert "Trend:" in result
        assert any(c in SPARKLINE_CHARS for c in result)

    def test_empty(self):
        result = format_history_table([])
        assert "No scan history" in result


class TestFormatDiffReport:
    def test_with_previous(self, populated_db):
        from duwatch.database import get_history

        rows = get_history(populated_db, "/tmp/project")
        result = format_diff_report(rows[0], rows[1])
        assert "Current:" in result
        assert "Previous:" in result
        assert "Diff:" in result

    def test_no_previous(self, populated_db):
        from duwatch.database import get_latest_scan

        current = get_latest_scan(populated_db, "/tmp/project")
        result = format_diff_report(current, None)
        assert "first scan" in result


class TestFormatReportTable:
    def test_with_data(self, populated_db):
        from duwatch.database import get_all_tracked

        rows = get_all_tracked(populated_db)
        result = format_report_table(rows)
        assert "/tmp/project" in result

    def test_empty(self):
        result = format_report_table([])
        assert "No tracked" in result


class TestFormatTopTable:
    def test_by_size(self, populated_db):
        from duwatch.database import get_top

        rows = get_top(populated_db, by="size")
        result = format_top_table(rows, by="size")
        assert "/tmp/project" in result

    def test_by_growth(self, populated_db):
        from duwatch.database import get_top

        rows = get_top(populated_db, by="growth")
        result = format_top_table(rows, by="growth")
        assert len(result) > 0


class TestFormatAlert:
    def test_alert_message(self):
        result = format_alert("/tmp/project", 2048000, 1048576)
        assert "ALERT" in result
        assert "/tmp/project" in result
        assert "2.0 MB" in result
        assert "1.0 MB" in result
