# audio-tools

audio-tools is a local command-line toolkit for sorting, auditing, and batch-processing audio files on disk. It is not a web app, does not run a server, and is meant for folder-based utility work.

## Included Scripts

- `organize_audio.py` - move or copy audio files into format-based destination folders
- `audio_inventory.py` - write a CSV inventory of audio files, formats, and file sizes
- `check_audio_formats.py` - summarize which audio formats appear in a folder tree

## Requirements

These scripts use the Python standard library only.

## Usage

Organize a source folder into format buckets:

```bash
python3 organize_audio.py --source ~/Desktop/incoming_audio --destination ~/Desktop/sorted_audio --dry-run
```

Apply the move for real:

```bash
python3 organize_audio.py --source ~/Desktop/incoming_audio --destination ~/Desktop/sorted_audio --recursive
```

Copy files instead of moving them:

```bash
python3 organize_audio.py --source ~/Desktop/incoming_audio --destination ~/Desktop/archive_copy --copy
```

Generate a CSV inventory:

```bash
python3 audio_inventory.py --source ~/Desktop/incoming_audio --output ~/Desktop/reports/audio_inventory.csv
```

Check which formats are present:

```bash
python3 check_audio_formats.py --source ~/Desktop/incoming_audio
```

## Notes

- The toolkit is designed for local folder cleanup, handoff prep, and format visibility.
- Existing destination files are skipped instead of overwritten.
- `organize_audio.py` supports dry runs so you can confirm the batch plan before changing files.
