from __future__ import annotations

from dataclasses import asdict, dataclass
from fnmatch import fnmatch
from hashlib import sha256
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class FileRecord:
    path: str
    size: int


@dataclass(frozen=True)
class DuplicateGroup:
    digest: str
    size: int
    paths: tuple[str, ...]

    @property
    def wasted_bytes(self) -> int:
        return self.size * (len(self.paths) - 1)


@dataclass(frozen=True)
class ScanResult:
    root: str
    total_files: int
    total_bytes: int
    largest_files: tuple[FileRecord, ...]
    duplicate_groups: tuple[DuplicateGroup, ...]
    skipped_files: int

    @property
    def duplicate_waste_bytes(self) -> int:
        return sum(group.wasted_bytes for group in self.duplicate_groups)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["duplicate_waste_bytes"] = self.duplicate_waste_bytes
        return data


def _is_hidden(path: Path, root: Path) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        relative = path
    return any(part.startswith(".") for part in relative.parts)


def _matches_exclusion(
    path: Path,
    root: Path,
    patterns: tuple[str, ...],
) -> bool:
    relative = path.relative_to(root).as_posix()
    return any(
        fnmatch(relative, pattern) or fnmatch(path.name, pattern)
        for pattern in patterns
    )


def iter_files(
    root: Path,
    include_hidden: bool = False,
    exclude_patterns: tuple[str, ...] = (),
) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if not include_hidden and _is_hidden(path, root):
            continue
        if _matches_exclusion(path, root, exclude_patterns):
            continue
        yield path


def hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def scan_directory(
    root: Path,
    *,
    top_n: int = 20,
    duplicate_min_bytes: int = 1_048_576,
    include_hidden: bool = False,
    exclude_patterns: tuple[str, ...] = (),
) -> ScanResult:
    root = root.expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")
    if top_n < 1:
        raise ValueError("top_n must be at least 1")
    if duplicate_min_bytes < 0:
        raise ValueError("duplicate_min_bytes cannot be negative")

    records: list[FileRecord] = []
    by_size: dict[int, list[Path]] = {}
    total_bytes = 0
    skipped = 0

    for path in iter_files(
        root,
        include_hidden=include_hidden,
        exclude_patterns=exclude_patterns,
    ):
        try:
            size = path.stat().st_size
        except (OSError, PermissionError):
            skipped += 1
            continue
        total_bytes += size
        records.append(FileRecord(str(path), size))
        if size >= duplicate_min_bytes:
            by_size.setdefault(size, []).append(path)

    duplicate_groups: list[DuplicateGroup] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_digest: dict[str, list[str]] = {}
        for path in paths:
            try:
                digest = hash_file(path)
            except (OSError, PermissionError):
                skipped += 1
                continue
            by_digest.setdefault(digest, []).append(str(path))
        for digest, matching_paths in by_digest.items():
            if len(matching_paths) > 1:
                duplicate_groups.append(
                    DuplicateGroup(
                        digest=digest,
                        size=size,
                        paths=tuple(sorted(matching_paths)),
                    )
                )

    largest = tuple(
        sorted(records, key=lambda item: item.size, reverse=True)[:top_n]
    )
    duplicates = tuple(
        sorted(
            duplicate_groups,
            key=lambda item: item.wasted_bytes,
            reverse=True,
        )
    )
    return ScanResult(
        root=str(root),
        total_files=len(records),
        total_bytes=total_bytes,
        largest_files=largest,
        duplicate_groups=duplicates,
        skipped_files=skipped,
    )


def human_bytes(value: int) -> str:
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    amount = float(value)
    for unit in units:
        if abs(amount) < 1024.0 or unit == units[-1]:
            return f"{amount:.1f} {unit}"
        amount /= 1024.0
    raise AssertionError("unreachable")
