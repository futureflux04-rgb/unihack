from pathlib import Path
from typing import Any, Dict, Optional


SUPPORTED_EXCEL_EXTENSIONS = {".xlsx", ".xls"}
SUPPORTED_EXCEL_MIME_TYPES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
}


def is_excel(filename: str, content_type: Optional[str] = None) -> bool:
    """Check if the given filename or MIME type corresponds to an Excel document."""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_EXCEL_EXTENSIONS:
        return True
    if content_type and content_type.lower() in SUPPORTED_EXCEL_MIME_TYPES:
        return True
    return False


def parse_excel_file(file_path: Path) -> Dict[str, Any]:
    """
    Stub function for Excel file parsing.
    TODO: Implement sheet extraction and table parsing using openpyxl or pandas.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {file_path}")

    return {
        "status": "pending_implementation",
        "message": "Excel processing module is a stub and will be implemented in future iterations.",
        "file_name": file_path.name,
        "product_name": None,
        "category": None,
        "material": None,
        "dimensions": None,
        "certifications": None,
        "other_specs": {},
    }


def process_excel(file_path: Path) -> Dict[str, Any]:
    """
    Process an Excel (.xlsx / .xls) file.
    TODO: Implement complete extraction workflow.
    """
    return parse_excel_file(file_path)
