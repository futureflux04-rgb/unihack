import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
CORRECTIONS_FILE = DATA_DIR / "corrections.json"


def ensure_corrections_file() -> None:
    """Ensure data directory and corrections.json file exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CORRECTIONS_FILE.exists():
        with open(CORRECTIONS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)


def read_corrections() -> Dict[str, List[Dict[str, Any]]]:
    """Read corrections from the JSON storage file."""
    ensure_corrections_file()
    try:
        with open(CORRECTIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            return {}
    except Exception:
        return {}


def write_corrections(data: Dict[str, List[Dict[str, Any]]]) -> None:
    """Write corrections to the JSON storage file."""
    ensure_corrections_file()
    with open(CORRECTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def save_correction_entry(
    category: str,
    field_name: str,
    wrong_value: str,
    corrected_value: str,
) -> Dict[str, Any]:
    """
    Save a new correction entry for a specific category into corrections.json.
    """
    data = read_corrections()
    clean_cat = category.strip()

    # Match existing category key case-insensitively or use provided casing
    matched_key = clean_cat
    for existing_key in data.keys():
        if existing_key.lower() == clean_cat.lower():
            matched_key = existing_key
            break

    if matched_key not in data or not isinstance(data[matched_key], list):
        data[matched_key] = []

    new_entry = {
        "field_name": field_name,
        "wrong_value": wrong_value,
        "corrected_value": corrected_value,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    data[matched_key].append(new_entry)
    write_corrections(data)

    return {
        "category": matched_key,
        "entry": new_entry,
    }
