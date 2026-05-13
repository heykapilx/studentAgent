from database.db import get_connection
from utils import get_logger, today_str

logger = get_logger(__name__)


# ── Add Score ─────────────────────────────────
def add_score(
    user_id: int,
    subject: str,
    score: float,
    max_score: float,
    exam_date: str = None,
    notes: str = ""
) -> int:
    """
    Saves a new exam score to the database.

    Args:
        user_id:   Student ID
        subject:   Subject name
        score:     Marks obtained
        max_score: Total marks possible
        exam_date: Date of exam (defaults to today)
        notes:     Optional notes about the exam

    Returns:
        ID of the saved record
    """
    if exam_date is None:
        exam_date = today_str()

    conn = get_connection()
    cursor = conn.execute("""
        INSERT INTO performance
            (user_id, subject, score, max_score, exam_date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, subject, score, max_score, exam_date, notes))

    record_id = cursor.lastrowid
    conn.commit()
    conn.close()

    percentage = (score / max_score) * 100
    logger.info(f"Score saved: {subject} {score}/{max_score} ({percentage:.1f}%)")
    return record_id


# ── Get All Scores for User ───────────────────
def get_scores(user_id: int) -> list:
    """
    Gets all exam scores for a student.

    Args:
        user_id: Student ID

    Returns:
        List of all score records
    """
    conn = get_connection()
    cursor = conn.execute("""
        SELECT * FROM performance
        WHERE user_id = ?
        ORDER BY exam_date DESC
    """, (user_id,))

    scores = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return scores


# ── Get Subject Average ───────────────────────
def get_subject_average(user_id: int, subject: str) -> dict:
    """
    Calculates average percentage for one subject.

    Args:
        user_id: Student ID
        subject: Subject name

    Returns:
        Dictionary with average stats
    """
    conn = get_connection()
    cursor = conn.execute("""
        SELECT
            subject,
            COUNT(*) as total_exams,
            AVG(score) as avg_score,
            AVG(max_score) as avg_max,
            MAX(score) as best_score,
            MIN(score) as lowest_score
        FROM performance
        WHERE user_id = ? AND subject = ?
        GROUP BY subject
    """, (user_id, subject))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return {}

    row = dict(row)
    row["avg_percentage"] = (row["avg_score"] / row["avg_max"]) * 100
    return row


# ── Get Full Summary ──────────────────────────
def get_performance_summary(user_id: int) -> list:
    """
    Gets performance summary for ALL subjects.

    Args:
        user_id: Student ID

    Returns:
        List of subject summaries with averages
    """
    conn = get_connection()
    cursor = conn.execute("""
        SELECT
            subject,
            COUNT(*) as total_exams,
            AVG(score) as avg_score,
            AVG(max_score) as avg_max,
            MAX(score) as best_score,
            MIN(score) as lowest_score
        FROM performance
        WHERE user_id = ?
        GROUP BY subject
        ORDER BY subject
    """, (user_id,))

    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()

    # Add percentage to each row
    for row in rows:
        row["avg_percentage"] = round(
            (row["avg_score"] / row["avg_max"]) * 100, 1
        )

    return rows


# ── Get Grade Letter ──────────────────────────
def get_grade(percentage: float) -> str:
    """
    Converts percentage to grade letter.

    Args:
        percentage: Score percentage

    Returns:
        Grade letter A/B/C/D/F
    """
    if percentage >= 90:
        return "A"
    elif percentage >= 80:
        return "B"
    elif percentage >= 70:
        return "C"
    elif percentage >= 60:
        return "D"
    else:
        return "F"


if __name__ == "__main__":
    print("Testing Performance Tracker...")
    print("=" * 50)

    # Add test scores
    add_score(1, "Math", 85, 100, "2026-05-01", "Mid-term exam")
    add_score(1, "Math", 90, 100, "2026-05-03", "Unit test")
    add_score(1, "Science", 78, 100, "2026-05-02", "Chapter test")
    add_score(1, "History", 92, 100, "2026-05-04", "Final exam")

    print("\n📊 All Scores:")
    scores = get_scores(1)
    for s in scores:
        pct = (s["score"] / s["max_score"]) * 100
        grade = get_grade(pct)
        print(f"  {s['subject']}: {s['score']}/{s['max_score']} "
              f"({pct:.1f}%) — Grade: {grade}")

    print("\n📈 Subject Averages:")
    summary = get_performance_summary(1)
    for s in summary:
        grade = get_grade(s["avg_percentage"])
        print(f"  {s['subject']}: {s['avg_percentage']}% "
              f"— Grade: {grade} "
              f"— Exams: {s['total_exams']}")

    print("\nPerformance Tracker test passed ✓")