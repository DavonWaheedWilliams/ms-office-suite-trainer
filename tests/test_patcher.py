from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apply_upgrade import patch_app, patch_requirements, patch_progress, replace_once


def test_patcher_refuses_unrecognized_source():
    with pytest.raises(RuntimeError):
        replace_once('original', 'missing', 'replacement', 'sample')


def test_app_patch_compiles_and_is_repeatable():
    original = '''from database import init_db, seed_assignments
from styles import apply_styles, hero

def auth_screen():
    st.info("The first account created becomes the Admin account.")
    with st.form("register_form"):
                reg_password = st.text_input("Password", type="password")
    register_user(full_name, reg_email, reg_password)

def main_app():
    user = st.session_state.user
    role = user.get("role", "learner")
    pages = [
            "Course Modules",
            "Quizzes",
    ]
    if page == "Dashboard":
        render_dashboard(user)
    elif page == "Quizzes":
        render_quiz_page(user)
'''
    upgraded = patch_app(original)
    compile(upgraded, 'app.py', 'exec')
    assert '"Skills Lab"' in upgraded
    assert 'get_user_by_id' in upgraded
    assert patch_app(upgraded) == upgraded


def test_dependencies_added_once():
    a = patch_requirements('streamlit==1.41.1\n')
    assert 'openpyxl==3.1.5' in a
    assert patch_requirements(a) == a
