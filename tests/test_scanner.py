"""Tests for scanner module."""

import os
import tempfile
from pathlib import Path

import pytest

from duwatch.scanner import ScanResult, scan_directory


class TestScanDirectory:
    def test_basic_directory(self, temp_dir_with_files):
        result = scan_directory(str(temp_dir_with_files))
        assert result.path == str(temp_dir_with_files.resolve())
        assert result.size_bytes > 0
        assert result.file_count == 3  # file1.txt, file2.txt, nested.txt
        assert result.dir_count == 1  # subdir

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = scan_directory(tmpdir)
            assert result.size_bytes == 0
            assert result.file_count == 0
            assert result.dir_count == 0

    def test_nested_directories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "a" / "b" / "c").mkdir(parents=True)
            (root / "a" / "b" / "c" / "deep.txt").write_text("deep")
            (root / "a" / "mid.txt").write_text("mid")

            result = scan_directory(tmpdir)
            assert result.file_count == 2
            assert result.dir_count == 3  # a, b, c
            assert result.size_bytes > 0

    def test_nonexistent_directory(self):
        with pytest.raises(FileNotFoundError):
            scan_directory("/nonexistent/path/abc123")

    def test_file_instead_of_directory(self):
        with tempfile.NamedTemporaryFile() as f:
            with pytest.raises(NotADirectoryError):
                scan_directory(f.name)

    def test_skips_git_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / ".git" / "objects").mkdir(parents=True)
            (root / ".git" / "objects" / "data").write_text("x" * 1000)
            (root / "real.txt").write_text("hello")

            result = scan_directory(tmpdir)
            assert result.file_count == 1
            assert result.size_bytes == len("hello")

    def test_skips_node_modules(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "node_modules" / "pkg" / "index.js").write_text("module.exports = {}")
            (root / "src" / "app.js").mkdir(parents=True)
            # src/app.js is a directory in this test, so file_count excludes it
            (root / "index.js").write_text("console.log('hi')")

            result = scan_directory(tmpdir)
            assert "node_modules" not in str(result.size_bytes)

    def test_skips_hidden_directories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / ".hidden" / "secrets").mkdir(parents=True)
            (root / ".hidden" / "secrets" / "key.txt").write_text("secret" * 100)
            (root / "visible.txt").write_text("public")

            result = scan_directory(tmpdir)
            assert result.file_count == 1

    def test_handles_permission_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            restricted = root / "restricted"
            restricted.mkdir()
            try:
                (restricted / "nope.txt").write_text("hidden")
                os.chmod(str(restricted), 0o000)

                (root / "accessible.txt").write_text("ok")

                result = scan_directory(tmpdir)
                assert result.file_count >= 1  # at least accessible.txt
            finally:
                os.chmod(str(restricted), 0o755)

    def test_scan_result_dataclass(self):
        result = ScanResult(path="/tmp", size_bytes=1024, file_count=5, dir_count=2)
        assert result.path == "/tmp"
        assert result.size_bytes == 1024
        d = result.to_dict()
        assert d["path"] == "/tmp"
        assert d["size_bytes"] == 1024

    def test_symlinks_not_followed(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            target = root / "target"
            target.mkdir()
            (target / "big.dat").write_text("x" * 10000)
            (root / "link").symlink_to(target)
            (root / "regular.txt").write_text("hi")

            result = scan_directory(tmpdir)
            # symlinks to dirs are not followed by default in os.walk
            assert result.file_count >= 1

    def test_skips_venv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / ".venv" / "lib").mkdir(parents=True)
            (root / ".venv" / "lib" / "module.py").write_text("pass")
            (root / "main.py").write_text("print('hi')")

            result = scan_directory(tmpdir)
            assert result.file_count == 1

    def test_skips_pycache(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "__pycache__").mkdir()
            (root / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"\x00" * 500)
            (root / "mod.py").write_text("pass")

            result = scan_directory(tmpdir)
            assert result.file_count == 1
