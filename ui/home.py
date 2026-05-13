import streamlit as st


def show_home():
    st.title("Student Personal Agent")
    st.markdown("### Your AI-powered academic assistant")
    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Study Planner")
        st.write(
            "Generate personalized AI study schedules "
            "based on your subjects and available time."
        )

        if st.button(
            "Go to Planner",
            use_container_width=True
        ):
            st.session_state["nav"] = "Study Planner"
            st.rerun()

    with col2:
        st.markdown("### Notes Q&A")
        st.write(
            "Upload your PDF notes and ask questions. "
            "Get answers directly from your own material."
        )

        if st.button(
            "Go to Q&A",
            use_container_width=True
        ):
            st.session_state["nav"] = "Notes Q&A"
            st.rerun()

    with col3:
        st.markdown("### Performance Tracker")
        st.write(
            "Record your exam scores and track your "
            "academic progress over time."
        )

        if st.button(
            "Go to Tracker",
            use_container_width=True
        ):
            st.session_state["nav"] = "Performance Tracker"
            st.rerun()

    st.markdown("---")

    st.markdown(
        """
        ### How to Use

        1. Open Study Planner to generate schedules  
        2. Upload PDFs in Notes Q&A  
        3. Track marks in Performance Tracker  
        """
    )