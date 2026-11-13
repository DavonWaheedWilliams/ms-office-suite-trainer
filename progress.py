from content import COURSE, get_total_lessons
from database import get_completed_lessons, get_quiz_attempts, get_badges, award_badge, get_submissions
# OFFICE_TRAINER_2026_UPGRADE


def calculate_progress(user_id):
    completed = get_completed_lessons(user_id)
    total_lessons = get_total_lessons()
    completed_count = len(completed)
    percentage = round((completed_count / total_lessons) * 100, 1) if total_lessons else 0

    module_progress = {}
    for module_id, module in COURSE.items():
        lesson_ids = [lesson["id"] for lesson in module["lessons"]]
        done = sum(1 for lesson_id in lesson_ids if (module_id, lesson_id) in completed)
        total = len(lesson_ids)
        module_progress[module_id] = {
            "title": module["title"],
            "completed": done,
            "total": total,
            "percentage": round((done / total) * 100, 1) if total else 0
        }

    return {
        "completed_count": completed_count,
        "total_lessons": total_lessons,
        "percentage": percentage,
        "module_progress": module_progress
    }


def update_badges(user_id):
    progress = calculate_progress(user_id)
    attempts = get_quiz_attempts(user_id)
    submissions = get_submissions(user_id)

    if progress["completed_count"] >= 1:
        award_badge(user_id, "First Lesson Complete")
    if progress["percentage"] >= 25:
        award_badge(user_id, "Office Foundations")
    if progress["percentage"] >= 50:
        award_badge(user_id, "Workplace Builder")
    if progress["percentage"] >= 75:
        award_badge(user_id, "Office Power User")
    if progress["percentage"] >= 100:
        award_badge(user_id, "MS Office Ready")

    passed_quizzes = [a for a in attempts if a["percentage"] >= 80 and a["quiz_type"] == "module"]
    if len({a["module_id"] for a in passed_quizzes}) >= 3:
        award_badge(user_id, "Quiz Performer")
    if len({a["module_id"] for a in passed_quizzes}) >= 7:
        award_badge(user_id, "Assessment Master")

    passed_final = [a for a in attempts if a["quiz_type"] == "final" and a["percentage"] >= 80]
    if passed_final:
        award_badge(user_id, "Final Exam Passed")

    graded_submissions = [s for s in submissions if s["score"] is not None and s["score"] >= 80]
    if len({a["assignment_id"] for a in graded_submissions}) >= 3:
        award_badge(user_id, "Assignment Performer")
    if len({a["assignment_id"] for a in graded_submissions}) >= 8:
        award_badge(user_id, "Capstone Ready")

    return get_badges(user_id)


def certificate_eligible(user_id):
    progress = calculate_progress(user_id)
    attempts = get_quiz_attempts(user_id)
    submissions = get_submissions(user_id)

    has_all_lessons = progress["percentage"] >= 100
    has_final_pass = any(a["quiz_type"] == "final" and a["percentage"] >= 80 for a in attempts)
    strong_assignments = len({s["assignment_id"] for s in submissions if s["score"] is not None and s["score"] >= 80}) >= 5

    return has_all_lessons and has_final_pass and strong_assignments
