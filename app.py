import streamlit as st
from database.models import init_db

# ── Page Config ─────────────────────────────
st.set_page_config(
    page_title="Student Personal Agent",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Initialize Database ─────────────────────
init_db()

# ── Navigation Options ──────────────────────
options = [
    "Home",
    "Study Planner",
    "Notes Q&A",
    "Performance Tracker"
]

# ── Initialize Session State ────────────────
if "nav" not in st.session_state:
    st.session_state["nav"] = "Home"

# Fix invalid values
if st.session_state["nav"] not in options:
    st.session_state["nav"] = "Home"

# ── Sidebar ─────────────────────────────────
with st.sidebar:
    st.title("Student Agent")
    st.markdown("---")

    selected = st.radio(
        "Navigate to",
        options,
        index=options.index(st.session_state["nav"])
    )

    if selected != st.session_state["nav"]:
        st.session_state["nav"] = selected
        st.rerun()

    st.markdown("---")
    st.caption("Powered by OpenRouter AI")

# ── Page Routing ────────────────────────────
page = st.session_state["nav"]

if page == "Home":
    from ui.home import show_home
    show_home()

elif page == "Study Planner":
    from ui.planner_ui import show_planner
    show_planner()

elif page == "Notes Q&A":
    from ui.qa_ui import show_qa
    show_qa()

elif page == "Performance Tracker":
    from ui.tracker_ui import show_tracker
    show_tracker()