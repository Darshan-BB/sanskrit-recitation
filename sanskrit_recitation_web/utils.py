from pathlib import Path
from typing import Optional


ALLOWED_EXTENSIONS = {"txt"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def read_uploaded_text(file_storage) -> str:
    """Read uploaded text file as UTF-8 with graceful fallback."""
    raw_content = file_storage.read()
    if isinstance(raw_content, bytes):
        return raw_content.decode("utf-8", errors="replace")
    return str(raw_content)


def ensure_generated_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def load_default_sample_verse(sample_path: Path) -> str:
    if not sample_path.exists():
        return "वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ । निर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा ॥"

    content = sample_path.read_text(encoding="utf-8", errors="replace").strip()
    return content or "वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ । निर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा ॥"
