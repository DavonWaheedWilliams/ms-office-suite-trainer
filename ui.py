import random
from pathlib import Path
from app_paths import UPLOAD_DIR, EXPORT_DIR, TEMPLATE_DIR, ensure_app_dirs
import streamlit as st
import pandas as pd
import plotly.express as px

from content import COURSE
from extensions import GLOSSARY, TEMPLATES, FINAL_EXAM_SIZE, PASSING_SCORE
from database import (
    mark_lesson_complete,
    save_quiz_attempt,
    get_completed_lessons,
    get_quiz_attempts,
    get_badges,
    save_note,
    get_notes,
    add_bookmark,
    remove_bookmark,
    get_bookmarks,
    get_assignments,
    create_submission,
    get_submissions,
    grade_submission,
    get_all_users,
    update_user_role,
    get_user_by_id,
    get_certificates,
    review_lesson_practice_upload,
    get_lesson_practice_uploads,
    create_lesson_practice_upload,
    delete_user_account,
)
from progress import calculate_progress, update_badges, certificate_eligible
from certificates import generate_certificate
from safe_uploads import store_upload
from training_engine import WEEK_PLAN
# OFFICE_TRAINER_2026_UPGRADE
ensure_app_dirs()
from styles import hero, accent_header, metric_card, skill_pills, badge_chips


MODULE_COLORS = {
    "word": "#2563eb",
    "excel": "#16a34a",
    "powerpoint": "#ea580c",
    "outlook": "#0284c7",
    "teams": "#7c3aed",
    "onedrive": "#0891b2",
    "access": "#db2777",
    "workplace": "#0f172a",
}


def _module_title(module_id):
    return COURSE.get(module_id, {}).get("title", module_id)


