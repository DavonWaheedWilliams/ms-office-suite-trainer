"""Validate and safely save student artifacts from Streamlit uploads."""
from __future__ import annotations
from pathlib import Path
from uuid import uuid4

ALLOWED = {".docx", ".xlsx", ".pptx", ".pdf", ".txt", ".csv", ".accdb", ".png", ".jpg", ".jpeg"}
MAX_SIZE = 12 * 1024 * 1024


def store_upload(file, folder: Path, prefix: str) -> Path:
    suffix = Path(file.name).suffix.lower()
    if suffix not in ALLOWED:
        raise ValueError("Unsupported file type. Use Office files, PDF, CSV, text, or an image.")
    contents = file.getvalue()
    if not contents:
        raise ValueError("The file is empty.")
    if len(contents) > MAX_SIZE:
        raise ValueError("File exceeds the 12 MB limit.")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    # The client's filename never becomes a filesystem path.
    target = folder / f"{prefix}_{uuid4().hex}{suffix}"
    target.write_bytes(contents)
    return target
