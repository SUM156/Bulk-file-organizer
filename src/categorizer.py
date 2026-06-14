# categorizer.py
"""
categorizer.py  —  Decides which category folder each file belongs to.

Logic:
  file extension → lookup in categories.json → folder name
  unknown extension → "Others" folder
"""
import json
import os
from typing import Dict, List
from src.logger import get_logger

log = get_logger(__name__)

# Path to categories config file
CATEGORIES_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "config", "categories.json"
)


def load_categories(config_path: str = CATEGORIES_FILE) -> Dict[str, List[str]]:
    """
    Load file extension → category mapping from JSON config.

    Returns:
        Dict like {"Images": [".jpg", ".png", ...], "Videos": [...]}

    Raises:
        FileNotFoundError: If categories.json is missing.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Categories config not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    log.info(f"Loaded {len(data)} categories from config")
    return data


def get_category(extension: str, categories: Dict[str, List[str]]) -> str:
    """
    Find which category folder a file extension belongs to.

    Args:
        extension : File extension like ".jpg" or ".pdf"
        categories: Dict loaded from load_categories()

    Returns:
        Category name like "Images", "Documents", or "Others"

    Examples:
        get_category(".jpg", cats)  → "Images"
        get_category(".xyz", cats)  → "Others"
        get_category("",     cats)  → "Others"
    """
    if not extension:
        return "Others"

    ext = extension.lower()

    for category_name, extensions_list in categories.items():
        if ext in extensions_list:
            return category_name

    return "Others"


def categorize_files(files: list, categories: Dict) -> Dict[str, list]:
    """
    Group a list of scanned files by their category.

    Args:
        files     : List of file dicts from scanner.scan_folder()
        categories: Dict from load_categories()

    Returns:
        Dict like:
        {
          "Images":    [file1, file2, ...],
          "Documents": [file3],
          "Others":    [file4]
        }
        Only categories that have at least 1 file are included.
    """
    grouped: Dict[str, list] = {}

    for file_info in files:
        category = get_category(file_info["extension"], categories)

        if category not in grouped:
            grouped[category] = []

        grouped[category].append(file_info)

    # Log summary
    for cat, cat_files in grouped.items():
        log.debug(f"  {cat}: {len(cat_files)} file(s)")

    log.info(f"Categorized {len(files)} files into {len(grouped)} categories")
    return grouped
