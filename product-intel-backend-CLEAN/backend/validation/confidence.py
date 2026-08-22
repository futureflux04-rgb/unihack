from collections import Counter
from typing import Any, Dict, List, Optional, Tuple


CONFIDENCE_AGREEMENT = 0.95
CONFIDENCE_SINGLE_SOURCE = 0.7
CONFIDENCE_MISSING = 0.7
CONFIDENCE_CONFLICT = 0.4


def normalize_value(val: Any) -> str:
    """Normalize a value for case-insensitive, whitespace-normalized comparison."""
    if val is None:
        return ""
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, list):
        # Normalize each item, sort, and join for deterministic comparison
        normalized_items = [normalize_value(x) for x in val if x is not None]
        return ", ".join(sorted(normalized_items))
    if isinstance(val, dict):
        # Sort dict keys and normalize values for deterministic comparison
        return str(sorted((k.strip().lower(), normalize_value(v)) for k, v in val.items()))
    # String normalization: lowercase and collapse consecutive whitespaces
    return " ".join(str(val).strip().lower().split())


def compute_field_confidence(
    valid_entries: List[Tuple[int, Any, str]]
) -> Dict[str, Any]:
    """
    Compute chosen value, confidence score, and conflicts given valid source entries.

    Parameters:
        valid_entries: List of tuples (source_index, raw_value, normalized_value)

    Returns:
        Dict containing "value", "confidence", and "conflicts"
    """
    # Case 1: No source provided a valid value for this field
    if not valid_entries:
        return {
            "value": None,
            "confidence": CONFIDENCE_MISSING,
            "conflicts": None,
        }

    # Case 2: Only one source has a valid value for this field
    if len(valid_entries) == 1:
        _, raw_val, _ = valid_entries[0]
        return {
            "value": raw_val,
            "confidence": CONFIDENCE_SINGLE_SOURCE,
            "conflicts": None,
        }

    # Case 3: Multiple sources provide a value for this field
    distinct_norm_values = set(norm for _, _, norm in valid_entries)

    if len(distinct_norm_values) == 1:
        # All sources agree (values match under normalized comparison)
        chosen_value = valid_entries[0][1]
        return {
            "value": chosen_value,
            "confidence": CONFIDENCE_AGREEMENT,
            "conflicts": None,
        }
    else:
        # Values disagree across sources
        # Choose majority value, or first if tied
        norm_counts = Counter(norm for _, _, norm in valid_entries)
        majority_norm, _ = norm_counts.most_common(1)[0]
        chosen_value = next(raw for _, raw, norm in valid_entries if norm == majority_norm)

        conflicts: List[Dict[str, Any]] = [
            {"source_index": idx, "value": raw_val}
            for idx, raw_val, _ in valid_entries
        ]

        return {
            "value": chosen_value,
            "confidence": CONFIDENCE_CONFLICT,
            "conflicts": conflicts,
        }
