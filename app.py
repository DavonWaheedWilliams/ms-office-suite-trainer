from app_paths import ensure_app_dirs
import streamlit as st
from database import init_db, seed_assignments, get_user_by_id
from extensions import ASSIGNMENTS
from auth import register_user, login_user
from styles import apply_styles, hero
from skill_lab import render_skill_lab
# OFFICE_TRAINER_2026_UPGRADE
from ui import (
    render_dashboard,
    render_course_page,
    render_quiz_page,
    render_final_exam,
    render_assignments,
    render_resources,
    render_capstone_page,
    render_admin_dashboard,
    render_admin_content,
)

ensure_app_dirs()

st.set_page_config(
    page_title="MS Office Suite Proficiency Trainer",
    page_icon="MS",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()
init_db()
seed_assignments(ASSIGNMENTS)

if "user" not in st.session_state:
    st.session_state.user = None


def logout():
    st.session_state.user = None
    st.rerun()


def auth_screen():
    hero(
        "MS Office Suite Proficiency Trainer",
        "A complete workplace-readiness platform for Word, Excel, PowerPoint, Outlook, Teams, OneDrive, Access, assignments, final exam, and certificates."
    )

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown(
            """
            <div class="glass-card">
                <h3>What this app now includes</h3>
                <p>Structured lessons, 30-question quizzes, a 100-question final exam, hands-on assignments, upload grading, notes, bookmarks, templates, glossary, admin dashboard, progress reports, and certificates.</p>
                <span class="skill-pill">Role-based login</span>
                <span class="skill-pill">Admin dashboard</span>
                <span class="skill-pill">Assignments</span>
                <span class="skill-pill">Final exam</span>
                <span class="skill-pill">Certificates</span>
                <span class="skill-pill">Templates</span>
                <span class="skill-pill">Reports</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        tab_login, tab_register = st.tabs(["Login", "Create Account"])

        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login")

            if submitted:
                user, message = login_user(email, password)
                if user:
                    st.session_state.user = dict(user)
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        with tab_register:
            st.info("New accounts start as Learners. The first administrator needs the private setup code configured by the site owner.")
            with st.form("register_form"):
                full_name = st.text_input("Full Name")
                reg_email = st.text_input("Email Address")
                reg_password = st.text_input("Password", type="password")
                admin_setup_code = st.text_input("Administrator setup code (optional)", type="password")
                submitted = st.form_submit_button("Create Account")

            if submitted:
                ok, message = register_user(full_name, reg_email, reg_password, admin_setup_code=admin_setup_code)
                if ok:
                    st.success(message)
                else:
                    st.error(message)


def main_app():
    # Refresh privileges on each rerun, including role revocations and deleted accounts.
    fresh = get_user_by_id(st.session_state.user["id"])
    if fresh is None:
        st.session_state.user = None
        st.rerun()
        return
    user = dict(fresh)
    st.session_state.user = user
    role = user.get("role", "learner")

    with st.sidebar:
        st.markdown("### MS Office Trainer")
        st.markdown(f"Signed in as **{user['full_name']}**")
        st.markdown(f"Role: **{role}**")

        pages = [
            "Dashboard",
            "Course Modules",
            "Skills Lab",
            "Quizzes",
            "Assignments",
            "Final Exam",
            "Resources",
            "Capstone",
            "Instructor Guide"
        ]

        if role in ["admin", "instructor"]:
            pages.insert(1, "Admin Dashboard")

        page = st.radio("Navigation", pages)

        st.divider()
        if st.button("Logout"):
            logout()

    if page == "Dashboard":
        render_dashboard(user)
    elif page == "Admin Dashboard":
        render_admin_dashboard(user)
    elif page == "Course Modules":
        render_course_page(user)
    elif page == "Skills Lab":
        render_skill_lab(user)
    elif page == "Quizzes":
        render_quiz_page(user)
    elif page == "Assignments":
        render_assignments(user)
    elif page == "Final Exam":
        render_final_exam(user)
    elif page == "Resources":
        render_resources(user)
    elif page == "Capstone":
        render_capstone_page(user)
    elif page == "Instructor Guide":
        render_admin_content()


if st.session_state.user:
    main_app()
else:
    auth_screen()
