"""Tests for utils module."""

import pytest

from duwatch.utils import normalize_path, parse_size_string, parse_time_period


class TestParseSizeString:
    def test_plain_bytes(self):
        assert parse_size_string("1024") == 1024

    def test_bytes_unit(self):
        assert parse_size_string("512B") == 512

    def test_kilobytes(self):
        assert parse_size_string("1KB") == 1024

    def test_megabytes(self):
        assert parse_size_string("1MB") == 1024**2

    def test_gigabytes(self):
        assert parse_size_string("2GB") == 2 * 1024**3

    def test_terabytes(self):
        assert parse_size_string("1TB") == 1024**4

    def test_decimal(self):
        assert parse_size_string("1.5GB") == int(1.5 * 1024**3)

    def test_case_insensitive(self):
        assert parse_size_string("1gb") == 1024**3

    def test_with_spaces(self):
        assert parse_size_string("  1 GB  ") == 1024**3

    def test_invalid(self):
        with pytest.raises(ValueError):
            parse_size_string("abc")

    def test_petabytes(self):
        assert parse_size_string("1PB") == 1024**5


class TestParseTimePeriod:
    def test_bare_days(self):
        assert parse_time_period("7") == 7

    def test_days_suffix(self):
        assert parse_time_period("7d") == 7

    def test_weeks(self):
        assert parse_time_period("2w") == 14

    def test_months(self):
        assert parse_time_period("3m") == 90

    def test_with_spaces(self):
        assert parse_time_period("  7 d  ") == 7

    def test_invalid(self):
        with pytest.raises(ValueError):
            parse_time_period("abc")


class TestNormalizePath:
    def test_removes_trailing_slash(self):
        result = normalize_path("/tmp/")
        assert not result.endswith("/")

    def test_resolves_dots(self):
        result = normalize_path("/tmp/../var/log")
        assert "/var/log" in result

    def test_absolute_path(self):
        result = normalize_path("relative/path")
        assert result.startswith("/")
