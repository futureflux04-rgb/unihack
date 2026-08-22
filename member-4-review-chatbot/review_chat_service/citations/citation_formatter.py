"""
Citation Formatter — Formats inline markers [[fieldId:...]] into structured clickable citation chips
"""

import re
from typing import List, Dict, Any, Tuple
from ..review.review_queue import review_queue

CITATION_REGEX = r"\[\[fieldId:([\w-]+)\]\]"

def parse_citation_tags(raw_text: str) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Finds all [[fieldId:...]] tags in the text, resolves metadata from the catalog,
    and returns cleaned text alongside structured citation objects.
    """
    citations = []
    seen_ids = set()

    for match in re.finditer(CITATION_REGEX, raw_text):
        field_id = match.group(1)
        if field_id in seen_ids:
            continue
        seen_ids.add(field_id)

        product = review_queue.find_product_by_field_id(field_id)
        if product:
            field = next((f for f in product["fields"] if f["id"] == field_id), None)
            if field:
                citations.append({
                    "field_id": field_id,
                    "field_name": field["name"],
                    "product_id": product["id"],
                    "sku": product["sku"],
                    "product_name": product["name"],
                    "label": f"{product['sku']} · {field['name']}",
                    "value": field["value"],
                    "confidence": field["confidence"],
                    "sources": field.get("sources", [])
                })

    # Clean display text by removing the raw [[fieldId:...]] markup
    clean_text = re.sub(CITATION_REGEX, "", raw_text)
    clean_text = re.sub(r"\s{2,}", " ", clean_text).strip()

    return clean_text, citations

def format_citations_in_text(text: str, field_id: str) -> str:
    """
    Appends an inline citation tag to a statement.
    """
    return f"{text} [[fieldId:{field_id}]]"
