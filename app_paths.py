from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
DB_PATH = APP_ROOT / "office_trainer.db"
UPLOAD_DIR = APP_ROOT / "uploads"
CERTIFICATE_DIR = APP_ROOT / "certificates"
EXPORT_DIR = APP_ROOT / "exports"
TEMPLATE_DIR = APP_ROOT / "templates"

def ensure_app_dirs():
    for folder in [UPLOAD_DIR, CERTIFICATE_DIR, EXPORT_DIR, TEMPLATE_DIR]:
        folder.mkdir(parents=True, exist_ok=True)
