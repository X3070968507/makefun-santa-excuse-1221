#!/usr/bin/env python3
"""
A doorstep apology from a tardy Father Christmas.

The whole entry is a single sentence. This program checks that the
sentence obeys the brief (one line, no longer than 140 characters),
stores it in entry.txt, confirms the stored bytes match, and echoes
the sentence to stdout so a human can see what was delivered.

Where entry.txt lands, in order of preference:
  1. $ENTRY_OUTPUT_DIR/entry.txt  -- when that variable is set
  2. /output/entry.txt            -- the usual judging mount
  3. ./output/entry.txt           -- a local fallback for laptops
"""

import os
import sys
from pathlib import Path

# The excuse itself. The joke turns on the household sign: the deer
# read it, took it personally as organised labour, and Santa was
# reduced to approaching the house like a travelling salesman.
EXCUSE = (
    "Ho ho ho, sorry I'm late: your 'no solicitors' sign scared the "
    "reindeer union, so I had to knock like a man selling chimneys."
)

LIMIT = 140
FILE_NAME = "entry.txt"


def check_sentence(text):
    """Refuse anything that would break the one-line brief."""
    problems = []

    if text != text.strip() or not text:
        problems.append("blank, or padded with whitespace at an end")
    if len(text) > LIMIT:
        problems.append("runs to %d characters; %d is the cap" % (len(text), LIMIT))
    if "\n" in text or "\r" in text:
        problems.append("spills onto more than one line")
    if "\t" in text or "  " in text:
        problems.append("contains a tab or a doubled space")
    if not text.isascii():
        problems.append("uses characters outside plain ASCII")
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        problems.append("hides a control character")
    if text and text[-1] not in ".!?":
        problems.append("does not close with sentence punctuation")

    if problems:
        raise ValueError("excuse rejected: " + "; ".join(problems))


def pick_destination():
    """Work out which directory should receive entry.txt."""
    chosen = os.environ.get("ENTRY_OUTPUT_DIR", "").strip()
    if chosen:
        return Path(chosen).expanduser() / FILE_NAME

    judging_dir = Path("/output")
    if judging_dir.is_dir() and os.access(judging_dir, os.W_OK):
        return judging_dir / FILE_NAME

    return Path.cwd() / "output" / FILE_NAME


def store_atomically(destination, payload):
    """
    Write payload so readers never glimpse a half-finished file.

    Bytes go to a neighbouring scratch file first, are flushed to
    disk, given ordinary read permissions, and then renamed over
    the destination in a single filesystem step.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    scratch = destination.with_name(destination.name + ".part")
    try:
        with scratch.open("wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(scratch, 0o644)
        os.replace(scratch, destination)
    finally:
        # If anything above failed, do not leave litter behind.
        if scratch.exists():
            scratch.unlink()


def confirm_on_disk(destination, payload):
    """Re-read the file and insist it is exactly what we meant."""
    seen = destination.read_bytes()
    if seen != payload:
        raise RuntimeError(
            "entry.txt holds %r, expected %r" % (seen, payload)
        )
    # Decoding separately catches a file that is byte-identical by
    # accident yet unreadable as text -- belt and braces, cheap here.
    if seen.decode("utf-8").rstrip("\n") != EXCUSE:
        raise RuntimeError("entry.txt does not decode back to the excuse")
    mode = destination.stat().st_mode & 0o777
    if mode != 0o644:
        raise RuntimeError("entry.txt mode is %o, expected 644" % mode)


def run():
    check_sentence(EXCUSE)
    payload = (EXCUSE + "\n").encode("utf-8")
    destination = pick_destination()
    store_atomically(destination, payload)
    confirm_on_disk(destination, payload)
    print(EXCUSE)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except (ValueError, RuntimeError, OSError) as error:
        print("error: %s" % error, file=sys.stderr)
        sys.exit(1)
