# 📁 Bulk File Organizer

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Day](https://img.shields.io/badge/Portfolio-Day%202%20of%2060-orange?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-25%2B%20Passing-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-success?style=for-the-badge)

> Automatically organize messy folders (Downloads, Desktop) into clean,
> categorized sub-folders — with **dry-run preview** and **one-click undo**.

---

## 🎯 Problem It Solves

Everyone's Downloads folder eventually becomes chaos — hundreds of photos,
PDFs, videos, and random files mixed together. This tool scans a folder,
groups files by type (Images, Documents, Videos, Code, etc.), and moves
them into neatly organized sub-folders — **safely**, with a preview before
anything happens, and full undo support.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Scan** | Scans any folder and reports file count, types, and total size |
| 🏷️ **11 Categories** | Images, Videos, Audio, Documents, Spreadsheets, Code, Archives, and more |
| 👀 **Dry Run Mode** | Preview exactly what will happen — zero risk |
| 📦 **Safe Moves** | Auto-renames duplicates (`photo (1).jpg`) instead of overwriting |
| 🔄 **One-Click Undo** | Reverse the last organize operation completely |
| ⚙️ **Configurable** | Edit `config/categories.json` to add your own file types |
| 📝 **Logging** | Every action logged to `organizer.log` for troubleshooting |
| 📊 **Visual Reports** | Color-coded terminal output with progress bars |

---

## 🏗️ Architecture

```
User Input (folder path)
        ↓
  scanner.py        ← Scans folder, returns file list + metadata
        ↓
  categorizer.py    ← Maps each file extension → category (via config/categories.json)
        ↓
  mover.py          ← Moves files (dry_run preview OR real move + undo log)
        ↓
  reporter.py       ← Displays colored summary tables to terminal
```

**Data Flow:** `Folder Path → Scan Files → Categorize → Preview → Confirm → Move → Save Undo Log`

---

## 📁 Project Structure

```
bulk-file-organizer/
│
├── 📁 src/
│   ├── __init__.py
│   ├── scanner.py        # Scans folder, returns file info list
│   ├── categorizer.py     # Maps extensions to categories
│   ├── mover.py           # Moves/undoes files safely
│   ├── reporter.py        # Colored terminal output
│   └── logger.py          # Logging setup
│
├── 📁 tests/
│   ├── __init__.py
│   └── test_organizer.py  # 25 unit tests (pytest)
│
├── 📁 config/
│   └── categories.json    # File extension → category mapping (editable!)
│
├── 📁 data/
│   └── sample_files/      # 12 sample files for testing
│
├── main.py                 # Application entry point
├── requirements.txt        # Dependencies (pytest only)
├── .gitignore
└── README.md
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.9 or higher

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/bulk-file-organizer.git
cd bulk-file-organizer

# 2. (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate    # Mac/Linux
venv\Scripts\activate       # Windows

# 3. Install test dependencies (optional)
pip install -r requirements.txt

# 4. Run the app!
python main.py
```

---

## 🎮 Usage

```bash
python main.py
```

```
╔══════════════════════════════════════════════════╗
║      📁  Bulk File Organizer  📁                 ║
║      Day 2 of 60 · Python Portfolio              ║
╚══════════════════════════════════════════════════╝

  What would you like to do?
  [1]  📁  Organize a folder
  [2]  🔄  Undo last organize
  [0]  👋  Exit

  👉 Enter choice (0/1/2): 1

  📂 Folder path: ./data/sample_files
```

### Example Output

```
  🔍 SCAN RESULTS
  ──────────────────────────────────────
  Total files found : 12
  Total size        : 0.45 MB

  📋 ORGANIZE PLAN
  ──────────────────────────────────────
  🖼️   Images           3 file(s)
       ↳ vacation_photo.jpg
       ↳ profile_picture.png
  📄  Documents        2 file(s)
       ↳ meeting_notes.docx
       ↳ ebook_python.pdf
  ...

  🚀 Move files now? (yes/no): yes

  ✅  ORGANIZE COMPLETE
  ──────────────────────────────────────
  Files moved   : 12
  Files skipped : 0
  Errors        : 0

  🎉  Your files are now organized!
```

### Try the Sample Files

A `data/sample_files/` folder with 12 test files (images, PDFs, code,
videos, etc.) is included — perfect for trying the tool risk-free!

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

```
test_organizer.py::TestScanner::test_scan_returns_correct_count PASSED
test_organizer.py::TestCategorizer::test_get_category_known_extension PASSED
test_organizer.py::TestMover::test_undo_restores_files PASSED
...
====== 25 passed in 0.3s ======
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core language |
| **pathlib** | Cross-platform file path handling |
| **shutil** | Safe file moving operations |
| **json** | Configurable categories + undo log |
| **logging** | Activity tracking |
| **pytest** | Unit testing (25 tests) |

---

## 🔮 Future Improvements

- [ ] GUI version with drag-and-drop (Tkinter/PyQt)
- [ ] Schedule automatic organizing (cron/Task Scheduler)
- [ ] Organize by date created (e.g., `2026/June/`)
- [ ] Duplicate file detection (by content hash)
- [ ] Multi-folder batch organizing
- [ ] Cloud storage support (Google Drive, Dropbox)

---

## 📊 Project Scores

| Metric | Score |
|--------|-------|
| Portfolio Value | 7/10 |
| Recruiter Interest | 7/10 |
| Learning Value | 8/10 |
| Code Quality | 9/10 |

---

## 📄 License

MIT License — free to use in your own portfolio!

---

## 🚀 Part of 60-Day Python AI Portfolio Challenge

**Day 2 of 60** — one real-world project every day.

> *"Automate the boring stuff. Build the impressive stuff."*