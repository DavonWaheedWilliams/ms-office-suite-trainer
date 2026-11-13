"""Streamlit interface for hands-on practice and targeted feedback."""
from __future__ import annotations

from datetime import datetime, timezone
from contextlib import closing

import pandas as pd
import streamlit as st

from database import get_connection
from training_engine import WEEK_PLAN, TOPICS, SCENARIOS, grade_scenarios, grade_office_file


def _prepare() -> None:
    with closing(get_connection()) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS practical_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            module TEXT NOT NULL,
            score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
            detail TEXT,
            attempted_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_practical_user ON practical_attempts(user_id, attempted_at)")


def _save(user_id: int, activity_type: str, module: str, score: int, detail: str) -> None:
    _prepare()
    with closing(get_connection()) as conn, conn:
        conn.execute("""INSERT INTO practical_attempts (user_id, activity_type, module, score, detail, attempted_at)
                     VALUES (?, ?, ?, ?, ?, ?)""",
                     (user_id, activity_type, module, score, detail[:300], datetime.now(timezone.utc).isoformat()))


def _history(user_id: int):
    _prepare()
    with closing(get_connection()) as conn, conn:
        return [dict(x) for x in conn.execute("""SELECT activity_type, module, score, attempted_at
                      FROM practical_attempts WHERE user_id = ? ORDER BY id DESC LIMIT 100""", (user_id,))]


def render_skill_lab(user):
    st.title("Skills Lab")
    st.write("Practice realistic Office tasks, inspect your own files, and review feedback. Skill checks are formative, and instructor evaluation remains part of graded assignments.")
    tab1, tab2, tab3, tab4 = st.tabs(["Scenario practice", "Office file checker", "14-week course plan", "My mastery record"])

    with tab1:
        st.subheader("Workplace decisions")
        topic = st.selectbox("Choose a topic", TOPICS, key="lab_topic")
        questions = [q for q in SCENARIOS.values() if q["module"] == topic]
        with st.form("scenario_practice_form"):
            answers = {}
            for idx, question in enumerate(questions, start=1):
                selection = st.radio(f"{idx}. {question['question']}", question["choices"], index=None, key=f"scenario_{question['id']}")
                answers[question["id"]] = question["choices"].index(selection) if selection is not None else None
            submitted = st.form_submit_button("Grade my scenario practice")
        if submitted:
            try:
                result = grade_scenarios(topic, answers)
            except ValueError as exc:
                st.error(str(exc))
            else:
                _save(user["id"], "Scenario", topic, result["score"], f"{result['correct']}/{result['total']} correct")
                st.metric("Your score", f"{result['score']}%")
                if result["score"] < 80:
                    st.info("Review the explanations, then repeat the topic. Aim for at least 80%.")
                for row in result["review"]:
                    with st.expander(f"{'Correct' if row['correct'] else 'Review'}: {row['question']}"):
                        st.write(f"Your answer: {row['your_answer']}")
                        st.write(f"Correct answer: {row['correct_answer']}")
                        st.write(row["explanation"])

    with tab2:
        st.subheader("Check a real Office artifact")
        kind = st.selectbox("File type", ["Word", "Excel", "PowerPoint"])
        guides = {
            "Word": "Create a .docx policy report containing a built-in Heading style, three substantial paragraphs, a 2-by-2 table, and nonempty header or footer.",
            "Excel": "Create Expenses.xlsx with headers Item, Budget, Actual, five data rows, at least one Excel formula, and a chart.",
            "PowerPoint": "Create a five-slide .pptx briefing with four titled slides, four slides containing text, a native chart or table, and a Sources or References slide.",
        }
        st.info(guides[kind])
        st.caption("The file checker checks document structure and gives practice feedback. It does not verify factual accuracy or replace instructor grading.")
        suffix = {"Word": "docx", "Excel": "xlsx", "PowerPoint": "pptx"}[kind]
        upload = st.file_uploader("Upload your practice file (12 MB maximum)", type=[suffix], key=f"lab_upload_{kind}")
        if st.button("Check my work", disabled=upload is None):
            try:
                result = grade_office_file(kind, upload.name, upload.getvalue())
            except ValueError as exc:
                st.error(str(exc))
            else:
                _save(user["id"], "Office file", kind, result["score"], "Automated structural checks")
                st.metric("Structural readiness", f"{result['score']}%")
                for check in result["checks"]:
                    (st.success if check["passed"] else st.warning)(check["criterion"])
                st.info("Submit your work through Assignments for instructor review when the task requires a grade.")

    with tab3:
        st.subheader("BISI 2150: suggested 14-week learning path")
        st.write("Follow the weekly topics, complete the practice deliverable, then use Course Modules and Assignments for graded work.")
        for number, topic, artifact in WEEK_PLAN:
            with st.expander(f"Week {number}: {topic}"):
                st.write(artifact)
        st.caption("Microsoft Access practice requires the Windows desktop application or a campus Windows lab/approved virtual desktop.")

    with tab4:
        rows = _history(user["id"])
        if not rows:
            st.info("Your results will appear after your first scenario practice or file check.")
        else:
            df = pd.DataFrame(rows)
            st.metric("Recorded attempts", len(rows))
            st.metric("Highest score", f"{df['score'].max()}%")
            st.dataframe(df.rename(columns={"activity_type": "Activity", "module": "Topic", "score": "Score %", "attempted_at": "Date (UTC)"}), hide_index=True, use_container_width=True)
            best = df.groupby(["activity_type", "module"], as_index=False)["score"].max().sort_values("score")
            st.subheader("Mastery by topic (best recorded score)")
            st.dataframe(best.rename(columns={"activity_type": "Activity", "module": "Topic", "score": "Best score %"}), hide_index=True, use_container_width=True)
            needs = best[best["score"] < 80]
            if not needs.empty:
                st.write("Suggested next practice: " + ", ".join(needs["module"].head(3).tolist()))
