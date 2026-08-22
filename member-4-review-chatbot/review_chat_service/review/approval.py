"""
Approval Module — Processes single & batch approvals and triggers downstream catalog publishing
"""

from typing import Dict, Any, List
from datetime import datetime
from .review_queue import review_queue
from ..config import settings

def approve_field(field_id: str, reviewer_id: str = "Member-4") -> Dict[str, Any]:
    product = review_queue.find_product_by_field_id(field_id)
    if not product:
        raise ValueError(f"Field {field_id} not found in catalog")

    field = next(f for f in product["fields"] if f["id"] == field_id)

    decision = {
        "action": "accept",
        "field_id": field_id,
        "product_id": product["id"],
        "sku": product["sku"],
        "field_name": field["name"],
        "approved_value": field["value"],
        "confidence": field["confidence"],
        "reviewer_id": reviewer_id,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

    review_queue.decisions[field_id] = decision
    return {
        "status": "success",
        "message": f"Field '{field['name']}' approved successfully",
        "decision": decision
    }

def batch_approve_fields(product_id: str, min_confidence: float = 0.75, reviewer_id: str = "Member-4") -> Dict[str, Any]:
    product = review_queue.catalog.get(product_id)
    if not product:
        raise ValueError(f"Product {product_id} not found")

    approved_count = 0
    approved_fields = []

    for f in product["fields"]:
        if f["id"] not in review_queue.decisions and f.get("confidence", 0) >= min_confidence and not f.get("conflict", False):
            decision = {
                "action": "accept",
                "field_id": f["id"],
                "product_id": product["id"],
                "sku": product["sku"],
                "field_name": f["name"],
                "approved_value": f["value"],
                "confidence": f["confidence"],
                "reviewer_id": reviewer_id,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "batch": True
            }
            review_queue.decisions[f["id"]] = decision
            approved_fields.append(f["name"])
            approved_count += 1

    return {
        "status": "success",
        "product_id": product_id,
        "approved_count": approved_count,
        "approved_fields": approved_fields
    }
