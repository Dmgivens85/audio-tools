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


def collect_inventory(source: Path) -> list[dict[str, int | str]]:
    source = source.expanduser().resolve()
    return [
        {
            "path": str(file_path),
            "format": file_path.suffix.lower(),
            "size_bytes": file_path.stat().st_size,
        }
        for file_path in sorted(
            path
            for path in source.rglob("*")
            if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS
        )
    ]


def write_inventory_csv(rows: list[dict[str, int | str]], output: Path) -> None:
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path", "format", "size_bytes"])
        for row in rows:
            writer.writerow([row["path"], row["format"], row["size_bytes"]])


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    output = args.output.expanduser().resolve()
    rows = collect_inventory(source)
    write_inventory_csv(rows, output)
    print(f"Wrote {len(rows)} rows to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
