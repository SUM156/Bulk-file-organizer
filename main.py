# main.py
"""
main.py  —  Bulk File Organizer
================================
Day 2 of 60 · Python Portfolio Project

HOW TO RUN:
    python main.py

WHAT IT DOES:
    1. Asks which folder to organize
    2. Scans all files in that folder
    3. Shows a plan (dry run preview)
    4. Moves files into category sub-folders
    5. Can UNDO if you change your mind
"""

import sys
import os
import json

# ── Make sure Python can find the src/ package ─────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from src.scanner      import scan_folder
from src.categorizer  import load_categories, categorize_files
from src.mover        import organize_files, undo_organize
from src.reporter     import (
    print_banner, print_scan_summary, print_category_preview,
    print_result, print_undo_result, print_error, print_success, print_info
)
from src.logger import get_logger

log = get_logger(__name__)

# File to store last move log (for undo feature)
UNDO_LOG_FILE = os.path.join(os.path.dirname(__file__), "last_move.json")


def save_undo_log(move_log: list):
    """Save move log to disk so undo works even after restart."""
    with open(UNDO_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(move_log, f, indent=2)


def load_undo_log() -> list:
    """Load the last move log from disk."""
    if not os.path.exists(UNDO_LOG_FILE):
        return []
    with open(UNDO_LOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def ask(prompt: str) -> str:
    """Ask user a question and return their answer (stripped)."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def run_organizer():
    """Main interactive flow."""
    print_banner()

    while True:
        print("\n  What would you like to do?")
        print("  [1]  📁  Organize a folder")
        print("  [2]  🔄  Undo last organize")
        print("  [0]  👋  Exit")
        print()

        choice = ask("  👉 Enter choice (0/1/2): ")

        # ── EXIT ──────────────────────────────────────────────────────
        if choice == "0":
            print("\n  👋 Goodbye! Your files are safe.\n")
            break

        # ── UNDO ──────────────────────────────────────────────────────
        elif choice == "2":
            move_log = load_undo_log()
            if not move_log:
                print_error("No previous organize found to undo.")
                continue

            real_moves = [e for e in move_log if not e.get("dry_run")]
            if not real_moves:
                print_error("Last run was a dry run — nothing to undo.")
                continue

            print_info(f"This will move {len(real_moves)} files back to original locations.")
            confirm = ask("  Are you sure? (yes/no): ").lower()
            if confirm != "yes":
                print_info("Undo cancelled.")
                continue

            result = undo_organize(real_moves)
            print_undo_result(result)

            if result["restored"] > 0:
                # Clear the undo log after successful undo
                save_undo_log([])

        # ── ORGANIZE ──────────────────────────────────────────────────
        elif choice == "1":
            # Step 1: Get folder path from user
            print()
            print("  📂 Enter the FULL PATH of the folder you want to organize.")
            print("  Example (Windows): C:\\Users\\YourName\\Downloads")
            print("  Example (Mac/Linux): /home/yourname/Downloads")
            print()

            folder = ask("  📂 Folder path: ")

            if not folder:
                print_error("No folder path entered.")
                continue

            # Remove surrounding quotes (common mistake when copy-pasting paths)
            folder = folder.strip('"').strip("'")

            # Step 2: Scan files
            print_info(f"Scanning: {folder}")
            try:
                files = scan_folder(folder)
            except FileNotFoundError:
                print_error(f"Folder not found: {folder}")
                print("  Make sure the path is correct and try again.")
                continue
            except NotADirectoryError:
                print_error("That path is a FILE, not a FOLDER.")
                continue

            if not files:
                print_info("No files found in that folder. (Sub-folders are not scanned.)")
                continue

            # Step 3: Categorize
            print_scan_summary(files)
            categories = load_categories()
            grouped    = categorize_files(files, categories)
            print_category_preview(grouped)

            # Step 4: Ask where to put organized files
            print()
            print("  Where should organized files go?")
            print(f"  [1]  Same folder (creates sub-folders inside: {folder})")
            print("  [2]  Different folder (you choose)")
            print()
            dest_choice = ask("  👉 Choice (1/2): ")

            if dest_choice == "2":
                dest = ask("  📂 Destination folder path: ").strip('"').strip("'")
                if not dest:
                    print_error("No destination entered.")
                    continue
            else:
                dest = folder  # organize in-place

            # Step 5: Dry run first
            print()
            print_info("Running DRY RUN first (no files moved yet)...")
            dry_result = organize_files(dest, grouped, dry_run=True)
            print_result(dry_result)

            # Step 6: Confirm and actually move
            print()
            go = ask("  🚀 Move files now? (yes/no): ").lower()
            if go != "yes":
                print_info("Cancelled. No files were moved.")
                continue

            real_result = organize_files(dest, grouped, dry_run=False)
            print_result(real_result)

            # Step 7: Save undo log
            if real_result["move_log"]:
                save_undo_log(real_result["move_log"])
                print_info("Undo log saved. Run again and choose option 2 to undo.")

        else:
            print_error("Invalid choice. Please enter 0, 1, or 2.")


if __name__ == "__main__":
    try:
        run_organizer()
    except KeyboardInterrupt:
        print("\n\n  👋 Interrupted. No changes were made.\n")
        sys.exit(0)
    