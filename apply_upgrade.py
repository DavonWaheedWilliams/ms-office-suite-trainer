"""Apply the November 2026 MS Office Trainer upgrade to a local repository.

Usage: python apply_upgrade.py --repo PATH_TO_EXISTING_MS_OFFICE_REPO
Backups are written to .office_upgrade_backups/. Re-run is safe.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NEW_FILES = ["training_engine.py", "skill_lab.py", "safe_uploads.py", "apply_upgrade.py", "tests/test_training_engine.py", "tests/test_auth_upgrade.py", "tests/test_practice_storage.py", "tests/test_patcher.py", ".github/workflows/tests.yml"]
MARKER = "# OFFICE_TRAINER_2026_UPGRADE"


def replace_once(src: str, before: str, after: str, name: str) -> str:
    n = src.count(before)
    if n != 1:
        raise RuntimeError(f"{name}: expected one anchor, found {n}")
    return src.replace(before, after, 1)


def replace_section(src: str, start: str, finish: str, new_text: str, name: str) -> str:
    a = src.find(start)
    b = src.find(finish, a + len(start))
    if a < 0 or b < 0:
        raise RuntimeError(f"{name}: existing function boundary not found")
    return src[:a] + new_text.rstrip() + "\n\n\n" + src[b:]


def patch_app(s: str) -> str:
    if MARKER in s:
        return s
    s = replace_once(s, "from database import init_db, seed_assignments", "from database import init_db, seed_assignments, get_user_by_id", "app imports")
    s = replace_once(s, "from styles import apply_styles, hero", "from styles import apply_styles, hero\nfrom skill_lab import render_skill_lab\n" + MARKER, "app imports2")
    s = replace_once(s, 'st.info("The first account created becomes the Admin account.")',
        'st.info("New accounts start as Learners. The first administrator needs the private setup code configured by the site owner.")', "registration message")
    s = replace_once(s, 'reg_password = st.text_input("Password", type="password")',
        'reg_password = st.text_input("Password", type="password")\n                admin_setup_code = st.text_input("Administrator setup code (optional)", type="password")', "registration input")
    s = replace_once(s, 'register_user(full_name, reg_email, reg_password)', 'register_user(full_name, reg_email, reg_password, admin_setup_code=admin_setup_code)', "registration action")
    s = replace_once(s, '''    user = st.session_state.user
    role = user.get("role", "learner")''', '''    # Refresh privileges on each rerun, including role revocations and deleted accounts.
    fresh = get_user_by_id(st.session_state.user["id"])
    if fresh is None:
        st.session_state.user = None
        st.rerun()
        return
    user = dict(fresh)
    st.session_state.user = user
    role = user.get("role", "learner")''', "session role refresh")
    s = replace_once(s, '            "Course Modules",\n            "Quizzes",',
        '            "Course Modules",\n            "Skills Lab",\n            "Quizzes",', "lab nav")
    s = replace_once(s, '''    elif page == "Quizzes":
        render_quiz_page(user)''', '''    elif page == "Skills Lab":
        render_skill_lab(user)
    elif page == "Quizzes":
        render_quiz_page(user)''', "lab navigation handler")
    return s


def patch_auth(s: str) -> str:
    if MARKER in s:
        return s
    # Keep verification of the existing 200,000-iteration legacy records.
    return '''"""Password authentication and secure first-administrator setup."""
import os
import hmac
import hashlib
import base64
from database import create_user, get_user_by_email, get_all_users

''' + MARKER + '''
ITERATIONS = 600_000


def hash_password(password):
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${base64.b64encode(salt + key).decode('ascii')}"


def verify_password(password, stored_hash):
    try:
        if stored_hash.startswith("pbkdf2_sha256$"):
            algorithm, iterations, encoded = stored_hash.split("$", 2)
            rounds = int(iterations)
            if rounds < 1 or rounds > 2_000_000:
                return False
        else:
            # Backward compatibility for hashes created in the original trainer.
            encoded = stored_hash
            rounds = 200_000
        raw = base64.b64decode(encoded, validate=True)
        if len(raw) != 48:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), raw[:16], rounds)
        # Old implementation stripped surrounding spaces when storing passwords.
        if hmac.compare_digest(raw[16:], actual):
            return True
        if not stored_hash.startswith("pbkdf2_sha256$"):
            old = hashlib.pbkdf2_hmac("sha256", password.strip().encode("utf-8"), raw[:16], rounds)
            return hmac.compare_digest(raw[16:], old)
        return False
    except (ValueError, TypeError):
        return False


def _bootstrap_token():
    token = os.environ.get("ADMIN_BOOTSTRAP_TOKEN", "")
    try:
        import streamlit as st
        token = st.secrets.get("ADMIN_BOOTSTRAP_TOKEN", token)
    except Exception:
        # Streamlit secrets may be unavailable in local runs.
        pass
    return str(token).strip()


def register_user(full_name, email, password, role="learner", admin_setup_code=""):
    name = full_name.strip()
    email = email.strip().lower()
    if not name:
        return False, "Full name is required."
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    if len(password) < 12:
        return False, "Use a password with at least 12 characters."
    if get_user_by_email(email):
        return False, "An account with this email already exists."
    users = get_all_users()
    has_admin = any(u["role"] == "admin" for u in users)
    code = str(admin_setup_code or "")
    if code:
        token = _bootstrap_token()
        if has_admin:
            return False, "Administrator already configured. Ask an administrator to assign your role."
        if len(token) < 20 or not hmac.compare_digest(code, token):
            return False, "Administrator setup code is invalid or not configured."
        assigned_role = "admin"
    else:
        # Never grant administrator access automatically to a public registration.
        assigned_role = "learner"
    try:
        create_user(name, email, hash_password(password), assigned_role)
    except Exception:
        return False, "Registration failed. Confirm the email is unused and try again."
    return True, ("Administrator account created." if assigned_role == "admin" else "Learner account created.")


def login_user(email, password):
    user = get_user_by_email(email)
    if user is None or not verify_password(password, user["password_hash"]):
        return None, "Email or password is incorrect."
    return user, "Login successful."
'''


QUIZ_CODE = '''def render_quiz_page(user):
    hero("Module Quizzes", "Complete every question, then review the answers and explanations in your course module.")
    module_id = st.selectbox("Select quiz module", list(COURSE.keys()), format_func=lambda key: COURSE[key]["title"])
    module = COURSE[module_id]
    responses = {}
    with st.form(f"quiz_form_{module_id}"):
        for idx, item in enumerate(module["quiz"], start=1):
            responses[idx] = st.radio(f"{idx}. {item['question']}", item["choices"], index=None, key=f"{module_id}_{idx}")
        submitted = st.form_submit_button("Submit completed quiz")
    if submitted:
        missing = [idx for idx, response in responses.items() if response is None]
        if missing:
            st.error(f"Answer all questions before submitting. Unanswered: {len(missing)}.")
        else:
            score = sum(responses[idx] == item["answer"] for idx, item in enumerate(module["quiz"], start=1))
            total = len(module["quiz"])
            percentage = save_quiz_attempt(user["id"], module_id, score, total, "module")
            update_badges(user["id"])
            (st.success if percentage >= 80 else st.warning)(f"Score: {score}/{total} ({percentage}%).")
            st.subheader("Review your answers")
            for idx, item in enumerate(module["quiz"], start=1):
                correct = responses[idx] == item["answer"]
                with st.expander(f"{'Correct' if correct else 'Review'}: {idx}. {item['question']}"):
                    st.write(f"Your answer: {responses[idx]}")
                    st.write(f"Correct answer: {item['answer']}")
                    if not correct:
                        st.info(f"Revisit the {module['title']} lessons and try the scenario practice in Skills Lab.")
    accent_header("Quiz History")
    attempts = get_quiz_attempts(user["id"])
    if attempts:
        rows = [{"Module": _module_title(a["module_id"]), "Type": a["quiz_type"],
                 "Score": f"{a['score']} / {a['total']}", "Percentage": a["percentage"], "Taken At": a["taken_at"]} for a in attempts]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No quiz attempts yet.")
'''

EXAM_CODE = '''def render_final_exam(user):
    hero("Final Exam", f"100-question mixed assessment. Passing score: {PASSING_SCORE}%.")
    exam_key = f"final_exam_questions_{user['id']}"
    version_key = f"final_exam_version_{user['id']}"
    if exam_key not in st.session_state:
        pool = [{**q, "module_id": mid} for mid, module in COURSE.items() for q in module["quiz"]]
        rng = random.SystemRandom()
        st.session_state[exam_key] = rng.sample(pool, min(FINAL_EXAM_SIZE, len(pool)))
        st.session_state[version_key] = st.session_state.get(version_key, 0) + 1
    questions = st.session_state[exam_key]
    version = st.session_state[version_key]
    responses = {}
    with st.form(f"final_exam_form_{version}"):
        for idx, item in enumerate(questions, start=1):
            choices = list(item["choices"])
            random.Random(f"{version}:{idx}:{item['question']}").shuffle(choices)
            responses[idx] = st.radio(f"{idx}. [{_module_title(item['module_id'])}] {item['question']}", choices,
                                      index=None, key=f"final_{version}_{idx}")
        submitted = st.form_submit_button("Submit completed final exam")
    if submitted:
        missing = sum(answer is None for answer in responses.values())
        if missing:
            st.error(f"Answer all questions before submitting. {missing} unanswered.")
        else:
            score = sum(responses[idx] == item["answer"] for idx, item in enumerate(questions, start=1))
            total = len(questions)
            pct = save_quiz_attempt(user["id"], "final_exam", score, total, "final")
            update_badges(user["id"])
            (st.success if pct >= PASSING_SCORE else st.warning)(f"Final exam: {score}/{total} ({pct}%).")
            by_module = {}
            for idx, item in enumerate(questions, start=1):
                mid = item["module_id"]
                counts = by_module.setdefault(mid, [0, 0])
                counts[0] += int(responses[idx] == item["answer"])
                counts[1] += 1
            st.subheader("Review by topic")
            for mid, (correct, count) in by_module.items():
                st.write(f"{_module_title(mid)}: {correct}/{count}. Review the module and Skills Lab if needed.")
            st.session_state[f"final_exam_submitted_{user['id']}"] = True
    if st.session_state.get(f"final_exam_submitted_{user['id']}"):
        if st.button("Start a new exam attempt"):
            st.session_state.pop(exam_key, None)
            st.session_state[f"final_exam_submitted_{user['id']}"] = False
            st.rerun()
'''


def patch_ui(s: str) -> str:
    if MARKER in s:
        return s
    s = replace_once(s, "from certificates import generate_certificate", "from certificates import generate_certificate\nfrom safe_uploads import store_upload\nfrom training_engine import WEEK_PLAN\n" + MARKER, "ui imports")
    s = replace_section(s, "def render_quiz_page(user):", "def render_final_exam(user):", QUIZ_CODE, "quiz")
    s = replace_section(s, "def render_final_exam(user):", "def render_assignments(user):", EXAM_CODE, "exam")
    s = replace_once(s, '''                            "Match": f"Answer: {question['answer']}"''',
                     '                            "Match": "Practice question. Correct answers appear after submission."', "resource answer leakage")
    old_practice = '''                    practice_dir = UPLOAD_DIR / str(user["id"]) / "practice_tasks"
                    practice_dir.mkdir(parents=True, exist_ok=True)
                    clean_name = practice_file.name.replace("/", "_").replace("\\\\", "_")
                    target = practice_dir / f"{module_id}_{lesson['id']}_{clean_name}"
                    target.write_bytes(practice_file.getbuffer())
                    create_lesson_practice_upload(
                        user["id"],
                        module_id,
                        lesson["id"],
                        practice_file.name,
                        str(target),
                        practice_reflection
                    )
                    st.success("Practice task uploaded.")'''
    new_practice = '''                    try:
                        target = store_upload(practice_file, UPLOAD_DIR / str(user["id"]) / "practice_tasks", f"{module_id}_{lesson['id']}")
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        create_lesson_practice_upload(user["id"], module_id, lesson["id"], practice_file.name, str(target), practice_reflection)
                        st.success("Practice task uploaded.")'''
    s = replace_once(s, old_practice, new_practice, "practice upload safety")
    old_assignment = '''                    upload_dir = UPLOAD_DIR / str(user["id"])
                    upload_dir.mkdir(parents=True, exist_ok=True)
                    clean_name = upload.name.replace("/", "_").replace("\\\\", "_")
                    target = upload_dir / f"{assignment['id']}_{clean_name}"
                    target.write_bytes(upload.getbuffer())
                    create_submission(user["id"], assignment["id"], upload.name, str(target), reflection)
                    st.success("Assignment submitted.")'''
    new_assignment = '''                    try:
                        target = store_upload(upload, UPLOAD_DIR / str(user["id"]), f"assignment_{assignment['id']}")
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        create_submission(user["id"], assignment["id"], upload.name, str(target), reflection)
                        st.success("Assignment submitted.")'''
    s = replace_once(s, old_assignment, new_assignment, "assignment upload safety")
    s = replace_once(s, 'passed_module_quizzes = len([a for a in attempts if a["quiz_type"] == "module" and a["percentage"] >= 80])',
                     'passed_module_quizzes = len({a["module_id"] for a in attempts if a["quiz_type"] == "module" and a["percentage"] >= 80})',
                     "dashboard distinct modules")
    s = replace_once(s, 'if st.button("Update Role"):', 'if st.button("Update Role", disabled=user["role"] != "admin"):', "admin role restriction")
    s = replace_once(s, 'if st.button("Delete Selected Account", key="delete_selected_user"):',
                     'if st.button("Delete Selected Account", key="delete_selected_user", disabled=user["role"] != "admin"):', "admin delete restriction")
    guide_start = '''    st.markdown(
        """
        <div class="glass-card">
            <h3>Suggested classroom structure</h3>'''
    pos = s.find(guide_start, s.find("def render_admin_content():"))
    if pos < 0:
        raise RuntimeError("Instructor guide: expected 5-week HTML block")
    nextpos = s.find('    accent_header("Assessment Structure")', pos)
    if nextpos < 0:
        raise RuntimeError("Instructor guide: assessment boundary missing")
    s = s[:pos] + '''    st.subheader("Suggested 14-week BISI 2150 course plan")
    for week, topic, deliverable in WEEK_PLAN:
        with st.expander(f"Week {week}: {topic}"):
            st.write(f"Practical deliverable: {deliverable}")
    st.info("Access labs require Windows desktop Access or an approved campus Windows lab/virtual desktop.")

