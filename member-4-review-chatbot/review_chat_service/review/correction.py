"""
Correction Module — Captures human edits, stores feedback history, and sends active learning payload
"""

import httpx
from typing import Dict, Any, List
from datetime import datetime
from .review_queue import review_queue
from ..config import settings

# In-memory feedback store for few-shot prompt enhancement
CORRECTION_HISTORY: List[Dict[str, Any]] = [
    {
        "field_id": "f-seed-01",
        "product_id": "prod-seed-01",
        "sku": "SKU-3301",
        "category": "Mechanical",
        "field_name": "Thread Size",
        "original_value": "M14 × 2",
        "corrected_value": "M16 × 1.5",
        "reason": "AI missed fine thread pitch on engineering drawing",
        "reviewer_id": "Member-4",
        "timestamp": "2026-08-17T12:05:00Z"
    }
]

async def record_correction(
    field_id: str,
    corrected_value: str,
    reason: str = "",
    reviewer_id: str = "Member-4"
) -> Dict[str, Any]:
    product = review_queue.find_product_by_field_id(field_id)
    if not product:
        raise ValueError(f"Field {field_id} not found in catalog")

    field = next(f for f in product["fields"] if f["id"] == field_id)

    correction_entry = {
        "action": "edit",
        "field_id": field_id,
        "product_id": product["id"],
        "sku": product["sku"],
        "category": product["category"],
        "field_name": field["name"],
        "original_value": field["value"],
        "corrected_value": corrected_value,
        "original_confidence": field["confidence"],
        "reason": reason or "Human expert correction applied",
        "reviewer_id": reviewer_id,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

    # Store in queue decisions and local history
    review_queue.decisions[field_id] = correction_entry
    CORRECTION_HISTORY.append(correction_entry)

    # Fire-and-forget payload dispatch to Member 1 Active Learning pipeline
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            await client.post(
                settings.ACTIVE_LEARNING_PIPELINE_URL,
                json=correction_entry
            )
    except Exception:
        pass  # Gracefully handle standalone mode when Member 1 endpoint is offline

    return {
        "status": "success",
        "message": f"Correction for '{field['name']}' saved and queued for Active Learning",
        "decision": correction_entry
    }

def get_correction_history(category: str = "") -> List[Dict[str, Any]]:
    if category:
        return [c for c in CORRECTION_HISTORY if c.get("category", "").lower() == category.lower()]
    return list(reversed(CORRECTION_HISTORY))
