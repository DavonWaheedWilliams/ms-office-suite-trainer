# MS Office Suite Proficiency Trainer

A complete Python Streamlit training platform for Microsoft Office Suite workplace readiness.

This upgraded version includes lessons, quizzes, assignments, uploads, role-based login, admin dashboard, final exam, certificates, notes, bookmarks, templates, glossary, search, and CSV reports.

## Core Features

- Beautiful Streamlit interface
- User registration and login
- First administrator requires a private bootstrap token
- Role-based access: learner, instructor, admin
- Secure password hashing with Python standard library
- SQLite database
- Microsoft Word training
- Microsoft Excel training
- Microsoft PowerPoint training
- Microsoft Outlook training
- Microsoft Teams training
- Microsoft OneDrive training
- Microsoft Access training
- Workplace capstone module
- 30 quiz questions per module
- 100-question mixed final exam
- Hands-on assignments
- File upload submissions
- Lesson-level practice task uploads
- Instructor/admin grading
- Feedback and revision status
- Notes
- Bookmarks
- Glossary
- Downloadable templates
- Badge system
- HTML certificate generation
- Admin dashboard
- Delete learner/instructor/admin accounts
- CSV export reports

## Folder Structure

```text
ms_office_suite_trainer_top_notch/
│
├── app.py
├── auth.py
├── certificates.py
├── content.py
├── database.py
├── extensions.py
├── progress.py
├── styles.py
├── ui.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
├── uploads/
├── certificates/
└── exports/
```

## Setup

Create and activate a virtual environment.

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Mac/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install requirements:

```bash
python -m pip install -r requirements.txt
```

Run:

```bash
python -m streamlit run app.py
```

## First Account

The first administrator must use the private setup code.

New accounts become Learners by default.

Admin users can change roles in the Admin Dashboard.

## Certificate Rules

A learner qualifies for the certificate after:

- 100 percent lesson completion
- Final exam score of 80 percent or higher
- At least 5 graded assignments with a score of 80 or higher

The certificate downloads as an HTML file that can be printed or saved as PDF from the browser.

## Local Database

The app creates this file after launch:

```text
office_trainer.db
```

Delete it only when you want to reset all users, scores, uploads, and progress.

## Deployment Notes

SQLite works for local use and demos.

For a public production app, upgrade to PostgreSQL using Render, Railway, Supabase, or another hosted database.

## Suggested Next Production Upgrades

- Password reset by email
- Email verification
- PostgreSQL database
- Cloud file storage
- Full content editor
- PDF certificate generation
- Microsoft Graph API integration
- AI tutor assistant
- SCORM/LMS export


## Streamlit Cloud Ready

This version includes runtime.txt, .streamlit/config.toml, app_paths.py, automatic folder creation, safe SQLite paths, stable package versions, and GitHub-ready ignore rules.

Deploy with main file:

```text
app.py
```

The first administrator must use the private setup code.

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
