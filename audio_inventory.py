#!/usr/bin/env python3
"""Create a CSV inventory of audio files, sizes, and formats in a folder tree."""

from __future__ import annotations

import argparse
import csv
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
    parser = argparse.ArgumentParser(description="Write an inventory of audio files to CSV.")
    parser.add_argument("--source", required=True, type=Path, help="Folder to scan.")
    parser.add_argument(
        "--output",
        default=Path("audio_inventory.csv"),
        type=Path,
        help="CSV file to write.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    output = args.output.expanduser().resolve()

    files = sorted(
        path
        for path in source.rglob("*")
        if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path", "format", "size_bytes"])
        for file_path in files:
            writer.writerow([str(file_path), file_path.suffix.lower(), file_path.stat().st_size])

    print(f"Wrote {len(files)} rows to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
