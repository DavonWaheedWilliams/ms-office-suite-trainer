from pathlib import Path
from app_paths import CERTIFICATE_DIR, ensure_app_dirs
from datetime import datetime
from database import save_certificate, get_quiz_attempts, get_submissions
from progress import calculate_progress


def generate_certificate(user):
    ensure_app_dirs()
    cert_dir = CERTIFICATE_DIR
    cert_dir.mkdir(exist_ok=True)

    safe_name = "".join(ch for ch in user["full_name"] if ch.isalnum() or ch in (" ", "_", "-")).strip().replace(" ", "_")
    filename = f"{safe_name}_ms_office_certificate.html"
    path = cert_dir / filename

    progress = calculate_progress(user["id"])
    attempts = get_quiz_attempts(user["id"])
    submissions = get_submissions(user["id"])
    final_scores = [a["percentage"] for a in attempts if a["quiz_type"] == "final"]
    best_final = max(final_scores) if final_scores else 0
    graded = [s["score"] for s in submissions if s["score"] is not None]
    avg_assignment = round(sum(graded) / len(graded), 1) if graded else 0
    issued = datetime.now().strftime("%B %d, %Y")

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>MS Office Suite Certificate</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #eef2ff, #fdf2f8);
                padding: 48px;
            }}
            .certificate {{
                background: white;
                border: 12px solid #2563eb;
                border-radius: 28px;
                padding: 56px;
                text-align: center;
                box-shadow: 0 24px 80px rgba(15, 23, 42, 0.18);
            }}
            h1 {{
                color: #1e3a8a;
                font-size: 44px;
                margin-bottom: 8px;
            }}
            h2 {{
                color: #111827;
                font-size: 34px;
                margin: 18px 0;
            }}
            .subtitle {{
                color: #475569;
                font-size: 18px;
            }}
            .skills {{
                margin-top: 28px;
                color: #334155;
                font-size: 16px;
                line-height: 1.7;
            }}
            .stats {{
                margin-top: 32px;
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 18px;
            }}
            .stat {{
                background: #eef2ff;
                border-radius: 18px;
                padding: 18px;
                color: #1e3a8a;
                font-weight: bold;
            }}
            .date {{
                margin-top: 40px;
                color: #475569;
            }}
        </style>
    </head>
    <body>
        <div class="certificate">
            <h1>Certificate of Completion</h1>
            <p class="subtitle">Microsoft Office Suite Workplace Proficiency Trainer</p>
            <p class="subtitle">This certificate is awarded to</p>
            <h2>{user["full_name"]}</h2>
            <p class="subtitle">for completing workplace-readiness training across Microsoft Word, Excel, PowerPoint, Outlook, Teams, OneDrive, Access, and integrated capstone tasks.</p>

            <div class="stats">
                <div class="stat">Lesson Progress<br>{progress["percentage"]}%</div>
                <div class="stat">Best Final Exam<br>{best_final}%</div>
                <div class="stat">Assignment Average<br>{avg_assignment}%</div>
            </div>

            <div class="skills">
                Skills covered: document formatting, spreadsheet analysis, charts, PivotTables, presentations, email management, calendar scheduling, collaboration, cloud file sharing, database foundations, and workplace project completion.
            </div>

            <p class="date">Issued on {issued}</p>
        </div>
    </body>
    </html>
    """

    path.write_text(html, encoding="utf-8")
    save_certificate(user["id"], "MS Office Suite Workplace Proficiency Certificate", str(path))
    return path
