from pathlib import Path
from typing import Any, Dict, Optional


SUPPORTED_PDF_EXTENSIONS = {".pdf"}
SUPPORTED_PDF_MIME_TYPES = {"application/pdf"}


def is_pdf(filename: str, content_type: Optional[str] = None) -> bool:
    """Check if the given filename or MIME type corresponds to a PDF document."""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_PDF_EXTENSIONS:
        return True
    if content_type and content_type.lower() in SUPPORTED_PDF_MIME_TYPES:
        return True
    return False


def get_pdf_mime_type() -> str:
    """Return standard MIME type for PDF documents."""
    return "application/pdf"


def process_pdf(file_path: Path) -> Dict[str, Any]:
    """
    Process a PDF file and return basic metadata.
    Detailed extraction is orchestrated by the extraction service.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    return {
        "file_path": str(file_path),
        "file_name": file_path.name,
        "file_size": file_path.stat().st_size,
        "mime_type": get_pdf_mime_type(),
    }
