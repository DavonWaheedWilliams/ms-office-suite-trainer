# MS Office Suite Proficiency Trainer

A complete Python Streamlit training platform for Microsoft Office Suite workplace readiness.

This upgraded version includes lessons, quizzes, assignments, uploads, role-based login, admin dashboard, final exam, certificates, notes, bookmarks, templates, glossary, search, and CSV reports.

## Core Features

- Beautiful Streamlit interface
- User registration and login
- First registered user becomes Admin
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

The first account created becomes the Admin account.

After that, new accounts become Learners by default.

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

The first registered account becomes Admin.
