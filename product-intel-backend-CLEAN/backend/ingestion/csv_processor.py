import csv
from pathlib import Path
from typing import Any, Dict, List, Optional


SUPPORTED_CSV_EXTENSIONS = {".csv"}
SUPPORTED_CSV_MIME_TYPES = {
    "text/csv",
    "application/vnd.ms-excel",
}


def is_csv(filename: str, content_type: Optional[str] = None) -> bool:
    """Check if the given filename or MIME type corresponds to a CSV file."""
    ext = Path(filename).suffix.lower()
    if ext in SUPPORTED_CSV_EXTENSIONS:
        return True
    if content_type and content_type.lower() in SUPPORTED_CSV_MIME_TYPES:
        return True
    return False


def parse_csv_file(file_path: Path) -> Dict[str, Any]:
    """Parse CSV file directly using Python's csv module and map fields."""
    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    with open(file_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        return {
            "product_name": None,
            "category": None,
            "material": None,
            "dimensions": None,
            "certifications": None,
            "other_specs": {},
        }

    # Map standard fields from first row
    first_row = rows[0]
    normalized_row = {
        k.strip().lower().replace(" ", "_"): (v.strip() if isinstance(v, str) else v)
        for k, v in first_row.items()
        if k is not None
    }

    def get_field(candidates: List[str]) -> Any:
        for candidate in candidates:
            if candidate in normalized_row and normalized_row[candidate]:
                return normalized_row[candidate]
        return None

    product_name = get_field(["product_name", "name", "title", "product", "item_name"])
    category = get_field(["category", "product_category", "type", "item_category"])
    material = get_field(["material", "materials", "composition"])
    dimensions = get_field(["dimensions", "dimension", "size", "measurements", "dimensions_cm", "dimensions_in"])
    certifications = get_field(["certifications", "certification", "certs", "standards", "compliance"])

    known_keys = {
        "product_name", "name", "title", "product", "item_name",
        "category", "product_category", "type", "item_category",
        "material", "materials", "composition",
        "dimensions", "dimension", "size", "measurements", "dimensions_cm", "dimensions_in",
        "certifications", "certification", "certs", "standards", "compliance",
    }

    other_specs: Dict[str, Any] = {}
    for raw_k, raw_v in first_row.items():
        if raw_k is not None:
            clean_k = raw_k.strip()
            norm_k = clean_k.lower().replace(" ", "_")
            if norm_k not in known_keys and raw_v:
                val = raw_v.strip() if isinstance(raw_v, str) else raw_v
                if val != "":
                    other_specs[clean_k] = val

    if len(rows) > 1:
        other_specs["total_rows"] = len(rows)

    return {
        "product_name": product_name,
        "category": category,
        "material": material,
        "dimensions": dimensions,
        "certifications": certifications,
        "other_specs": other_specs,
    }


def process_csv(file_path: Path) -> Dict[str, Any]:
    """Process a CSV file and return structured product extraction results."""
    return parse_csv_file(file_path)
