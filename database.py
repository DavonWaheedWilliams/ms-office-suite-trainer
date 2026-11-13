import sqlite3
from pathlib import Path
from app_paths import DB_PATH, ensure_app_dirs
from datetime import datetime



def get_connection():
    conn = sqlite3.connect(str(DB_PATH), timeout=30)
    conn.execute("PRAGMA foreign_keys=ON")
    # OFFICE_TRAINER_2026_UPGRADE
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    ensure_app_dirs()
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'learner',
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        completed INTEGER DEFAULT 0,
        completed_at TEXT,
        UNIQUE(user_id, module_id, lesson_id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quiz_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        score INTEGER NOT NULL,
        total INTEGER NOT NULL,
        percentage REAL NOT NULL,
        quiz_type TEXT DEFAULT 'module',
        taken_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        badge_name TEXT NOT NULL,
        earned_at TEXT NOT NULL,
        UNIQUE(user_id, badge_name),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT,
        lesson_id TEXT,
        note_text TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookmarks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(user_id, module_id, lesson_id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS assignments (
        id TEXT PRIMARY KEY,
        module_id TEXT NOT NULL,
        title TEXT NOT NULL,
        instructions TEXT NOT NULL,
        rubric TEXT NOT NULL,
        points INTEGER DEFAULT 100
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        assignment_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        graded_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(assignment_id) REFERENCES assignments(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS certificates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        certificate_name TEXT NOT NULL,
        certificate_path TEXT NOT NULL,
        issued_at TEXT NOT NULL,
        UNIQUE(user_id, certificate_name),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)


    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def create_user(full_name, email, password_hash, role="learner"):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO users (full_name, email, password_hash, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (full_name.strip(), email.strip().lower(), password_hash, role, datetime.utcnow().isoformat()),
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_user_by_email(email):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
    user = cur.fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()
    conn.close()
    return user


def get_all_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, full_name, email, role, created_at FROM users ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def update_user_role(user_id, role):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def mark_lesson_complete(user_id, module_id, lesson_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO lesson_progress (user_id, module_id, lesson_id, completed, completed_at)
        VALUES (?, ?, ?, 1, ?)
        ON CONFLICT(user_id, module_id, lesson_id)
        DO UPDATE SET completed = 1, completed_at = excluded.completed_at
        """,
        (user_id, module_id, lesson_id, datetime.utcnow().isoformat()),
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_completed_lessons(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT module_id, lesson_id FROM lesson_progress
        WHERE user_id = ? AND completed = 1
        """,
        (user_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return {(row["module_id"], row["lesson_id"]) for row in rows}


def save_quiz_attempt(user_id, module_id, score, total, quiz_type="module"):
    percentage = round((score / total) * 100, 2) if total else 0
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO quiz_attempts (user_id, module_id, score, total, percentage, quiz_type, taken_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, module_id, score, total, percentage, quiz_type, datetime.utcnow().isoformat()),
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()
    return percentage


def get_quiz_attempts(user_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if user_id:
        cur.execute(
            """
            SELECT * FROM quiz_attempts
            WHERE user_id = ?
            ORDER BY taken_at DESC
            """,
            (user_id,),
        )
    else:
        cur.execute("SELECT * FROM quiz_attempts ORDER BY taken_at DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def award_badge(user_id, badge_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO badges (user_id, badge_name, earned_at)
        VALUES (?, ?, ?)
        """,
        (user_id, badge_name, datetime.utcnow().isoformat()),
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_badges(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT badge_name, earned_at FROM badges WHERE user_id = ?", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def save_note(user_id, module_id, lesson_id, note_text):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO notes (user_id, module_id, lesson_id, note_text, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, module_id, lesson_id, note_text.strip(), datetime.utcnow().isoformat())
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_notes(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def add_bookmark(user_id, module_id, lesson_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO bookmarks (user_id, module_id, lesson_id, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, module_id, lesson_id, datetime.utcnow().isoformat())
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def remove_bookmark(user_id, module_id, lesson_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM bookmarks WHERE user_id = ? AND module_id = ? AND lesson_id = ?",
        (user_id, module_id, lesson_id)
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_bookmarks(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookmarks WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def seed_assignments(assignments):
    conn = get_connection()
    cur = conn.cursor()
    for item in assignments:
        cur.execute(
            """
            INSERT OR REPLACE INTO assignments (id, module_id, title, instructions, rubric, points)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (item["id"], item["module_id"], item["title"], item["instructions"], item["rubric"], item.get("points", 100))
        )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_assignments(module_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if module_id:
        cur.execute("SELECT * FROM assignments WHERE module_id = ? ORDER BY id", (module_id,))
    else:
        cur.execute("SELECT * FROM assignments ORDER BY module_id, id")
    rows = cur.fetchall()
    conn.close()
    return rows


def get_assignment(assignment_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM assignments WHERE id = ?", (assignment_id,))
    row = cur.fetchone()
    conn.close()
    return row


def create_submission(user_id, assignment_id, file_name, file_path, reflection):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO submissions (user_id, assignment_id, file_name, file_path, reflection, submitted_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, assignment_id, file_name, file_path, reflection, datetime.utcnow().isoformat())
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_submissions(user_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if user_id:
        cur.execute("""
            SELECT s.*, a.title AS assignment_title, a.module_id
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.user_id = ?
            ORDER BY s.submitted_at DESC
        """, (user_id,))
    else:
        cur.execute("""
            SELECT s.*, a.title AS assignment_title, a.module_id, u.full_name, u.email
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            JOIN users u ON s.user_id = u.id
            ORDER BY s.submitted_at DESC
        """)
    rows = cur.fetchall()
    conn.close()
    return rows


def grade_submission(submission_id, score, feedback, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE submissions
        SET score = ?, feedback = ?, status = ?, graded_at = ?
        WHERE id = ?
        """,
        (score, feedback, status, datetime.utcnow().isoformat(), submission_id)
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def save_certificate(user_id, certificate_name, certificate_path):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO certificates (user_id, certificate_name, certificate_path, issued_at)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, certificate_name, certificate_path, datetime.utcnow().isoformat())
    )

    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def get_certificates(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM certificates WHERE user_id = ? ORDER BY issued_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_user_account(user_id):
    conn = get_connection()
    cur = conn.cursor()

    # Delete related user data first.
    cur.execute("DELETE FROM lesson_progress WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM quiz_attempts WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM badges WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM notes WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM bookmarks WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM submissions WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM lesson_practice_uploads WHERE user_id = ?", (user_id,))
    cur.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'practical_attempts'")
    if cur.fetchone():
        cur.execute("DELETE FROM practical_attempts WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM certificates WHERE user_id = ?", (user_id,))
    cur.execute("DELETE FROM users WHERE id = ?", (user_id,))


    cur.execute("""
    CREATE TABLE IF NOT EXISTS lesson_practice_uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        module_id TEXT NOT NULL,
        lesson_id TEXT NOT NULL,
        file_name TEXT,
        file_path TEXT,
        reflection TEXT,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT,
        submitted_at TEXT NOT NULL,
        reviewed_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


def create_lesson_practice_upload(user_id, module_id, lesson_id, file_name, file_path, reflection):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO lesson_practice_uploads
        (user_id, module_id, lesson_id, file_name, file_path, reflection, submitted_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, module_id, lesson_id, file_name, file_path, reflection, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_lesson_practice_uploads(user_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if user_id:
        cur.execute(
            """
            SELECT * FROM lesson_practice_uploads
            WHERE user_id = ?
            ORDER BY submitted_at DESC
            """,
            (user_id,)
        )
    else:
        cur.execute(
            """
            SELECT lpu.*, u.full_name, u.email
            FROM lesson_practice_uploads lpu
            JOIN users u ON lpu.user_id = u.id
            ORDER BY lpu.submitted_at DESC
            """
        )
    rows = cur.fetchall()
    conn.close()
    return rows


def review_lesson_practice_upload(upload_id, score, feedback, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE lesson_practice_uploads
        SET score = ?, feedback = ?, status = ?, reviewed_at = ?
        WHERE id = ?
        """,
        (score, feedback, status, datetime.utcnow().isoformat(), upload_id)
    )
    conn.commit()
    conn.close()
