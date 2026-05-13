import sqlite3
import os
from config import SQLITE_DB_PATH
from utils import get_logger, ensure_dir

logger = get_logger(__name__)


def get_connection() -> sqlite3.Connection:
    """
    Creates and returns a SQLite database connection.
    Creates the database file automatically if it
    doesn't exist yet.
    """
    # Make sure the database folder exists
    ensure_dir(os.path.dirname(SQLITE_DB_PATH))

    # Connect to SQLite (creates file if not exists)
    conn = sqlite3.connect(SQLITE_DB_PATH)

    # Return rows as dictionaries instead of tuples
    conn.row_factory = sqlite3.Row

    logger.info(f"Connected to database: {SQLITE_DB_PATH}")
    return conn