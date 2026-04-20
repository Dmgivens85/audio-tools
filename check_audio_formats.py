#!/usr/bin/env python3
"""Summarize which audio formats appear in a folder tree."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

AUDIO_EXTENSIONS = {
    ".wav",
    ".aif",
    ".aiff",
    ".mp3",
    ".aac",
    ".flac",
    ".ogg",
    ".m4a",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Report audio format counts in a folder tree.")
    parser.add_argument("--source", required=True, type=Path, help="Folder to scan.")
    return parser.parse_args()


def summarize_formats(source: Path) -> dict[str, int]:
    source = source.expanduser().resolve()
    counts = Counter(
        path.suffix.lower()
        for path in source.rglob("*")
        if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS
    )
    return dict(sorted(counts.items()))


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    counts = summarize_formats(source)

    if not counts:
        print("No supported audio files found.")
        return 0

    total = sum(counts.values())
    print(f"Found {total} audio files in {source}")
    for extension, count in sorted(counts.items()):
        print(f"{extension}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
