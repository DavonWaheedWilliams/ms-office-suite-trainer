# Streamlit Cloud Deployment

Use these settings:

Repository: your GitHub repo
Branch: main
Main file path: app.py
Python version: python-3.12 from runtime.txt

Required files:
app.py, auth.py, database.py, ui.py, content.py, extensions.py, styles.py, certificates.py, progress.py, app_paths.py, requirements.txt, runtime.txt, .streamlit/config.toml, templates/

Do not commit live user data:
office_trainer.db, uploads/, certificates/, exports/

The first account created becomes Admin.

Streamlit Community Cloud storage is temporary. For heavy real-world use, move the database and uploaded files to hosted services.
