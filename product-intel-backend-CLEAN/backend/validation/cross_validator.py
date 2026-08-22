from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field

from backend.validation.confidence import compute_field_confidence, normalize_value


class ValidateRequest(BaseModel):
    sources: List[Dict[str, Any]] = Field(
        ...,
        description="List of extracted field dictionaries from multiple sources",
        min_length=1,
    )


class FieldValidation(BaseModel):
    value: Any = Field(None, description="Chosen value for the field")
    confidence: float = Field(..., description="Confidence score")
    conflicts: Optional[List[Dict[str, Any]]] = Field(
        None, description="List of differing source values if conflicts exist"
    )


STANDARD_ORDER = [
    "product_name",
    "category",
    "material",
    "dimensions",
    "certifications",
    "other_specs",
]


def validate_fields(sources: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Validate and merge extracted product fields across multiple sources.

    Parameters:
        sources (List[Dict[str, Any]]): List of extracted field dicts from different sources.

    Returns:
        Dict[str, Dict[str, Any]]: Validated fields with chosen value, confidence score, and conflicts list.
    """
    if not sources:
        return {}

    # Order standard fields first for consistent presentation, then any custom keys
    all_fields: List[str] = []

    for key in STANDARD_ORDER:
        if any(key in s for s in sources):
            all_fields.append(key)

    for s in sources:
        for key in s.keys():
            if key not in all_fields:
                all_fields.append(key)

    results: Dict[str, Dict[str, Any]] = {}

    for field in all_fields:
        # Collect non-null, non-empty values from sources that provide this field
        valid_entries: List[Tuple[int, Any, str]] = []
        for idx, source in enumerate(sources):
            if field in source:
                val = source[field]
                # A field is considered provided if not None and not empty string
                if val is not None and val != "":
                    norm_val = normalize_value(val)
                    valid_entries.append((idx, val, norm_val))

        results[field] = compute_field_confidence(valid_entries)

    return results
