#!/usr/bin/env python3
"""Sort audio files into destination folders with optional copy and dry-run modes."""

from __future__ import annotations

import argparse
import shutil
from dataclasses import dataclass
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


@dataclass(frozen=True)
class PlannedMove:
    """Represents one audio file move or copy."""

    source: Path
    destination: Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Batch-organize audio files from one folder tree into format-based subfolders."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Folder to scan for audio files.",
    )
    parser.add_argument(
        "--destination",
        required=True,
        type=Path,
        help="Folder where organized files should be written.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned file operations without changing anything.",
    )
    parser.add_argument(
        "--copy",
        action="store_true",
        help="Copy files instead of moving them.",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Scan nested folders instead of only the source folder.",
    )
    return parser.parse_args()


def iter_audio_files(source: Path, recursive: bool) -> list[Path]:
    candidates = source.rglob("*") if recursive else source.iterdir()
    return sorted(
        path for path in candidates if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS
    )


def build_destination(root: Path, file_path: Path) -> Path:
    format_folder = file_path.suffix.lower().lstrip(".") or "other"
    return root / format_folder / file_path.name


def plan_moves(files: list[Path], destination_root: Path) -> tuple[list[PlannedMove], list[PlannedMove]]:
    planned: list[PlannedMove] = []
    collisions: list[PlannedMove] = []

    for file_path in files:
        move = PlannedMove(source=file_path, destination=build_destination(destination_root, file_path))
        if move.destination.exists():
            collisions.append(move)
        else:
            planned.append(move)

    return planned, collisions


def print_plan(planned: list[PlannedMove], collisions: list[PlannedMove], copy_mode: bool) -> None:
    verb = "COPY" if copy_mode else "MOVE"
    if planned:
        print(f"{verb} plan:")
        for item in planned:
            print(f"  {item.source} -> {item.destination}")
    else:
        print("No audio files need organizing.")

    if collisions:
        print("\nSkipped because the destination file already exists:")
        for item in collisions:
            print(f"  {item.destination}")


def apply_plan(planned: list[PlannedMove], copy_mode: bool) -> None:
    for item in planned:
        item.destination.parent.mkdir(parents=True, exist_ok=True)
        if copy_mode:
            shutil.copy2(item.source, item.destination)
        else:
            shutil.move(str(item.source), str(item.destination))


def organize_audio_files(
    source: Path,
    destination: Path,
    *,
    copy_mode: bool = False,
    recursive: bool = False,
    dry_run: bool = False,
) -> dict[str, object]:
    source = source.expanduser().resolve()
    destination = destination.expanduser().resolve()

    if not source.exists() or not source.is_dir():
        raise ValueError(f"Source folder not found: {source}")

    files = iter_audio_files(source, recursive=recursive)
    planned, collisions = plan_moves(files, destination)

    if not dry_run:
        apply_plan(planned, copy_mode=copy_mode)

    action = "copied" if copy_mode else "moved"
    return {
        "source": str(source),
        "destination": str(destination),
        "copy_mode": copy_mode,
        "recursive": recursive,
        "dry_run": dry_run,
        "found_files": len(files),
        "applied_count": 0 if dry_run else len(planned),
        "planned_count": len(planned),
        "skipped_count": len(collisions),
        "action": action,
        "planned_operations": [
            {"source": str(item.source), "destination": str(item.destination)} for item in planned
        ],
        "skipped_existing": [
            {"source": str(item.source), "destination": str(item.destination)} for item in collisions
        ],
    }


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    destination = args.destination.expanduser().resolve()

    if not source.exists() or not source.is_dir():
        raise SystemExit(f"Source folder not found: {source}")

    files = iter_audio_files(source, recursive=args.recursive)
    planned, collisions = plan_moves(files, destination)

    print(f"Found {len(files)} audio files in {source}")
    print_plan(planned, collisions, copy_mode=args.copy)

    if args.dry_run:
        print("\nDry run complete. No files were changed.")
        return 0

    apply_plan(planned, copy_mode=args.copy)
    action = "copied" if args.copy else "moved"
    print(f"\nDone. {len(planned)} files {action}. {len(collisions)} skipped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
