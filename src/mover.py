# mover.py
"""
mover.py  —  Moves files into category sub-folders.

Two modes:
  dry_run=True  → Only SHOWS what WOULD happen. Nothing is moved.
  dry_run=False → Actually moves files.

Also keeps a move_log so you can UNDO the last organize.
"""
import os
import shutil
from pathlib import Path
from typing import Dict, List
from src.logger import get_logger

log = get_logger(__name__)


def organize_files(
    destination_folder : str,
    grouped_files      : Dict[str, List[dict]],
    dry_run            : bool = False,
) -> Dict:
    """
    Move files into category sub-folders inside destination_folder.

    Args:
        destination_folder: Root folder where category sub-folders are created.
        grouped_files     : Output from categorizer.categorize_files()
        dry_run           : If True, simulate only — no files are moved.

    Returns:
        Result dict:
        {
          "moved"    : 12,          # files successfully moved
          "skipped"  : 2,           # files that already existed at destination
          "errors"   : 0,           # files that failed to move
          "dry_run"  : True/False,
          "move_log" : [            # list of every move for undo support
            {"from": "...", "to": "..."},
            ...
          ]
        }
    """
    result = {
        "moved"   : 0,
        "skipped" : 0,
        "errors"  : 0,
        "dry_run" : dry_run,
        "move_log": [],
    }

    dest_root = Path(destination_folder)

    for category, files in grouped_files.items():
        # Create the category sub-folder path
        category_folder = dest_root / category

        if not dry_run:
            category_folder.mkdir(parents=True, exist_ok=True)

        for file_info in files:
            source_path = Path(file_info["full_path"])
            dest_path   = category_folder / file_info["name"]

            # Handle filename collision — add (1), (2) etc.
            dest_path = _resolve_conflict(dest_path)

            if dry_run:
                # Just log the planned move
                log.info(f"[DRY RUN] Would move: {file_info['name']} → {category}/")
                result["move_log"].append({
                    "from"    : str(source_path),
                    "to"      : str(dest_path),
                    "category": category,
                    "dry_run" : True,
                })
                result["moved"] += 1  # count as "would move"
                continue

            # --- Actually move the file ---
            try:
                # Check if source still exists (could have been moved already)
                if not source_path.exists():
                    log.warning(f"Source file missing, skipping: {source_path}")
                    result["skipped"] += 1
                    continue

                shutil.move(str(source_path), str(dest_path))

                result["move_log"].append({
                    "from"    : str(source_path),
                    "to"      : str(dest_path),
                    "category": category,
                    "dry_run" : False,
                })
                result["moved"] += 1
                log.info(f"Moved: {file_info['name']} → {category}/")

            except PermissionError:
                log.error(f"Permission denied: cannot move {file_info['name']}")
                result["errors"] += 1

            except shutil.Error as e:
                log.error(f"Move failed for {file_info['name']}: {e}")
                result["errors"] += 1

            except Exception as e:
                log.error(f"Unexpected error moving {file_info['name']}: {e}")
                result["errors"] += 1

    log.info(
        f"Organize complete — moved: {result['moved']}, "
        f"skipped: {result['skipped']}, errors: {result['errors']}"
    )
    return result


def undo_organize(move_log: List[Dict]) -> Dict:
    """
    Reverse a previous organize operation by moving files back.

    Args:
        move_log: The move_log list from a previous organize_files() result.

    Returns:
        Dict with restored and failed counts.
    """
    restored = 0
    failed   = 0

    # Reverse the log so we undo in reverse order
    for entry in reversed(move_log):
        if entry.get("dry_run"):
            continue  # nothing to undo for dry run entries

        source = Path(entry["to"])    # where file was moved TO
        dest   = Path(entry["from"])  # where it came FROM (original location)

        try:
            if not source.exists():
                log.warning(f"Cannot undo — file not found at: {source}")
                failed += 1
                continue

            # Make sure the original folder still exists
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(dest))
            log.info(f"Restored: {source.name} → {dest.parent}/")
            restored += 1

        except Exception as e:
            log.error(f"Failed to restore {source.name}: {e}")
            failed += 1

    return {"restored": restored, "failed": failed}


# ── Private helper ─────────────────────────────────────────────────────

def _resolve_conflict(dest_path: Path) -> Path:
    """
    If dest_path already exists, add (1), (2), etc. to the filename.

    Example:
        photo.jpg exists → returns photo (1).jpg
        photo (1).jpg exists → returns photo (2).jpg
    """
    if not dest_path.exists():
        return dest_path

    stem      = dest_path.stem    # filename without extension
    suffix    = dest_path.suffix  # extension like ".jpg"
    parent    = dest_path.parent
    counter   = 1

    while True:
        new_path = parent / f"{stem} ({counter}){suffix}"
        if not new_path.exists():
            return new_path
        counter += 1
        