''' + s[nextpos:]
    return s


def patch_database(s: str) -> str:
    if MARKER in s:
        return s
    s = replace_once(s, 'conn = sqlite3.connect(str(DB_PATH))',
                     'conn = sqlite3.connect(str(DB_PATH), timeout=30)\n    conn.execute("PRAGMA foreign_keys=ON")\n    ' + MARKER,
                     'database connection')
    s = replace_once(s, '    cur.execute("DELETE FROM certificates WHERE user_id = ?", (user_id,))',
                     '    cur.execute("SELECT 1 FROM sqlite_master WHERE type = \'table\' AND name = \'practical_attempts\'")\n    if cur.fetchone():\n        cur.execute("DELETE FROM practical_attempts WHERE user_id = ?", (user_id,))\n    cur.execute("DELETE FROM certificates WHERE user_id = ?", (user_id,))',
                     'delete practice results')
    return s


def patch_progress(s: str) -> str:
    if MARKER in s:
        return s
    s = replace_once(s, 'from database import get_completed_lessons, get_quiz_attempts, get_badges, award_badge, get_submissions',
                     'from database import get_completed_lessons, get_quiz_attempts, get_badges, award_badge, get_submissions\n' + MARKER,
                     'progress marker')
    s = replace_once(s, 'len(passed_quizzes) >= 3', 'len({a["module_id"] for a in passed_quizzes}) >= 3', 'distinct module badges 3')
    s = replace_once(s, 'len(passed_quizzes) >= 7', 'len({a["module_id"] for a in passed_quizzes}) >= 7', 'distinct module badges 7')
    s = replace_once(s, 'len(graded_submissions) >= 3', 'len({a["assignment_id"] for a in graded_submissions}) >= 3', 'distinct assignments badges 3')
    s = replace_once(s, 'len(graded_submissions) >= 8', 'len({a["assignment_id"] for a in graded_submissions}) >= 8', 'distinct assignments badges 8')
    s = replace_once(s, 'len([s for s in submissions if s["score"] is not None and s["score"] >= 80]) >= 5',
                     'len({s["assignment_id"] for s in submissions if s["score"] is not None and s["score"] >= 80}) >= 5',
                     'distinct certificate submissions')
    return s


def patch_requirements(s: str) -> str:
    for line in ["python-docx==1.2.0", "openpyxl==3.1.5", "python-pptx==1.0.2"]:
        name = line.split("==")[0]
        if not any(row.strip().startswith(name + "=") or row.strip().startswith(name + ">") for row in s.splitlines()):
            s = s.rstrip() + "\n" + line + "\n"
    return s


def patch_readme(s: str) -> str:
    if "## November 2026 Skills Lab Upgrade" in s:
        return s
    s = s.replace("- First registered user becomes Admin", "- First administrator requires a private bootstrap token")
    s = s.replace("The first account created becomes the Admin account.", "The first administrator must use the private setup code.")
    s = s.replace("The first registered account becomes Admin.", "The first administrator must use the private setup code.")
    s = s.replace("After that, new accounts become Learners by default.", "New accounts become Learners by default.")
    return s.rstrip() + '''