def render_dashboard(user):
    hero(
        "Your MS Office Learning Dashboard",
        "Track lessons, quiz results, assignments, badges, certificates, and workplace readiness."
    )

    progress = calculate_progress(user["id"])
    update_badges(user["id"])
    submissions = get_submissions(user["id"])
    attempts = get_quiz_attempts(user["id"])

    passed_module_quizzes = len({a["module_id"] for a in attempts if a["quiz_type"] == "module" and a["percentage"] >= 80})
    graded_assignments = len([s for s in submissions if s["score"] is not None and s["score"] >= 80])

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Lessons", f"{progress['completed_count']} / {progress['total_lessons']}", "Completion across all lessons.")
    with col2:
        metric_card("Progress", f"{progress['percentage']}%", "Total course completion.")
    with col3:
        metric_card("Passed Quizzes", passed_module_quizzes, "Module quizzes at 80% or higher.")
    with col4:
        metric_card("Strong Assignments", graded_assignments, "Assignments graded 80 or higher.")

    st.progress(progress["percentage"] / 100)

    rows = []
    for module_id, item in progress["module_progress"].items():
        rows.append({
            "Module": item["title"],
            "Completed": item["completed"],
            "Total Lessons": item["total"],
            "Progress %": item["percentage"]
        })

    df = pd.DataFrame(rows)

    accent_header("Module Progress", "A clean view of where each learner stands.")
    fig = px.bar(
        df,
        x="Module",
        y="Progress %",
        title="Progress by Module",
        range_y=[0, 100],
        color="Module",
        color_discrete_sequence=["#2563eb", "#16a34a", "#ea580c", "#0284c7", "#7c3aed", "#0891b2", "#db2777", "#0f172a"]
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter"),
        title_font=dict(size=22),
        showlegend=False,
        margin=dict(l=20, r=20, t=60, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)

    accent_header("Badges")
    badges = get_badges(user["id"])
    if badges:
        badge_chips([badge["badge_name"] for badge in badges])
    else:
        st.info("Complete lessons, assignments, and quizzes to earn badges.")

    accent_header("Certificate Status")
    if certificate_eligible(user["id"]):
        st.success("Eligible for certificate.")
        if st.button("Generate Certificate"):
            path = generate_certificate(user)
            st.success("Certificate generated.")
            st.download_button("Download Certificate", data=Path(path).read_bytes(), file_name=Path(path).name, mime="text/html")
    else:
        st.info("Certificate requires 100% lesson completion, final exam score of 80% or higher, and at least 5 graded assignments at 80 or higher.")

    certs = get_certificates(user["id"])
    for cert in certs:
        p = Path(cert["certificate_path"])
        if p.exists():
            st.download_button(f"Download {cert['certificate_name']}", data=p.read_bytes(), file_name=p.name, mime="text/html")


def render_course_page(user):
    hero(
        "Course Modules",
        "Study each Office app through lessons, practice tasks, notes, bookmarks, and completion tracking."
    )

    module_id = st.selectbox(
        "Select a module",
        options=list(COURSE.keys()),
        format_func=lambda key: COURSE[key]["title"]
    )
    module = COURSE[module_id]
    color = MODULE_COLORS.get(module_id, "#2563eb")

    st.markdown(
        f"""
        <div class="module-card" style="border-top: 6px solid {color};">
            <div class="module-title">{module['title']}</div>
            <div class="module-meta">Goal: {module['goal']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    completed = get_completed_lessons(user["id"])
    bookmarked = {(b["module_id"], b["lesson_id"]) for b in get_bookmarks(user["id"])}

    for lesson in module["lessons"]:
        status = "Completed" if (module_id, lesson["id"]) in completed else "Not completed"
        mark = "Bookmarked" if (module_id, lesson["id"]) in bookmarked else "Not bookmarked"
        with st.expander(f"{lesson['title']} | {lesson['level']} | {status} | {mark}", expanded=False):
            st.markdown("#### Skills")
            skill_pills(lesson["skills"])

            st.markdown("#### Lesson")
            st.write(lesson["content"])

            st.markdown("#### Practice Task")
            st.info(lesson["task"])

            st.markdown("#### Attach Completed Practice Task")
            practice_file = st.file_uploader(
                "Upload your completed practice task for this lesson",
                key=f"practice_upload_{module_id}_{lesson['id']}"
            )
            practice_reflection = st.text_area(
                "Short note: What did you complete or practice?",
                key=f"practice_reflection_{module_id}_{lesson['id']}",
                height=80
            )
            if st.button("Submit Practice Task", key=f"submit_practice_{module_id}_{lesson['id']}"):
                if practice_file is None:
                    st.error("Upload a file first.")
                else:
                    try:
                        target = store_upload(practice_file, UPLOAD_DIR / str(user["id"]) / "practice_tasks", f"{module_id}_{lesson['id']}")
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        create_lesson_practice_upload(user["id"], module_id, lesson["id"], practice_file.name, str(target), practice_reflection)
                        st.success("Practice task uploaded.")

            c1, c2, c3 = st.columns(3)

            with c1:
                if (module_id, lesson["id"]) in completed:
                    st.success("Completed")
                else:
                    if st.button(f"Mark Complete", key=f"complete_{lesson['id']}"):
                        mark_lesson_complete(user["id"], module_id, lesson["id"])
                        update_badges(user["id"])
                        st.success("Lesson marked complete.")

            with c2:
                if (module_id, lesson["id"]) in bookmarked:
                    if st.button("Remove Bookmark", key=f"unbookmark_{lesson['id']}"):
                        remove_bookmark(user["id"], module_id, lesson["id"])
                        st.success("Bookmark removed.")
                else:
                    if st.button("Bookmark Lesson", key=f"bookmark_{lesson['id']}"):
                        add_bookmark(user["id"], module_id, lesson["id"])
                        st.success("Lesson bookmarked.")

            with c3:
                note = st.text_area("Lesson note", key=f"note_{lesson['id']}", height=90)
                if st.button("Save Note", key=f"save_note_{lesson['id']}"):
                    if note.strip():
                        save_note(user["id"], module_id, lesson["id"], note)
                        st.success("Note saved.")


def render_quiz_page(user):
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


def render_final_exam(user):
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


def render_assignments(user):
    hero(
        "Hands-On Assignments",
        "Upload real workplace deliverables and receive instructor or admin feedback."
    )

    module_id = st.selectbox(
        "Filter by module",
        options=["all"] + list(COURSE.keys()),
        format_func=lambda key: "All Modules" if key == "all" else COURSE[key]["title"]
    )

    assignments = get_assignments(None if module_id == "all" else module_id)

    for assignment in assignments:
        with st.expander(f"{_module_title(assignment['module_id'])}: {assignment['title']}", expanded=False):
            st.markdown("#### Instructions")
            st.write(assignment["instructions"])
            st.markdown("#### Rubric")
            st.text(assignment["rubric"])
            st.write(f"Points: {assignment['points']}")

            upload = st.file_uploader("Upload completed work", key=f"upload_{assignment['id']}")
            reflection = st.text_area("Short reflection: What did you complete and what skills did you use?", key=f"reflection_{assignment['id']}")

            if st.button("Submit Assignment", key=f"submit_{assignment['id']}"):
                if upload is None:
                    st.error("Upload a file first.")
                else:
                    try:
                        target = store_upload(upload, UPLOAD_DIR / str(user["id"]), f"assignment_{assignment['id']}")
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        create_submission(user["id"], assignment["id"], upload.name, str(target), reflection)
                        st.success("Assignment submitted.")

    accent_header("My Submissions")
    submissions = get_submissions(user["id"])
    if submissions:
        rows = []
        for s in submissions:
            rows.append({
                "Assignment": s["assignment_title"],
                "Module": _module_title(s["module_id"]),
                "Status": s["status"],
                "Score": s["score"] if s["score"] is not None else "",
                "Submitted": s["submitted_at"],
                "Feedback": s["feedback"] or ""
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No assignment submissions yet.")

    accent_header("My Lesson Practice Task Uploads")
    practice_uploads = get_lesson_practice_uploads(user["id"])
    if practice_uploads:
        rows = []
        for p in practice_uploads:
            rows.append({
                "Module": _module_title(p["module_id"]),
                "Lesson": p["lesson_id"],
                "File": p["file_name"],
                "Status": p["status"],
                "Score": p["score"] if p["score"] is not None else "",
                "Submitted": p["submitted_at"],
                "Feedback": p["feedback"] or ""
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No lesson practice task uploads yet.")


def render_resources(user):
    hero(
        "Resources, Search, Glossary, Notes, and Templates",
        "Find lessons, download templates, review glossary terms, and study your saved notes."
    )

    tab1, tab2, tab3, tab4 = st.tabs(["Search", "Glossary", "Templates", "My Notes and Bookmarks"])

    with tab1:
        query = st.text_input("Search lessons, skills, tasks, and quiz questions")
        if query:
            q = query.lower()
            results = []
            for module_id, module in COURSE.items():
                for lesson in module["lessons"]:
                    haystack = " ".join([lesson["title"], lesson["content"], lesson["task"], " ".join(lesson["skills"])]).lower()
                    if q in haystack:
                        results.append({
                            "Type": "Lesson",
                            "Module": module["title"],
                            "Title": lesson["title"],
                            "Match": lesson["task"]
                        })
                for question in module["quiz"]:
                    if q in question["question"].lower() or q in " ".join(question["choices"]).lower():
                        results.append({
                            "Type": "Quiz Question",
                            "Module": module["title"],
                            "Title": question["question"],
                            "Match": "Practice question. Correct answers appear after submission."
                        })
            if results:
                st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)
            else:
                st.info("No matches found.")

    with tab2:
        glossary_df = pd.DataFrame([{"Term": k, "Definition": v} for k, v in GLOSSARY.items()])
        st.dataframe(glossary_df, use_container_width=True, hide_index=True)

    with tab3:
        for item in TEMPLATES:
            path = TEMPLATE_DIR / item["file"]
            if path.exists():
                st.download_button(
                    item["name"],
                    data=path.read_bytes(),
                    file_name=item["file"],
                    mime="text/plain"
                )

    with tab4:
        st.subheader("Notes")
        notes = get_notes(user["id"])
        if notes:
            rows = [{
                "Module": _module_title(n["module_id"]),
                "Lesson": n["lesson_id"],
                "Note": n["note_text"],
                "Created": n["created_at"]
            } for n in notes]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("No notes saved yet.")

        st.subheader("Bookmarks")
        bookmarks = get_bookmarks(user["id"])
        if bookmarks:
            rows = []
            for b in bookmarks:
                lesson_title = b["lesson_id"]
                module = COURSE.get(b["module_id"], {})
                for lesson in module.get("lessons", []):
                    if lesson["id"] == b["lesson_id"]:
                        lesson_title = lesson["title"]
                rows.append({
                    "Module": _module_title(b["module_id"]),
                    "Lesson": lesson_title,
                    "Created": b["created_at"]
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("No bookmarks saved yet.")


def render_admin_dashboard(user):
    hero(
        "Admin and Instructor Dashboard",
        "Manage learners, grade assignments, review quiz performance, and export reports."
    )

    users = get_all_users()
    submissions = get_submissions()
    attempts = get_quiz_attempts()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Users", len(users), "Registered accounts.")
    with c2:
        metric_card("Submissions", len(submissions), "Uploaded assignments.")
    with c3:
        metric_card("Quiz Attempts", len(attempts), "All quiz and exam attempts.")
    with c4:
        pending = len([s for s in submissions if s["score"] is None])
        metric_card("Pending Grades", pending, "Submissions needing review.")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Users", "Grade Assignments", "Practice Tasks", "Reports", "Content Overview"])

    with tab1:
        st.subheader("User Management")
        if users:
            user_df = pd.DataFrame([dict(u) for u in users])
            st.dataframe(user_df, use_container_width=True, hide_index=True)

            selected_user = st.selectbox(
                "Select user to update role or delete",
                options=[u["id"] for u in users],
                format_func=lambda uid: f"{get_user_by_id(uid)['full_name']} | {get_user_by_id(uid)['email']}"
            )
            selected_user_record = get_user_by_id(selected_user)

            role = st.selectbox("New role", ["learner", "instructor", "admin"])
            if st.button("Update Role", disabled=user["role"] != "admin"):
                update_user_role(selected_user, role)
                st.success("Role updated. User should log out and log back in.")

            st.divider()
            st.subheader("Delete Account")
            st.warning("Deleting an account also removes that user's lesson progress, quiz attempts, badges, notes, bookmarks, assignment submissions, and certificates.")

            confirm_email = st.text_input(
                "Type the selected user's email to confirm deletion",
                key="delete_user_confirm_email"
            )

            if selected_user == user["id"]:
                st.info("You cannot delete the account you are currently using.")
            elif selected_user_record and confirm_email.strip().lower() == selected_user_record["email"].lower():
                if st.button("Delete Selected Account", key="delete_selected_user", disabled=user["role"] != "admin"):
                    delete_user_account(selected_user)
                    st.success("Account deleted.")
                    st.rerun()
            else:
                st.caption("Enter the selected user's email exactly to activate the delete button.")

    with tab2:
        st.subheader("Grade Assignment Submissions")
        if submissions:
            for s in submissions:
                with st.expander(f"{s['full_name']} | {s['assignment_title']} | {s['status']}", expanded=False):
                    st.write(f"Email: {s['email']}")
                    st.write(f"Submitted: {s['submitted_at']}")
                    st.write(f"File: {s['file_name']}")
                    st.write(f"Reflection: {s['reflection']}")
                    if s["file_path"] and Path(s["file_path"]).exists():
                        st.download_button("Download Submission", data=Path(s["file_path"]).read_bytes(), file_name=s["file_name"])
                    score = st.number_input("Score", min_value=0, max_value=100, value=int(s["score"] or 0), key=f"score_{s['id']}")
                    feedback = st.text_area("Feedback", value=s["feedback"] or "", key=f"feedback_{s['id']}")
                    status = st.selectbox("Status", ["Submitted", "Needs Revision", "Passed", "Excellent"], index=["Submitted", "Needs Revision", "Passed", "Excellent"].index(s["status"]) if s["status"] in ["Submitted", "Needs Revision", "Passed", "Excellent"] else 0, key=f"status_{s['id']}")
                    if st.button("Save Grade", key=f"grade_{s['id']}"):
                        grade_submission(s["id"], score, feedback, status)
                        st.success("Grade saved.")
        else:
            st.info("No submissions yet.")


    with tab3:
        st.subheader("Review Lesson Practice Task Uploads")
        practice_uploads = get_lesson_practice_uploads()
        if practice_uploads:
            for p in practice_uploads:
                lesson_title = p["lesson_id"]
                module = COURSE.get(p["module_id"], {})
                for lesson in module.get("lessons", []):
                    if lesson["id"] == p["lesson_id"]:
                        lesson_title = lesson["title"]

                with st.expander(f"{p['full_name']} | {_module_title(p['module_id'])} | {lesson_title} | {p['status']}", expanded=False):
                    st.write(f"Email: {p['email']}")
                    st.write(f"Submitted: {p['submitted_at']}")
                    st.write(f"File: {p['file_name']}")
                    st.write(f"Reflection: {p['reflection']}")
                    if p["file_path"] and Path(p["file_path"]).exists():
                        st.download_button(
                            "Download Practice Task",
                            data=Path(p["file_path"]).read_bytes(),
                            file_name=p["file_name"],
                            key=f"download_practice_{p['id']}"
                        )

                    score = st.number_input(
                        "Practice Task Score",
                        min_value=0,
                        max_value=100,
                        value=int(p["score"] or 0),
                        key=f"practice_score_{p['id']}"
                    )
                    feedback = st.text_area(
                        "Practice Task Feedback",
                        value=p["feedback"] or "",
                        key=f"practice_feedback_{p['id']}"
                    )
                    status_options = ["Submitted", "Needs Revision", "Passed", "Excellent"]
                    current_status = p["status"] if p["status"] in status_options else "Submitted"
                    status = st.selectbox(
                        "Practice Task Status",
                        status_options,
                        index=status_options.index(current_status),
                        key=f"practice_status_{p['id']}"
                    )
                    if st.button("Save Practice Review", key=f"review_practice_{p['id']}"):
                        review_lesson_practice_upload(p["id"], score, feedback, status)
                        st.success("Practice task review saved.")
        else:
            st.info("No lesson practice task uploads yet.")

    with tab4:
        st.subheader("Export Reports")
        progress_rows = []
        for u in users:
            p = calculate_progress(u["id"])
            progress_rows.append({
                "User": u["full_name"],
                "Email": u["email"],
                "Role": u["role"],
                "Lessons Completed": p["completed_count"],
                "Total Lessons": p["total_lessons"],
                "Progress %": p["percentage"]
            })
        progress_df = pd.DataFrame(progress_rows)
        st.dataframe(progress_df, use_container_width=True, hide_index=True)
        st.download_button("Download Progress CSV", data=progress_df.to_csv(index=False), file_name="progress_report.csv", mime="text/csv")

        if attempts:
            attempts_df = pd.DataFrame([dict(a) for a in attempts])
            st.download_button("Download Quiz Attempts CSV", data=attempts_df.to_csv(index=False), file_name="quiz_attempts.csv", mime="text/csv")
        if submissions:
            submissions_df = pd.DataFrame([dict(s) for s in submissions])
            st.download_button("Download Submissions CSV", data=submissions_df.to_csv(index=False), file_name="submissions_report.csv", mime="text/csv")

        practice_uploads = get_lesson_practice_uploads()
        if practice_uploads:
            practice_df = pd.DataFrame([dict(p) for p in practice_uploads])
            st.download_button("Download Lesson Practice Uploads CSV", data=practice_df.to_csv(index=False), file_name="lesson_practice_uploads_report.csv", mime="text/csv")

    with tab5:
        st.subheader("Module and Assignment Overview")
        module_rows = []
        for mid, module in COURSE.items():
            module_rows.append({
                "Module": module["title"],
                "Lessons": len(module["lessons"]),
                "Quiz Questions": len(module["quiz"]),
                "Assignments": len(get_assignments(mid))
            })
        st.dataframe(pd.DataFrame(module_rows), use_container_width=True, hide_index=True)


def render_capstone_page(user):
    hero(
        "Workplace Readiness Capstone",
        "Apply Word, Excel, PowerPoint, Outlook, Teams, OneDrive, and Access to realistic job tasks."
    )

    projects = [
        {
            "title": "Office Assistant Readiness Project",
            "deliverables": [
                "Professional Word memo",
                "Excel contact or attendance tracker",
                "Outlook meeting invitation draft",
                "OneDrive folder structure plan"
            ],
            "rubric": [
                "Document formatting is clean and consistent",
                "Spreadsheet uses formulas accurately",
                "Email includes clear subject, greeting, purpose, and next step",
                "Files follow a logical naming system"
            ]
        },
        {
            "title": "Data Reporting Project",
            "deliverables": [
                "Excel dataset with formulas",
                "PivotTable summary",
                "Chart with title and labels",
                "PowerPoint deck with 5 slides"
            ],
            "rubric": [
                "Data is organized in a table",
                "Summary answers a workplace question",
                "Chart matches the data type",
                "Slides are clear and presentation-ready"
            ]
        },
        {
            "title": "Team Collaboration Project",
            "deliverables": [
                "Teams channel plan",
                "Meeting agenda",
                "Shared file permission plan",
                "Follow-up email"
            ],
            "rubric": [
                "Channels have clear purposes",
                "Agenda includes time, goals, and action items",
                "Sharing permissions match the situation",
                "Follow-up email is professional"
            ]
        }
    ]

    for project in projects:
        with st.expander(project["title"], expanded=False):
            st.markdown("#### Deliverables")
            for item in project["deliverables"]:
                st.write(f"- {item}")

            st.markdown("#### Rubric")
            for item in project["rubric"]:
                st.write(f"- {item}")


def render_admin_content():
    hero(
        "Instructor Content Guide",
        "Use this guide to teach the course, pace the modules, and extend the app."
    )

    st.subheader("Suggested 14-week BISI 2150 course plan")
    for week, topic, deliverable in WEEK_PLAN:
        with st.expander(f"Week {week}: {topic}"):
            st.write(f"Practical deliverable: {deliverable}")
    st.info("Access labs require Windows desktop Access or an approved campus Windows lab/virtual desktop.")

    accent_header("Assessment Structure")
    st.write("- Lesson completion")
    st.write("- 30-question module quizzes")
    st.write("- Hands-on assignments")
    st.write("- 100-question final exam")
    st.write("- Instructor review")
    st.write("- Certificate eligibility")
