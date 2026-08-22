from typing import Dict, Any

def build_category_node_attrs(category_name: str) -> Dict[str, Any]:
    """
    Constructs a dictionary of attributes for a Category node.
    Enforces dynamic categories rather than hard-coded sets.
    """
    if not category_name or not category_name.strip():
        raise ValueError("Category name cannot be empty.")
        
    cleaned_name = category_name.strip()
    # Unique node ID based on normalized name
    node_id = f"category_{cleaned_name.lower().replace(' ', '_')}"
    
    return {
        "id": node_id,
        "name": cleaned_name,
        "node_type": "Category"
    }
