import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

DEFAULT_GROUND_TRUTH_PATH = Path(__file__).resolve().parent / "ground_truth.json"

def load_ground_truth(filepath: Optional[str | Path] = None) -> Dict[str, Any]:
    """
    Loads ground truth data from the specified JSON file.
    If the file does not exist, returns an empty dictionary.
    """
    path = Path(filepath) if filepath else DEFAULT_GROUND_TRUTH_PATH
    if not path.exists():
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading ground truth: {e}")
        return {}

def save_ground_truth(data: Dict[str, Any], filepath: Optional[str | Path] = None) -> None:
    """
    Saves ground truth data to the specified JSON file.
    """
    path = Path(filepath) if filepath else DEFAULT_GROUND_TRUTH_PATH
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving ground truth: {e}")

def validate_ground_truth_fields(fields: Dict[str, Any]) -> bool:
    """
    Validates that the required fields for ground truth are present.
    At minimum, we require product_name and brand.
    """
    required = ["product_name", "brand"]
    return all(req in fields and str(fields[req]).strip() != "" for req in required)

def add_ground_truth_product(
    product_id: str, 
    fields: Dict[str, str], 
    filepath: Optional[str | Path] = None
) -> None:
    """
    Adds a new product to the ground truth.
    Raises ValueError if product already exists or if validation fails.
    """
    if not product_id or not product_id.strip():
        raise ValueError("Product ID cannot be empty.")
    
    if not validate_ground_truth_fields(fields):
        raise ValueError("Invalid ground truth fields. Must include 'product_name' and 'brand'.")
        
    data = load_ground_truth(filepath)
    if product_id in data:
        raise ValueError(f"Product '{product_id}' already exists in ground truth. Use update instead.")
        
    data[product_id] = {
        "product_id": str(product_id),
        "fields": {k: str(v) for k, v in fields.items()}
    }
    save_ground_truth(data, filepath)

def update_ground_truth_product(
    product_id: str, 
    fields: Dict[str, str], 
    filepath: Optional[str | Path] = None
) -> None:
    """
    Updates an existing product in the ground truth.
    Raises ValueError if product does not exist or if validation fails.
    """
    if not product_id:
        raise ValueError("Product ID cannot be empty.")
        
    data = load_ground_truth(filepath)
    if product_id not in data:
        raise ValueError(f"Product '{product_id}' does not exist in ground truth.")
        
    # Merge existing fields with new ones
    current_fields = data[product_id]["fields"]
    merged_fields = {**current_fields, **fields}
    
    if not validate_ground_truth_fields(merged_fields):
        raise ValueError("Invalid ground truth fields. Must include 'product_name' and 'brand'.")
        
    data[product_id]["fields"] = {k: str(v) for k, v in merged_fields.items()}
    save_ground_truth(data, filepath)
