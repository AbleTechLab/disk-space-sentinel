# Roadmap

## PR 1 — Exclusion rules
Add repeatable `--exclude` glob patterns and tests for nested directories.

## PR 2 — Incremental hash cache
Store file size, modification time, and digest in SQLite to avoid re-hashing
unchanged files.

## PR 3 — HTML report
Generate a portable sortable report with summary cards and duplicate groups.

## PR 4 — Safe quarantine
Add an explicit opt-in command that moves selected duplicates to a quarantine
folder and writes a reversible manifest. No permanent deletion.
