import streamlit as st
from planner.study_planner import create_study_plan


def show_planner():
    st.title("Study Planner")
    st.markdown("Generate a personalized AI study schedule")
    st.markdown("---")

    with st.form("planner_form"):

        title = st.text_input(
            "Plan Title",
            placeholder="My Exam Preparation"
        )

        subjects_input = st.text_input(
            "Subjects (comma separated)",
            placeholder="Math, Science, History"
        )

        col1, col2 = st.columns(2)

        with col1:
            days = st.slider(
                "Number of Study Days",
                min_value=1,
                max_value=30,
                value=7
            )

        with col2:
            hours = st.slider(
                "Hours per Day",
                min_value=1,
                max_value=12,
                value=2
            )

        goal = st.text_input(
            "Goal (Optional)",
            placeholder="Prepare for semester exams"
        )

        submitted = st.form_submit_button(
            "Generate Plan",
            use_container_width=True
        )

    if submitted:

        if not title.strip():
            st.error("Please enter a plan title.")
            return

        if not subjects_input.strip():
            st.error("Please enter at least one subject.")
            return

        subjects = [
            subject.strip()
            for subject in subjects_input.split(",")
            if subject.strip()
        ]

        with st.spinner("Generating study plan..."):

            result = create_study_plan(
                user_id=1,
                title=title,
                subjects=subjects,
                days=days,
                hours_per_day=hours,
                goal=goal
            )

        st.success("Study plan generated successfully.")

        st.markdown("---")
        st.markdown("## Your Study Plan")

        st.markdown(result["plan_text"])