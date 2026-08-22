"""
Document Loader — Ingests catalog products and extraction evidence for RAG indexing
"""

from typing import List, Dict, Any
from ..review.review_queue import review_queue

def load_catalog_documents() -> List[Dict[str, Any]]:
    """
    Extracts structured catalog items and field metadata for ingestion into the RAG pipeline.
    """
    documents = []
    for product_id, product in review_queue.catalog.items():
        for field in product.get("fields", []):
            sources_summary = "\n".join([
                f"- [{s.get('type', 'DOC').upper()}] {s.get('doc')} ({s.get('loc')}): {s.get('snippet', '').replace('<mark>', '').replace('</mark>', '')}"
                for s in field.get("sources", [])
            ])
            
            doc_text = (
                f"Product: {product['name']} (SKU: {product['sku']})\n"
                f"Category: {product['category']}\n"
                f"Field: {field['name']}\n"
                f"Extracted Value: {field['value']}\n"
                f"Confidence Score: {int(field['confidence'] * 100)}%\n"
                f"Conflict Status: {'Conflict Detected - ' + field.get('conflictNote', '') if field.get('conflict') else 'Clean / No Conflict'}\n"
                f"AI Extraction Reasoning: {field.get('reasoning', '')}\n"
                f"Sources:\n{sources_summary}"
            )

            documents.append({
                "id": f"{product['id']}_{field['id']}",
                "product_id": product["id"],
                "sku": product["sku"],
                "product_name": product["name"],
                "category": product["category"],
                "field_id": field["id"],
                "field_name": field["name"],
                "field_value": field["value"],
                "confidence": field["confidence"],
                "conflict": field.get("conflict", False),
                "sources": field.get("sources", []),
                "text": doc_text
            })
    return documents
