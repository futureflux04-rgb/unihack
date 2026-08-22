"""
Chunker — Transforms raw catalog documents into retrieval-optimized semantic chunks
"""

from typing import List, Dict, Any

def chunk_catalog_fields(documents: List[Dict[str, Any]], chunk_size: int = 500) -> List[Dict[str, Any]]:
    """
    Produces atomic field-level and product-level semantic chunks preserving citation anchors.
    """
    chunks = []
    for doc in documents:
        # Field-level chunk
        chunks.append({
            "chunk_id": f"chunk_{doc['id']}",
            "text": doc["text"],
            "metadata": {
                "product_id": doc["product_id"],
                "sku": doc["sku"],
                "product_name": doc["product_name"],
                "category": doc["category"],
                "field_id": doc["field_id"],
                "field_name": doc["field_name"],
                "field_value": doc["field_value"],
                "confidence": doc["confidence"],
                "conflict": doc["conflict"],
                "sources": doc["sources"]
            }
        })
    return chunks
