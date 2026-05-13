from openai import OpenAI
from database.db import get_connection
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, LLM_MODEL
from utils import get_logger, today_str, now_str

logger = get_logger(__name__)


# ── LLM Client ────────────────────────────────
def get_llm_client() -> OpenAI:
    """Returns OpenRouter LLM client."""
    return OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL
    )


# ── Build Planner Prompt ──────────────────────
def build_planner_prompt(
    subjects: list[str],
    days: int,
    hours_per_day: int,
    goal: str = ""
) -> str:
    """
    Builds a prompt asking LLM to generate
    a study schedule.

    Args:
        subjects:      List of subjects to study
        days:          Number of days to plan for
        hours_per_day: Study hours available per day
        goal:          Optional exam or goal description

    Returns:
        Complete prompt string
    """
    subjects_str = ", ".join(subjects)
    goal_line = f"Goal: {goal}" if goal else ""

    prompt = f"""You are a smart academic study planner.
Create a detailed day-by-day study schedule for a student.

Details:
- Subjects: {subjects_str}
- Number of days: {days}
- Study hours per day: {hours_per_day}
{goal_line}

Rules:
- Distribute subjects evenly across days
- Mix subjects to avoid burnout
- Include short breaks
- Be specific about topics for each session
- Format each day clearly as:
  Day 1 (Date):
  - Subject: Topic to study
  - Subject: Topic to study

Start the schedule from today: {today_str()}
"""
    return prompt


# ── Generate Plan with LLM ────────────────────
def generate_plan(
    subjects: list[str],
    days: int,
    hours_per_day: int,
    goal: str = ""
) -> str:
    """
    Sends prompt to LLM and returns
    the generated study schedule.

    Args:
        subjects:      List of subjects
        days:          Number of study days
        hours_per_day: Hours available per day
        goal:          Optional goal/exam description

    Returns:
        Study schedule as formatted string
    """
    client = get_llm_client()
    prompt = build_planner_prompt(subjects, days, hours_per_day, goal)

    logger.info(f"Generating study plan for {len(subjects)} subjects over {days} days")

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=2000,
        temperature=0.7
    )

    plan_text = response.choices[0].message.content
    logger.info("Study plan generated successfully")
    return plan_text


# ── Save Plan to SQLite ───────────────────────
def save_plan(
    user_id: int,
    title: str,
    subjects: list[str],
    days: int,
    plan_text: str
) -> int:
    """
    Saves generated study plan to SQLite database.

    Args:
        user_id:    ID of the student
        title:      Plan title
        subjects:   List of subjects
        days:       Number of study days
        plan_text:  Generated plan content

    Returns:
        ID of the saved plan
    """
    conn = get_connection()

    # Calculate end date
    from datetime import datetime, timedelta
    start = datetime.now()
    end = start + timedelta(days=days)

    cursor = conn.execute("""
        INSERT INTO study_plans
            (user_id, title, subjects, start_date, end_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        title,
        ", ".join(subjects),
        start.strftime("%Y-%m-%d"),
        end.strftime("%Y-%m-%d")
    ))

    plan_id = cursor.lastrowid
    conn.commit()
    conn.close()

    logger.info(f"Plan saved with ID: {plan_id}")
    return plan_id


# ── Get All Plans for User ────────────────────
def get_user_plans(user_id: int) -> list:
    """
    Retrieves all study plans for a student.

    Args:
        user_id: ID of the student

    Returns:
        List of study plan records
    """
    conn = get_connection()
    cursor = conn.execute("""
        SELECT * FROM study_plans
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    plans = cursor.fetchall()
    conn.close()
    return plans


# ── Full Planner Pipeline ─────────────────────
def create_study_plan(
    user_id: int,
    title: str,
    subjects: list[str],
    days: int,
    hours_per_day: int,
    goal: str = ""
) -> dict:
    """
    Full pipeline: inputs → LLM → save → return

    Args:
        user_id:       Student ID
        title:         Plan title
        subjects:      List of subjects
        days:          Number of study days
        hours_per_day: Hours per day
        goal:          Optional goal description

    Returns:
        Dictionary with plan_id and plan_text
    """
    # Step 1 — Generate plan with LLM
    plan_text = generate_plan(subjects, days, hours_per_day, goal)

    # Step 2 — Save to database
    plan_id = save_plan(user_id, title, subjects, days, plan_text)

    return {
        "plan_id": plan_id,
        "plan_text": plan_text,
        "subjects": subjects,
        "days": days
    }


if __name__ == "__main__":
    print("Testing Study Planner...")
    print("=" * 50)

    result = create_study_plan(
        user_id=1,
        title="My Exam Prep Plan",
        subjects=["Math", "Science", "History"],
        days=5,
        hours_per_day=2,
        goal="Prepare for mid-term exams"
    )

    print(f"\nPlan ID: {result['plan_id']}")
    print(f"\nGenerated Plan:\n")
    print(result['plan_text'])
    print("\nStudy Planner test passed ✓")