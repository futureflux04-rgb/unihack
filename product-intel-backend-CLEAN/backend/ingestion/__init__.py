import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, Optional
from fastapi import HTTPException, UploadFile, status

from backend.ingestion.pdf_processor import (
    is_pdf,
    process_pdf,
    get_pdf_mime_type,
    SUPPORTED_PDF_EXTENSIONS,
    SUPPORTED_PDF_MIME_TYPES,
)
from backend.ingestion.image_processor import (
    is_image,
    process_image,
    get_image_mime_type,
    SUPPORTED_IMAGE_EXTENSIONS,
    SUPPORTED_IMAGE_MIME_TYPES,
)
from backend.ingestion.csv_processor import (
    is_csv,
    process_csv,
    parse_csv_file,
    SUPPORTED_CSV_EXTENSIONS,
    SUPPORTED_CSV_MIME_TYPES,
)
from backend.ingestion.excel_processor import (
    is_excel,
    process_excel,
    parse_excel_file,
    SUPPORTED_EXCEL_EXTENSIONS,
    SUPPORTED_EXCEL_MIME_TYPES,
)
from backend.ingestion.url_processor import (
    is_valid_url,
    process_url,
    fetch_url_content,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_EXTENSIONS = {
    **{ext: "pdf" for ext in SUPPORTED_PDF_EXTENSIONS},
    **{ext: "image" for ext in SUPPORTED_IMAGE_EXTENSIONS},
    **{ext: "csv" for ext in SUPPORTED_CSV_EXTENSIONS},
    **{ext: "excel" for ext in SUPPORTED_EXCEL_EXTENSIONS},
}

SUPPORTED_MIME_TYPES = {
    **{mime: "pdf" for mime in SUPPORTED_PDF_MIME_TYPES},
    **{mime: "image" for mime in SUPPORTED_IMAGE_MIME_TYPES},
    **{mime: "csv" for mime in SUPPORTED_CSV_MIME_TYPES},
    **{mime: "excel" for mime in SUPPORTED_EXCEL_MIME_TYPES},
}


def detect_file_type(filename: str, content_type: Optional[str] = None) -> Optional[str]:
    """Detect supported file type from filename extension or content type."""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_EXTENSIONS:
        return SUPPORTED_EXTENSIONS[ext]

    if content_type and content_type.lower() in SUPPORTED_MIME_TYPES:
        return SUPPORTED_MIME_TYPES[content_type.lower()]

    return None


def find_uploaded_file(file_id: str) -> Optional[Path]:
    """Find the uploaded file in /uploads matching the file_id prefix or exact filename."""
    # Check exact match first
    exact_path = UPLOAD_DIR / file_id
    if exact_path.exists() and exact_path.is_file():
        return exact_path

    # Search for files starting with file_id
    matches = list(UPLOAD_DIR.glob(f"{file_id}*"))
    for file in matches:
        if file.is_file() and not file.name.startswith("."):
            return file

    return None


async def save_uploaded_file(file: UploadFile) -> Dict[str, str]:
    """Validate, save uploaded file to disk with UUID filename, and return metadata."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided in upload request.",
        )

    file_type = detect_file_type(file.filename, file.content_type)
    if not file_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Supported formats: PDF, PNG, JPG/JPEG, CSV.",
        )

    file_id = str(uuid.uuid4())
    ext = Path(file.filename).suffix.lower()
    saved_filename = f"{file_id}{ext}"
    saved_path = UPLOAD_DIR / saved_filename

    try:
        with open(saved_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}",
        )
    finally:
        await file.close()

    return {
        "file_id": file_id,
        "original_filename": file.filename,
        "file_type": file_type,
    }


__all__ = [
    "BASE_DIR",
    "UPLOAD_DIR",
    "detect_file_type",
    "find_uploaded_file",
    "save_uploaded_file",
    "is_pdf",
    "process_pdf",
    "get_pdf_mime_type",
    "is_image",
    "process_image",
    "get_image_mime_type",
    "is_csv",
    "process_csv",
    "parse_csv_file",
    "is_excel",
    "process_excel",
    "parse_excel_file",
    "is_valid_url",
    "process_url",
    "fetch_url_content",
]
