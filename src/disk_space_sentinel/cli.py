from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .core import human_bytes, scan_directory


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find large and duplicate files. This tool never deletes files."
    )
    parser.add_argument("path", type=Path, help="Directory to scan")
    parser.add_argument("--top", type=int, default=20, help="Number of largest files")
    parser.add_argument(
        "--duplicate-min-mb",
        type=float,
        default=1.0,
        help="Only hash files at least this large",
    )
    parser.add_argument("--include-hidden", action="store_true")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Glob pattern to exclude; repeat for multiple patterns",
    )
    parser.add_argument("--json", dest="json_path", type=Path)
    parser.add_argument("--csv", dest="csv_path", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = scan_directory(
        args.path,
        top_n=args.top,
        duplicate_min_bytes=max(
            0,
            int(args.duplicate_min_mb * 1024 * 1024),
        ),
        include_hidden=args.include_hidden,
        exclude_patterns=tuple(args.exclude),
    )

    print(f"Scanned: {result.root}")
    print(f"Files: {result.total_files}")
    print(f"Total size: {human_bytes(result.total_bytes)}")
    print(
        "Potential duplicate waste: "
        f"{human_bytes(result.duplicate_waste_bytes)}"
    )
    if result.skipped_files:
        print(f"Skipped unreadable files: {result.skipped_files}")

    print("\nLargest files:")
    for item in result.largest_files:
        print(f"  {human_bytes(item.size):>10}  {item.path}")

    if result.duplicate_groups:
        print("\nDuplicate groups:")
        for group in result.duplicate_groups:
            print(
                f"  {human_bytes(group.size)} each, "
                f"{human_bytes(group.wasted_bytes)} reclaimable"
            )
            for path in group.paths:
                print(f"    - {path}")

    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(
            json.dumps(
                result.to_dict(),
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    if args.csv_path:
        args.csv_path.parent.mkdir(parents=True, exist_ok=True)
        with args.csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["path", "size_bytes"])
            for item in result.largest_files:
                writer.writerow([item.path, item.size])

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
