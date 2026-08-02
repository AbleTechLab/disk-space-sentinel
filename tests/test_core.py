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

    def test_excludes_files_using_glob_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / "cache"
            cache.mkdir()

            (cache / "large.bin").write_bytes(b"x" * 100)
            (root / "keep.txt").write_text("keep", encoding="utf-8")
            (root / "debug.log").write_text("log", encoding="utf-8")

            result = scan_directory(
                root,
                duplicate_min_bytes=1,
                exclude_patterns=("cache/**", "*.log"),
            )

            names = {
                Path(item.path).name
                for item in result.largest_files
            }
            self.assertEqual(result.total_files, 1)
            self.assertEqual(names, {"keep.txt"})

    def test_exclusions_use_relative_posix_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "build" / "reports"
            nested.mkdir(parents=True)
            (nested / "report.json").write_text("{}", encoding="utf-8")
            (root / "keep.json").write_text("{}", encoding="utf-8")

            result = scan_directory(
                root,
                exclude_patterns=("build/**",),
            )

            self.assertEqual(result.total_files, 1)
            self.assertTrue(result.largest_files[0].path.endswith("keep.json"))


if __name__ == "__main__":
    unittest.main()
