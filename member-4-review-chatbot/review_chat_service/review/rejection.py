"""
Rejection Module — Rejects invalid extraction fields and routes back for re-extraction
"""

from typing import Dict, Any
from datetime import datetime
from .review_queue import review_queue

def reject_field(field_id: str, reason: str = "", reviewer_id: str = "Member-4") -> Dict[str, Any]:
    product = review_queue.find_product_by_field_id(field_id)
    if not product:
        raise ValueError(f"Field {field_id} not found in catalog")

    field = next(f for f in product["fields"] if f["id"] == field_id)

    decision = {
        "action": "reject",
        "field_id": field_id,
        "product_id": product["id"],
        "sku": product["sku"],
        "field_name": field["name"],
        "rejected_value": field["value"],
        "confidence": field["confidence"],
        "reason": reason or "Value marked as incorrect / unsupported by source evidence",
        "reviewer_id": reviewer_id,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

    review_queue.decisions[field_id] = decision
    return {
        "status": "success",
        "message": f"Field '{field['name']}' rejected and flagged for re-extraction",
        "decision": decision
    }
