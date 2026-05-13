import os
import logging
from datetime import datetime


# ── Logger ────────────────────────────────────
def get_logger(name: str) -> logging.Logger:
    """Returns a formatted logger for any module."""
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger


# ── Folder helper ─────────────────────────────
def ensure_dir(path: str) -> str:
    """Creates a folder if it doesn't exist."""
    os.makedirs(path, exist_ok=True)
    return path


# ── Text helper ───────────────────────────────
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    Splits long text into overlapping chunks for RAG.
    
    Example:
        chunk_size = 500 characters
        overlap    = 50  characters shared between chunks
    """
    chunks = []
    start = 0
    text = text.strip()

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


# ── Date helpers ──────────────────────────────
def today_str() -> str:
    """Returns today as YYYY-MM-DD"""
    return datetime.now().strftime("%Y-%m-%d")


def now_str() -> str:
    """Returns current datetime as YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")