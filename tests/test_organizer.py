# test_organizer.py
"""
test_organizer.py
==================
Unit tests for Bulk File Organizer.

Run with:
    python -m pytest tests/ -v

Covers:
  - scanner.py     : scanning folders, handling errors
  - categorizer.py : mapping extensions to categories
  - mover.py       : moving files, dry run, conflicts, undo
"""

import os
import json
import shutil
import pytest
from pathlib import Path

from src.scanner import scan_folder
from src.categorizer import load_categories, get_category, categorize_files
from src.mover import organize_files, undo_organize, _resolve_conflict


# ─────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def test_folder(tmp_path):
    """Create a temporary folder with sample files for testing."""
    folder = tmp_path / "test_downloads"
    folder.mkdir()

    # Create sample files of different types
    (folder / "photo.jpg").write_text("fake image data")
    (folder / "document.pdf").write_text("fake pdf data")
    (folder / "song.mp3").write_text("fake audio data")
    (folder / "script.py").write_text("print('hello')")
    (folder / "unknown.xyz").write_text("unknown file type")
    (folder / ".hidden_file").write_text("should be skipped")

    return folder


@pytest.fixture
def sample_categories():
    """A small categories dict for testing (doesn't need the JSON file)."""
    return {
        "Images": [".jpg", ".png"],
        "Documents": [".pdf", ".docx"],
        "Audio": [".mp3", ".wav"],
        "Code": [".py", ".js"],
    }


# ─────────────────────────────────────────────
# 1. Scanner Tests
# ─────────────────────────────────────────────

class TestScanner:

    def test_scan_returns_correct_count(self, test_folder):
        """Scanner should find 5 files (6 created minus 1 hidden)."""
        files = scan_folder(str(test_folder))
        assert len(files) == 5

    def test_scan_skips_hidden_files(self, test_folder):
        """Files starting with '.' should be skipped."""
        files = scan_folder(str(test_folder))
        names = [f["name"] for f in files]
        assert ".hidden_file" not in names

    def test_scan_returns_correct_extensions(self, test_folder):
        """Each file should have correct lowercase extension."""
        files = scan_folder(str(test_folder))
        extensions = {f["extension"] for f in files}
        assert ".jpg" in extensions
        assert ".pdf" in extensions
        assert ".py" in extensions

    def test_scan_includes_full_path(self, test_folder):
        """Each file dict should include a usable full_path."""
        files = scan_folder(str(test_folder))
        for f in files:
            assert os.path.exists(f["full_path"])

    def test_scan_includes_size(self, test_folder):
        """Each file dict should include size_kb as a number."""
        files = scan_folder(str(test_folder))
        for f in files:
            assert isinstance(f["size_kb"], (int, float))
            assert f["size_kb"] >= 0

    def test_scan_nonexistent_folder_raises(self):
        """Scanning a non-existent folder should raise FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            scan_folder("/this/path/does/not/exist/anywhere")

    def test_scan_file_path_raises_not_a_directory(self, test_folder):
        """Scanning a FILE (not folder) should raise NotADirectoryError."""
        file_path = test_folder / "photo.jpg"
        with pytest.raises(NotADirectoryError):
            scan_folder(str(file_path))

    def test_scan_empty_folder_returns_empty_list(self, tmp_path):
        """Scanning an empty folder should return an empty list."""
        empty = tmp_path / "empty_folder"
        empty.mkdir()
        files = scan_folder(str(empty))
        assert files == []

    def test_scan_ignores_subfolders(self, test_folder):
        """Scanner should NOT include sub-folders, only files."""
        subfolder = test_folder / "a_subfolder"
        subfolder.mkdir()
        files = scan_folder(str(test_folder))
        names = [f["name"] for f in files]
        assert "a_subfolder" not in names


# ─────────────────────────────────────────────
# 2. Categorizer Tests
# ─────────────────────────────────────────────

class TestCategorizer:

    def test_load_categories_returns_dict(self):
        """load_categories() should load the real config file."""
        categories = load_categories()
        assert isinstance(categories, dict)
        assert "Images" in categories
        assert "Documents" in categories

    def test_get_category_known_extension(self, sample_categories):
        """A known extension should return its correct category."""
        assert get_category(".jpg", sample_categories) == "Images"
        assert get_category(".pdf", sample_categories) == "Documents"
        assert get_category(".py",  sample_categories) == "Code"

    def test_get_category_unknown_extension(self, sample_categories):
        """An unknown extension should return 'Others'."""
        assert get_category(".xyz", sample_categories) == "Others"

    def test_get_category_empty_extension(self, sample_categories):
        """A file with no extension should return 'Others'."""
        assert get_category("", sample_categories) == "Others"

    def test_get_category_case_insensitive(self, sample_categories):
        """Extension matching should be case-insensitive."""
        assert get_category(".JPG", sample_categories) == "Images"
        assert get_category(".Pdf", sample_categories) == "Documents"

    def test_categorize_files_groups_correctly(self, sample_categories):
        """categorize_files() should group files by category."""
        files = [
            {"name": "a.jpg", "extension": ".jpg", "full_path": "/a.jpg", "size_kb": 10},
            {"name": "b.pdf", "extension": ".pdf", "full_path": "/b.pdf", "size_kb": 20},
            {"name": "c.png", "extension": ".png", "full_path": "/c.png", "size_kb": 30},
        ]
        grouped = categorize_files(files, sample_categories)
        assert len(grouped["Images"]) == 2     # a.jpg and c.png
        assert len(grouped["Documents"]) == 1  # b.pdf

    def test_categorize_files_unknown_goes_to_others(self, sample_categories):
        """Files with unknown extensions should go to 'Others'."""
        files = [
            {"name": "z.xyz", "extension": ".xyz", "full_path": "/z.xyz", "size_kb": 5},
        ]
        grouped = categorize_files(files, sample_categories)
        assert "Others" in grouped
        assert len(grouped["Others"]) == 1

    def test_categorize_empty_list(self, sample_categories):
        """Categorizing an empty file list should return empty dict."""
        grouped = categorize_files([], sample_categories)
        assert grouped == {}


# ─────────────────────────────────────────────
# 3. Mover Tests
# ─────────────────────────────────────────────

class TestMover:

    def test_dry_run_does_not_move_files(self, test_folder, sample_categories):
        """Dry run should NOT actually move any files."""
        from src.scanner import scan_folder
        files = scan_folder(str(test_folder))
        grouped = categorize_files(files, sample_categories)

        result = organize_files(str(test_folder), grouped, dry_run=True)

        assert result["dry_run"] is True
        # Original files should still be in place
        assert (test_folder / "photo.jpg").exists()
        assert (test_folder / "document.pdf").exists()

    def test_real_run_moves_files(self, test_folder, sample_categories):
        """A real run should move files into category sub-folders."""
        from src.scanner import scan_folder
        files = scan_folder(str(test_folder))
        grouped = categorize_files(files, sample_categories)

        result = organize_files(str(test_folder), grouped, dry_run=False)

        assert result["moved"] > 0
        assert result["dry_run"] is False
        # File should now exist inside Images/ sub-folder
        assert (test_folder / "Images" / "photo.jpg").exists()
        # Original location should be empty now
        assert not (test_folder / "photo.jpg").exists()

    def test_creates_category_folders(self, test_folder, sample_categories):
        """organize_files() should create category sub-folders."""
        from src.scanner import scan_folder
        files = scan_folder(str(test_folder))
        grouped = categorize_files(files, sample_categories)

        organize_files(str(test_folder), grouped, dry_run=False)

        assert (test_folder / "Images").is_dir()
        assert (test_folder / "Documents").is_dir()
        assert (test_folder / "Audio").is_dir()

    def test_resolve_conflict_renames_duplicate(self, tmp_path):
        """_resolve_conflict should rename file if destination exists."""
        existing = tmp_path / "photo.jpg"
        existing.write_text("existing file")

        new_path = _resolve_conflict(existing)

        assert new_path != existing
        assert new_path.name == "photo (1).jpg"

    def test_resolve_conflict_no_change_if_free(self, tmp_path):
        """_resolve_conflict should return same path if no conflict."""
        free_path = tmp_path / "newfile.jpg"
        result = _resolve_conflict(free_path)
        assert result == free_path

    def test_undo_restores_files(self, test_folder, sample_categories):
        """undo_organize() should move files back to original location."""
        from src.scanner import scan_folder
        files = scan_folder(str(test_folder))
        grouped = categorize_files(files, sample_categories)

        result = organize_files(str(test_folder), grouped, dry_run=False)
        assert (test_folder / "Images" / "photo.jpg").exists()

        undo_result = undo_organize(result["move_log"])

        assert undo_result["restored"] > 0
        # File should be back in original location
        assert (test_folder / "photo.jpg").exists()

    def test_organize_empty_grouped_does_nothing(self, test_folder):
        """Organizing with empty grouped dict should move 0 files."""
        result = organize_files(str(test_folder), {}, dry_run=False)
        assert result["moved"] == 0
        assert result["errors"] == 0
        