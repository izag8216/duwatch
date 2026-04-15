"""Integration test: full duwatch workflow."""

import tempfile
from pathlib import Path

from duwatch.cli import main


class TestFullWorkflow:
    """End-to-end test: track -> modify -> track -> history -> diff -> report -> top -> alert."""

    def test_full_pipeline(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = str(Path(tmpdir) / "test.db")
            watch_dir = Path(tmpdir) / "watched"
            watch_dir.mkdir()

            # Create initial files
            (watch_dir / "file1.txt").write_text("x" * 1000)

            # Phase 1: Track
            exit_code = main(["track", str(watch_dir), "--db", db_path])
            assert exit_code == 0

            # Modify: add more data
            (watch_dir / "file2.txt").write_text("y" * 2000)

            # Phase 2: Track again
            exit_code = main(["track", str(watch_dir), "--db", db_path])
            assert exit_code == 0

            # Phase 3: History
            exit_code = main(["history", str(watch_dir), "--db", db_path])
            assert exit_code == 0

            # Phase 4: Diff
            exit_code = main(["diff", str(watch_dir), "--days", "0", "--db", db_path])
            assert exit_code == 0

            # Phase 5: Report
            exit_code = main(["report", "--db", db_path])
            assert exit_code == 0

            # Phase 6: Top
            exit_code = main(["top", "--db", db_path])
            assert exit_code == 0
            exit_code = main(["top", "--by", "growth", "--db", db_path])
            assert exit_code == 0

            # Phase 7: Alert - within threshold
            exit_code = main(["alert", "--threshold", "10GB", "--db", db_path])
            assert exit_code == 0

            # Phase 8: Alert - exceeds threshold
            exit_code = main(["alert", "--threshold", "1B", "--db", db_path])
            assert exit_code == 1

    def test_python_m_duwatch(self):
        """Test that python -m duwatch works."""
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "-m", "duwatch", "--version"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "0.1.0" in result.stdout
