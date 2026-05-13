import streamlit as st
import pandas as pd

from tracker.performance import (
    add_score,
    get_scores,
    get_performance_summary,
    get_grade
)


def show_tracker():

    st.title("Performance Tracker")
    st.markdown(
        "Track and analyze your academic performance"
    )

    st.markdown("---")

    # ── Add Score Section ───────────────────
    st.markdown("## Add New Score")

    with st.form("score_form"):

        col1, col2 = st.columns(2)

        with col1:

            subject = st.text_input(
                "Subject",
                placeholder="Mathematics"
            )

            score = st.number_input(
                "Score Obtained",
                min_value=0.0,
                max_value=1000.0,
                value=0.0
            )

        with col2:

            max_score = st.number_input(
                "Maximum Score",
                min_value=1.0,
                max_value=1000.0,
                value=100.0
            )

            exam_date = st.date_input(
                "Exam Date"
            )

        notes = st.text_input(
            "Notes (Optional)",
            placeholder="Semester examination"
        )

        submitted = st.form_submit_button(
            "Save Score",
            use_container_width=True
        )

    # ── Save Score ──────────────────────────
    if submitted:

        if not subject.strip():

            st.error(
                "Please enter a subject name."
            )

            return

        add_score(
            user_id=1,
            subject=subject,
            score=score,
            max_score=max_score,
            exam_date=str(exam_date),
            notes=notes
        )

        st.success(
            f"Score saved successfully for {subject}."
        )

    st.markdown("---")

    # ── Performance Summary ─────────────────
    st.markdown("## Performance Summary")

    summary = get_performance_summary(
        user_id=1
    )

    if summary:

        for item in summary:

            grade = get_grade(
                item["avg_percentage"]
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Subject",
                item["subject"]
            )

            col2.metric(
                "Average",
                f"{item['avg_percentage']}%"
            )

            col3.metric(
                "Grade",
                grade
            )

            col4.metric(
                "Exams",
                item["total_exams"]
            )

        st.markdown("---")

    else:

        st.info(
            "No performance data available yet."
        )

    # ── All Scores Table ────────────────────
    st.markdown("## All Scores")

    scores = get_scores(user_id=1)

    if scores:

        df = pd.DataFrame(scores)

        df["percentage"] = (
            df["score"] /
            df["max_score"] * 100
        ).round(1)

        df["grade"] = df[
            "percentage"
        ].apply(get_grade)

        st.dataframe(
            df[
                [
                    "subject",
                    "score",
                    "max_score",
                    "percentage",
                    "grade",
                    "exam_date",
                    "notes"
                ]
            ],
            use_container_width=True
        )

    else:

        st.info(
            "No scores available. "
            "Add your first score above."
        )