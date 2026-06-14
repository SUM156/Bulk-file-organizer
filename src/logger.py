# logger.py
"""
logger.py  —  Simple logging setup for Bulk File Organizer
Every module does:  from src.logger import get_logger
                    log = get_logger(__name__)
"""
import logging
import os
from datetime import datetime

LOG_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "organizer.log"
)

def get_logger(name: str) -> logging.Logger:
    """Return a logger that writes to file + console (warnings only)."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # File → full detail
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))

    # Console → warnings only (don't spam the user)
    ch = logging.StreamHandler()
    ch.setLevel(logging.WARNING)
    ch.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger