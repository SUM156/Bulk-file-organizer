# reporter.py
"""
reporter.py  —  Prints beautiful colored reports to the terminal.

Used to show:
  - Dry run preview (what WILL happen)
  - Final organize summary (what DID happen)
  - Undo summary
"""
from typing import Dict, List


# ── ANSI Colors ────────────────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    RED    = "\033[91m"
    GRAY   = "\033[90m"
    BLUE   = "\033[94m"
    PURPLE = "\033[95m"


def _line(char="─", width=54):
    print(C.GRAY + char * width + C.RESET)


def print_banner():
    """Print the app welcome banner."""
    print(C.CYAN + C.BOLD + """
╔══════════════════════════════════════════════════╗
║      📁  Bulk File Organizer  📁                 ║
║      Day 2 of 60 · Python Portfolio              ║
╚══════════════════════════════════════════════════╝
""" + C.RESET)


def print_scan_summary(files: list):
    """Show how many files were found in the scan."""
    print()
    print(C.CYAN + C.BOLD + "  🔍 SCAN RESULTS" + C.RESET)
    _line()
    print(f"  {C.GRAY}Total files found :{C.RESET} {C.BOLD}{len(files)}{C.RESET}")

    if files:
        total_kb = sum(f["size_kb"] for f in files)
        total_mb = round(total_kb / 1024, 2)
        print(f"  {C.GRAY}Total size        :{C.RESET} {C.YELLOW}{total_mb} MB{C.RESET}")

        # Show extension breakdown
        ext_count: Dict[str, int] = {}
        for f in files:
            ext = f["extension"] or "no extension"
            ext_count[ext] = ext_count.get(ext, 0) + 1

        print(f"  {C.GRAY}File types found  :{C.RESET}")
        for ext, count in sorted(ext_count.items(), key=lambda x: -x[1])[:8]:
            bar = "█" * min(count, 20)
            print(f"    {C.CYAN}{ext:<12}{C.RESET} {C.GREEN}{bar}{C.RESET} {count}")
    _line()


def print_category_preview(grouped: Dict[str, List[dict]]):
    """Show which files will go into which folders."""
    print()
    print(C.CYAN + C.BOLD + "  📋 ORGANIZE PLAN" + C.RESET)
    _line()

    category_icons = {
        "Images":        "🖼️ ",
        "Videos":        "🎬",
        "Audio":         "🎵",
        "Documents":     "📄",
        "Spreadsheets":  "📊",
        "Presentations": "📑",
        "Code":          "💻",
        "Archives":      "📦",
        "Executables":   "⚙️ ",
        "Fonts":         "🔤",
        "Ebooks":        "📚",
        "Others":        "📁",
    }

    for category, files in sorted(grouped.items()):
        icon = category_icons.get(category, "📁")
        print(f"  {icon}  {C.BOLD}{category:<16}{C.RESET}  "
              f"{C.GREEN}{len(files)} file(s){C.RESET}")
        # Show first 3 filenames as preview
        for f in files[:3]:
            print(f"       {C.GRAY}↳ {f['name']}{C.RESET}")
        if len(files) > 3:
            print(f"       {C.GRAY}↳ ... and {len(files) - 3} more{C.RESET}")

    _line()
    total = sum(len(v) for v in grouped.values())
    print(f"  {C.GRAY}Total to organize : {C.RESET}{C.BOLD}{total} files into "
          f"{len(grouped)} folders{C.RESET}")
    _line()


def print_result(result: Dict):
    """Show the final summary after organizing."""
    print()
    mode = "DRY RUN PREVIEW" if result["dry_run"] else "ORGANIZE COMPLETE"
    color = C.YELLOW if result["dry_run"] else C.GREEN

    print(color + C.BOLD + f"  ✅  {mode}" + C.RESET)
    _line()
    print(f"  {C.GRAY}Files moved   :{C.RESET} {C.GREEN}{result['moved']}{C.RESET}")
    print(f"  {C.GRAY}Files skipped :{C.RESET} {C.YELLOW}{result['skipped']}{C.RESET}")
    print(f"  {C.GRAY}Errors        :{C.RESET} "
          f"{(C.RED if result['errors'] > 0 else C.GRAY)}{result['errors']}{C.RESET}")

    if result["dry_run"]:
        print()
        print(C.YELLOW + "  ℹ️  This was a DRY RUN — no files were moved." + C.RESET)
        print(C.YELLOW + "     Run again and choose 'Yes' to actually organize." + C.RESET)
    else:
        print()
        print(C.GREEN + "  🎉  Your files are now organized!" + C.RESET)
        print(C.GRAY  + "     Check the target folder to see the results." + C.RESET)
        print(C.GRAY  + "     Run again and choose 'Undo' to reverse." + C.RESET)
    _line()


def print_undo_result(result: Dict):
    """Show undo summary."""
    print()
    print(C.CYAN + C.BOLD + "  🔄  UNDO COMPLETE" + C.RESET)
    _line()
    print(f"  {C.GRAY}Files restored :{C.RESET} {C.GREEN}{result['restored']}{C.RESET}")
    print(f"  {C.GRAY}Failed         :{C.RESET} "
          f"{(C.RED if result['failed'] > 0 else C.GRAY)}{result['failed']}{C.RESET}")
    _line()


def print_error(msg: str):
    print(C.RED + C.BOLD + f"\n  ❌  {msg}" + C.RESET)


def print_success(msg: str):
    print(C.GREEN + C.BOLD + f"\n  ✅  {msg}" + C.RESET)


def print_info(msg: str):
    print(C.BLUE + f"\n  ℹ️   {msg}" + C.RESET)