## November 2026 Skills Lab Upgrade

- New scenario assessments cover Windows, internet literacy, Word, Excel, Access, PowerPoint, Outlook, Teams, and OneDrive.
- The Skills Lab inspects Word, Excel, and PowerPoint files against transparent structural rubrics, with stored results.
- A 14-week BISI 2150 learning path is included.
- Unanswered quiz/exam questions must be completed before grading. Answer feedback now reflects the learner's selection.
- File uploads use extension and 12 MB checks, plus generated storage names.
- Registration never promotes the first public registrant automatically.

### Configure administrator setup

Set a strong unique `ADMIN_BOOTSTRAP_TOKEN` of at least 20 characters in Streamlit Cloud app secrets or in an environment variable. Do not commit the token to GitHub.

Example Streamlit Cloud secret configuration (replace the placeholder privately):

```toml
ADMIN_BOOTSTRAP_TOKEN = "REPLACE_WITH_YOUR_OWN_RANDOM_32_CHAR_TOKEN"
```

The first administrator enters this code in the optional registration field. Once an administrator exists, later promotions happen only through the Admin Dashboard. Existing administrator accounts retain their roles.

### Data and deployment limitation

Local SQLite and `uploads/` remain on the Streamlit server's filesystem. Streamlit Community Cloud storage is not designed as durable multi-user course storage. Before enrolling real students, migrate to managed PostgreSQL and private object storage, implement email verification, rate limiting, and account recovery, and conduct a security review. The Office file checker measures structural criteria, not content quality or full Microsoft Office mastery.

