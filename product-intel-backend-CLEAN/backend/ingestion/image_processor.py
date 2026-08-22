from pathlib import Path
from typing import Any, Dict, Optional


SUPPORTED_IMAGE_EXTENSIONS = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

SUPPORTED_IMAGE_MIME_TYPES = {
    "image/png": "image/png",
    "image/jpeg": "image/jpeg",
    "image/jpg": "image/jpeg",
    "image/webp": "image/webp",
    "image/gif": "image/gif",
}


def is_image(filename: str, content_type: Optional[str] = None) -> bool:
    """Check if the given filename or MIME type corresponds to a supported image."""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_IMAGE_EXTENSIONS:
        return True
    if content_type and content_type.lower() in SUPPORTED_IMAGE_MIME_TYPES:
        return True
    return False


def get_image_mime_type(file_path: Path) -> str:
    """Determine MIME type for an image file."""
    ext = file_path.suffix.lower()
    return SUPPORTED_IMAGE_EXTENSIONS.get(ext, "image/jpeg")


def process_image(file_path: Path) -> Dict[str, Any]:
    """
    Process an image file and return basic metadata.
    Detailed extraction is orchestrated by the extraction service.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Image file not found: {file_path}")

    return {
        "file_path": str(file_path),
        "file_name": file_path.name,
        "file_size": file_path.stat().st_size,
        "mime_type": get_image_mime_type(file_path),
    }
