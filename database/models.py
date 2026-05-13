from database.db import get_connection
from utils import get_logger

logger = get_logger(__name__)


# ── Create Users Table ────────────────────────
def create_users_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            email      TEXT UNIQUE NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    logger.info("users table ready")


# ── Create Study Plans Table ──────────────────
def create_study_plans_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            title      TEXT NOT NULL,
            subjects   TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date   TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()
    logger.info("study_plans table ready")


# ── Create Tasks Table ────────────────────────
def create_tasks_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id        INTEGER NOT NULL,
            subject        TEXT NOT NULL,
            description    TEXT NOT NULL,
            scheduled_date TEXT NOT NULL,
            is_done        INTEGER DEFAULT 0,
            FOREIGN KEY (plan_id) REFERENCES study_plans(id)
        )
    """)
    conn.commit()
    conn.close()
    logger.info("tasks table ready")


# ── Create Performance Table ──────────────────
def create_performance_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            subject    TEXT NOT NULL,
            score      REAL NOT NULL,
            max_score  REAL NOT NULL,
            exam_date  TEXT NOT NULL,
            notes      TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()
    logger.info("performance table ready")


# ── Create Default User ───────────────────────
def create_default_user():
    """
    Creates a default student user if none exists.
    Ensures user_id=1 always exists in the app.
    """
    conn = get_connection()
    cursor = conn.execute(
        "SELECT id FROM users WHERE id = 1"
    )
    user = cursor.fetchone()

    if not user:
        conn.execute("""
            INSERT INTO users (id, name, email)
            VALUES (1, 'Student', 'student@example.com')
        """)
        conn.commit()
        logger.info("Default user created ✓")
    else:
        logger.info("Default user already exists ✓")

    conn.close()


# ── Initialize All Tables ─────────────────────
def init_db():
    """
    Call this once at app startup.
    Creates all tables and default user.
    """
    logger.info("Initializing database...")
    create_users_table()
    create_study_plans_table()
    create_tasks_table()
    create_performance_table()
    create_default_user()
    logger.info("Database ready ✓")


if __name__ == "__main__":
    init_db()