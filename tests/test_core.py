import tempfile
import unittest
from pathlib import Path

from disk_space_sentinel.core import human_bytes, scan_directory


class ScanDirectoryTests(unittest.TestCase):
    def test_finds_largest_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.bin").write_bytes(b"x" * 20)
            (root / "b.bin").write_bytes(b"x" * 20)
            (root / "small.txt").write_text("hello", encoding="utf-8")

            result = scan_directory(root, top_n=2, duplicate_min_bytes=1)

            self.assertEqual(result.total_files, 3)
            self.assertEqual(result.largest_files[0].size, 20)
            self.assertEqual(len(result.duplicate_groups), 1)
            self.assertEqual(result.duplicate_waste_bytes, 20)

    def test_hidden_files_are_ignored_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hidden = root / ".cache"
            hidden.mkdir()
            (hidden / "data.bin").write_bytes(b"x")

            result = scan_directory(root)
            self.assertEqual(result.total_files, 0)

    def test_human_bytes(self):
        self.assertEqual(human_bytes(1024), "1.0 KiB")


if __name__ == "__main__":
    unittest.main()
