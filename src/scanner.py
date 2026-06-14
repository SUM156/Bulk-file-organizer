# scanner.py
"""
scanner.py  —  Scans a folder and returns a list of files with their info.

This is the READ step:
  scan_folder(path) → returns list of file info dicts
"""
import os
from pathlib import Path
from typing import List, Dict
from src.logger import get_logger

log = get_logger(__name__)


def scan_folder(folder_path: str) -> List[Dict]:
    """
    Scan a folder and return info about every file inside.

    Args:
        folder_path: Full path to the folder to scan.

    Returns:
        List of dicts, one per file:
        {
          "name"      : "photo.jpg",
          "extension" : ".jpg",
          "full_path" : "/home/user/Downloads/photo.jpg",
          "size_kb"   : 245.3
        }

    Raises:
        FileNotFoundError: If folder_path does not exist.
        NotADirectoryError: If folder_path is a file, not a folder.
    """
    path = Path(folder_path)

    # --- Validate ---
    if not path.exists():
        raise FileNotFoundError(f"Folder not found: {folder_path}")
    if not path.is_dir():
        raise NotADirectoryError(f"Path is not a folder: {folder_path}")

    files = []
    skipped = 0

    for item in path.iterdir():
        # Only process FILES (skip sub-folders)
        if not item.is_file():
            continue

        # Skip hidden files (starting with a dot like .DS_Store)
        if item.name.startswith("."):
            skipped += 1
            log.debug(f"Skipped hidden file: {item.name}")
            continue

        try:
            size_kb = round(item.stat().st_size / 1024, 2)
            files.append({
                "name"      : item.name,
                "extension" : item.suffix.lower(),   # e.g. ".jpg"
                "full_path" : str(item.resolve()),
                "size_kb"   : size_kb,
            })
        except OSError as e:
            log.warning(f"Could not read file {item.name}: {e}")
            skipped += 1

    log.info(f"Scanned '{folder_path}': {len(files)} files found, {skipped} skipped")
    return files