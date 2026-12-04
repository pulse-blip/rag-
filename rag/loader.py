from pathlib import Path
from pypdf import PdfReader
from docx import Document

def extract_text(path: Path) -> str:
    """Извлекает текст из PDF / DOCX / TXT / MD."""
    ext = path.suffix.lower()
    try:
        if ext == ".pdf":
            reader = PdfReader(str(path))
            return "\n".join((page.extract_text() or "") for page in reader.pages)
        if ext == ".docx":
            doc = Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        if ext in {".txt", ".md"}:
            return path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"[loader] Ошибка {path.name}: {e}")
    return ""
