from typing import Any, Dict, List
from backend.active_learning.corrections import read_corrections


def get_few_shot_examples(category: str, max_examples: int = 3) -> List[str]:
    """
    Retrieve formatted few-shot correction examples for a given product category.

    Parameters:
        category (str): Product category to look up.
        max_examples (int): Maximum number of most recent examples to return (default: 3).

    Returns:
        List[str]: List of human-readable few-shot correction strings.
    """
    if not category:
        return []

    data = read_corrections()
    norm_category = category.strip().lower()

    # Find matching category entries case-insensitively
    entries: List[Dict[str, Any]] = []
    for cat_key, cat_entries in data.items():
        if cat_key.strip().lower() == norm_category:
            if isinstance(cat_entries, list):
                entries.extend(cat_entries)

    if not entries:
        return []

    # Get the most recent corrections up to max_examples
    recent_entries = entries[-max_examples:]

    examples: List[str] = []
    for item in recent_entries:
        field_name = item.get("field_name", "")
        wrong_val = item.get("wrong_value", "")
        corr_val = item.get("corrected_value", "")
        example_str = (
            f"For field '{field_name}', the value was incorrectly extracted as '{wrong_val}' "
            f"— the correct value is '{corr_val}'."
        )
        examples.append(example_str)

    return examples
