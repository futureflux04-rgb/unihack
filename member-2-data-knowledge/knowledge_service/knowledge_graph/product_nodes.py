from typing import Dict, Any

def build_product_node_attrs(
    product_id: str,
    name: str,
    brand: str,
    category: str,
    sku: str | None = None
) -> Dict[str, Any]:
    """
    Constructs a dictionary of attributes for a Product node.
    Validates that required fields are present.
    """
    if not product_id or not name:
        raise ValueError("product_id and name are required for a Product node.")
    if not brand:
        raise ValueError("brand is required for a Product node.")
    if not category:
        raise ValueError("category is required for a Product node.")
        
    return {
        "id": str(product_id),
        "name": str(name),
        "brand": str(brand),
        "category": str(category),
        "sku": str(sku) if sku else "",
        "node_type": "Product"
    }
