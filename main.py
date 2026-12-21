#!/usr/bin/env python3
"""Santa's Late Delivery Excuse - a one-line make.fun entry.

Writes Santa's doorstep excuse (one line, at most 140 characters) to
/output/entry.txt, or $ENTRY_OUTPUT_DIR/entry.txt when set, falling
back to ./output/entry.txt when /output is not writable.
"""

import os
import sys
from pathlib import Path

LINE = (
    "Ho ho ho, sorry I'm late: your 'no solicitors' sign scared the "
    "reindeer union, so I had to knock like a man selling chimneys."
)
MAX_CHARS = 140


def validate(line):
    if not line or line != line.strip():
        raise ValueError("line must be non-empty with no surrounding space")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, limit is {MAX_CHARS}")


def output_path():
    override = os.environ.get("ENTRY_OUTPUT_DIR")
    if override:
        return Path(override) / "entry.txt"
    default = Path("/output")
    if default.is_dir() and os.access(default, os.W_OK):
        return default / "entry.txt"
    return Path("./output/entry.txt")


def main():
    validate(LINE)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(LINE + "\n", encoding="utf-8")
    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
