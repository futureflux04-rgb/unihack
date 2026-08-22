import json
from typing import Dict, Any, Optional, List
from knowledge_service.traceability.bounding_box import validate_bbox

def format_pdf_location(page_number: int, bbox: Optional[List[float]] = None) -> Dict[str, Any]:
    """
    Formats location metadata for a PDF source.
    """
    loc = {
        "type": "pdf",
        "page_number": int(page_number),
        "location_summary": f"page_{page_number}"
    }
    if bbox:
        if len(bbox) == 4 and validate_bbox(*bbox):
            loc["bbox"] = [float(c) for c in bbox]
    return loc

def format_image_location(bbox: List[float]) -> Dict[str, Any]:
    """
    Formats location metadata for an image source.
    """
    if len(bbox) != 4 or not validate_bbox(*bbox):
        raise ValueError(f"Invalid bounding box coordinates for image: {bbox}")
        
    return {
        "type": "image",
        "bbox": [float(c) for c in bbox],
        "location_summary": f"coordinates_[{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}]"
    }

def format_csv_location(row: int, column: str | int) -> Dict[str, Any]:
    """
    Formats location metadata for a CSV source.
    """
    return {
        "type": "csv",
        "row": int(row),
        "column": str(column),
        "location_summary": f"row_{row}_col_{column}"
    }

def format_excel_location(sheet: str, cell: str) -> Dict[str, Any]:
    """
    Formats location metadata for an Excel source.
    """
    return {
        "type": "excel",
        "sheet": str(sheet),
        "cell": str(cell),
        "location_summary": f"sheet_{sheet}_cell_{cell}"
    }

def format_url_location(section: str, paragraph: Optional[int] = None) -> Dict[str, Any]:
    """
    Formats location metadata for a URL source.
    """
    summary = f"section_{section}"
    if paragraph is not None:
        summary += f"_para_{paragraph}"
        
    return {
        "type": "url",
        "section": str(section),
        "paragraph": int(paragraph) if paragraph is not None else None,
        "location_summary": summary
    }

def parse_source_location(location_str: Optional[str]) -> Dict[str, Any]:
    """
    Safely parses a source_location string (e.g. stored as JSON) or returns a generic dict representation.
    """
    if not location_str:
        return {}
    try:
        return json.loads(location_str)
    except json.JSONDecodeError:
        # Fallback if stored as plain text
        return {"raw": location_str, "location_summary": location_str}