### Testing

```bash
pip install -r requirements.txt
pip install pytest
pytest -q tests/test_training_engine.py
python -m compileall app.py auth.py ui.py skill_lab.py training_engine.py safe_uploads.py
```
'''


def patch_deployment(s: str) -> str:
    s = s.replace("The first account created becomes Admin.",
                  "The first administrator requires a private ADMIN_BOOTSTRAP_TOKEN in Streamlit app secrets and the optional registration code field. Do not commit this secret.")
    if "skills lab" not in s.lower():
        s += "\nThe Skills Lab requires python-docx, openpyxl, and python-pptx from requirements.txt.\n"
    return s


def apply(repo: Path):
    repo = repo.resolve()
    required = ["app.py", "auth.py", "ui.py", "progress.py", "database.py", "requirements.txt", "README.md", "STREAMLIT_DEPLOYMENT.md"]
    missing = [x for x in required if not (repo / x).is_file()]
    if missing:
        raise RuntimeError(f"This does not look like the existing trainer repository. Missing: {', '.join(missing)}")
    patchers = {"app.py": patch_app, "auth.py": patch_auth, "ui.py": patch_ui,
                "progress.py": patch_progress, "database.py": patch_database, "requirements.txt": patch_requirements, "README.md": patch_readme, "STREAMLIT_DEPLOYMENT.md": patch_deployment}
    patched = {}
    for filename, patch in patchers.items():
        original = (repo / filename).read_text(encoding="utf-8")
        new = patch(original)
        if new != original:
            compile(new, filename, "exec") if filename.endswith(".py") else None
            patched[filename] = new
    for filename in NEW_FILES:
        if not (ROOT / filename).exists():
            raise RuntimeError(f"Missing upgrade package file: {filename}")
        if filename.endswith(".py"):
            compile((ROOT / filename).read_text(encoding="utf-8"), filename, "exec")
    if not patched and all((repo / filename).exists() for filename in NEW_FILES):
        print("Upgrade already applied. Nothing changed.")
        return
    backup = repo / ".office_upgrade_backups"
    backup.mkdir(exist_ok=True)
    for filename in patched:
        original_backup = backup / filename
        if not original_backup.exists():
            shutil.copy2(repo / filename, original_backup)
    ignore = repo / ".gitignore"
    if ignore.exists():
        original_ignore = ignore.read_text(encoding="utf-8")
        if ".office_upgrade_backups/" not in original_ignore:
            ignore_backup = backup / ".gitignore"
            if not ignore_backup.exists():
                shutil.copy2(ignore, ignore_backup)
            ignore.write_text(original_ignore.rstrip() + "\n.office_upgrade_backups/\n", encoding="utf-8")
    for filename, body in patched.items():
        (repo / filename).write_text(body, encoding="utf-8")
    for filename in NEW_FILES:
        src, dest = ROOT / filename, repo / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.resolve() != dest.resolve():
            shutil.copy2(src, dest)
    print(f"Upgrade applied to {repo}")
    print(f"Original changed files backed up at {backup}")
    print("Next: pip install -r requirements.txt && pip install pytest && pytest -q tests/test_training_engine.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Path to the existing trainer repository")
    args = parser.parse_args()
    apply(args.repo)
