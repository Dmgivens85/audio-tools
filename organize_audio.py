import os
import shutil
from pathlib import Path
from datetime import datetime

DRIVE = Path("/Volumes/Expansion")
PRO_TOOLS = DRIVE / "Pro Tools Projects"
SCHOOLWORK = DRIVE / "Schoolwork"

AUDIO_EXTENSIONS = {'.wav', '.aif', '.aiff', '.mp3', '.aac', '.flac', '.ogg', '.m4a'}

SKIP_FILES = {
    'autorun.inf', 'warranty.pdf', 'start_here_chromebook.pdf',
    'start_here_win.exe', 'start_here_mac.app', '.volumeicon.icns',
    '.volumeicon.ico', 'system volume information'
}

def log(lines, message):
    print(message)
    lines.append(message)

def scan_root_loose_audio(lines):
    log(lines, "\n--- Scanning root of Expansion for loose audio files ---\n")
    found = []
    for file in DRIVE.iterdir():
        if file.is_file() and file.suffix.lower() in AUDIO_EXTENSIONS:
            if file.name.lower() not in SKIP_FILES:
                dest = PRO_TOOLS / "00_Sound_Effects" / file.name
                found.append((file, dest))
                log(lines, f"  FOUND: {file.name}")
                log(lines, f"      -> Pro Tools Projects/00_Sound_Effects/")
    if not found:
        log(lines, "  No loose audio files found at root.")
    return found

def scan_schoolwork(lines):
    log(lines, "\n--- Scanning Schoolwork folder ---\n")
    to_archive = []
    flagged = []
    for item in SCHOOLWORK.iterdir():
        name = item.name
        if name.startswith('.'):
            continue
        if item.is_dir():
            log(lines, f"  KEEP (project folder): {name}")
            continue
        if item.suffix.lower() == '.zip':
            dest = SCHOOLWORK / "_Archives" / name
            to_archive.append((item, dest))
            log(lines, f"  ARCHIVE: {name}")
            log(lines, f"      -> Schoolwork/_Archives/")
            continue
        flagged.append(item)
        log(lines, f"  FLAG (review manually): {name}")
    return to_archive, flagged

def write_log(lines):
    log_dir = DRIVE / "_Logs"
    log_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    log_path = log_dir / f"cleanup_{timestamp}.txt"
    with open(log_path, 'w') as f:
        f.write('\n'.join(lines))
    print(f"\nLog saved to: {log_path}")

def run():
    lines = []
    log(lines, "=== Expansion Drive Cleanup ===")
    log(lines, f"Run at: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    root_audio = scan_root_loose_audio(lines)
    schoolwork_archives, flagged = scan_schoolwork(lines)

    all_moves = root_audio + schoolwork_archives
    total = len(all_moves)

    if total == 0:
        log(lines, "\nNothing to move. Drive looks clean.")
        write_log(lines)
        return

    print(f"\n{total} items to move, {len(flagged)} flagged for manual review.")
    confirm = input("\nProceed? (yes/no): ").strip().lower()

    if confirm != "yes":
        log(lines, "\nCancelled by user. Nothing moved.")
        write_log(lines)
        return

    moved = 0
    skipped = 0

    for src, dest in all_moves:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            log(lines, f"  SKIP (exists): {src.name}")
            skipped += 1
            continue
        shutil.move(str(src), str(dest))
        log(lines, f"  MOVED: {src.name}")
        moved += 1

    log(lines, f"\nDone. {moved} moved, {skipped} skipped.")
    log(lines, f"{len(flagged)} files flagged for manual review — check log.")
    write_log(lines)

if __name__ == "__main__":
    run()