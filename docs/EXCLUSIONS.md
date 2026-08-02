# Exclusion patterns

Use repeatable `--exclude` options to skip unnecessary files and directories.

```bash
disk-sentinel . --exclude "node_modules/**" --exclude "*.iso"
disk-sentinel . --exclude "**/__pycache__/**" --exclude "**/*.log"
```

Patterns are matched against paths relative to the scanned directory using
POSIX-style `/` separators. Excluded files are not measured or hashed.

Common examples:

- `node_modules/**` skips a top-level dependency directory.
- `**/__pycache__/**` skips Python bytecode caches at any depth.
- `*.iso` skips matching files.
- `**/*.log` skips log files at any depth.
