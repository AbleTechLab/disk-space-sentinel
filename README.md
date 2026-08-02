# Disk Space Sentinel

A safe Python CLI for finding storage hogs and exact duplicate files. It produces
actionable reports but **never deletes anything**.

## Problem it solves

Storage cleanup tools are often opaque or destructive. Disk Space Sentinel scans
a directory, lists the largest files, hashes only likely duplicate candidates,
and reports how much space could be reclaimed.

## Features

- Top-N largest files
- SHA-256 exact duplicate detection
- Hidden-file exclusion by default
- JSON and CSV reports
- Permission-error tolerance
- Standard-library-only runtime
- Windows, Linux, and macOS support

## Install and run

```bash
python -m pip install -e .
disk-sentinel "C:\Users\YourName\Downloads" --top 25 --duplicate-min-mb 5
disk-sentinel . --json reports/scan.json --csv reports/largest.csv
```

## Safety model

The program does not remove, move, rename, or modify scanned files. Duplicate
results should be reviewed manually before any cleanup.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Roadmap

See [ROADMAP.md](ROADMAP.md).

## Excluding files

```bash
disk-sentinel . --exclude "node_modules/**" --exclude "**/*.log"
```

See [docs/EXCLUSIONS.md](docs/EXCLUSIONS.md) for pattern examples.
