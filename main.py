#!/usr/bin/env python3
"""Pillow one-liner: store one validated line under MAKEFUN_OUTPUT_DIR."""

import os
import sys
import tempfile
from pathlib import Path


LINE = (
    "After years of drool, midnight punches and being dropped on the floor, "
    "I would like it noted that the snoring was never the worst part - "
    "it was the 3am phone glow."
)
MAX_CHARS = 180
OUTPUT_NAME = "entry.txt"


def check_line(text):
    if not isinstance(text, str):
        raise TypeError("entry must be text")
    if text.strip() == "":
        raise ValueError("entry must not be empty")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must stay on one line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry exceeds {MAX_CHARS} characters")
    return text


def resolve_output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    folder = Path(raw).expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def atomic_write(destination, payload):
    fd, tmp_name = tempfile.mkstemp(
        dir=str(destination.parent), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def main():
    text = check_line(LINE)
    target = resolve_output_dir() / OUTPUT_NAME
    atomic_write(target, text)
    saved = target.read_text(encoding="utf-8")
    if saved != text + "\n":
        raise RuntimeError("read-back verification failed")
    print(len(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
