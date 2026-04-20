from __future__ import annotations

from io import StringIO
import csv
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from audio_inventory import collect_inventory
from check_audio_formats import summarize_formats
from organize_audio import organize_audio_files

SERVER_PATH_NOTE = (
    "These tools operate on server-side paths, so for local file use the CLI scripts are still recommended."
)

app = FastAPI(title="audio-tools", version="1.0.0")


class SourcePathRequest(BaseModel):
    source_path: str = Field(min_length=1)


class OrganizeRequest(SourcePathRequest):
    destination_path: str = Field(min_length=1)
    copy_mode: bool = False
    recursive: bool = False
    dry_run: bool = False


@app.get("/")
def landing() -> dict[str, object]:
    return {
        "service": "audio-tools",
        "tools": [
            {
                "name": "organize",
                "path": "/organize",
                "description": "Move or copy audio files into format-based folders.",
            },
            {
                "name": "inventory",
                "path": "/inventory",
                "description": "Scan audio files and return inventory rows and CSV data.",
            },
            {
                "name": "check-formats",
                "path": "/check-formats",
                "description": "Summarize which supported audio formats exist in a folder.",
            },
        ],
        "note": SERVER_PATH_NOTE,
    }


@app.post("/organize")
def organize(payload: OrganizeRequest) -> dict[str, object]:
    try:
        summary = organize_audio_files(
            Path(payload.source_path),
            Path(payload.destination_path),
            copy_mode=payload.copy_mode,
            recursive=payload.recursive,
            dry_run=payload.dry_run,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "status": "ok",
        "tool": "organize",
        "summary": summary,
        "note": SERVER_PATH_NOTE,
    }


@app.post("/inventory")
def inventory(payload: SourcePathRequest) -> dict[str, object]:
    source = Path(payload.source_path).expanduser().resolve()
    if not source.exists() or not source.is_dir():
        raise HTTPException(status_code=400, detail=f"Source folder not found: {source}")

    rows = collect_inventory(source)
    csv_buffer = StringIO()
    writer = csv.writer(csv_buffer)
    writer.writerow(["path", "format", "size_bytes"])
    for row in rows:
        writer.writerow([row["path"], row["format"], row["size_bytes"]])

    return {
        "status": "ok",
        "tool": "inventory",
        "source": str(source),
        "row_count": len(rows),
        "rows": rows,
        "csv": csv_buffer.getvalue(),
        "note": SERVER_PATH_NOTE,
    }


@app.post("/check-formats")
def check_formats(payload: SourcePathRequest) -> dict[str, object]:
    source = Path(payload.source_path).expanduser().resolve()
    if not source.exists() or not source.is_dir():
        raise HTTPException(status_code=400, detail=f"Source folder not found: {source}")

    counts = summarize_formats(source)
    return {
        "status": "ok",
        "tool": "check-formats",
        "source": str(source),
        "total_audio_files": sum(counts.values()),
        "formats": counts,
        "note": SERVER_PATH_NOTE,
    }
