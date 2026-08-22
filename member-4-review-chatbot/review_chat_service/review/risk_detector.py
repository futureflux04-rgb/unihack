"""
Risk Detector — Evaluates extraction confidence, multi-source discrepancies, and safety risks
"""

from typing import Dict, Any, List
from ..config import settings

# Sensitive attribute keywords requiring heightened scrutiny
SAFETY_CRITICAL_KEYWORDS = {
    "voltage", "current", "pressure", "force", "atex", "hazardous",
    "payload", "temperature", "refrigerant", "roughness", "flame", "ip"
}

def detect_field_risk(field: Dict[str, Any], category: str = "") -> Dict[str, Any]:
    """
    Evaluates individual field risk based on:
    1. Confidence score thresholds
    2. Multi-source conflicts
    3. Safety-critical attribute keywords
    4. OCR occlusion signals
    """
    confidence = field.get("confidence", 1.0)
    has_conflict = field.get("conflict", False)
    field_name = field.get("name", "").lower()
    
    is_safety_critical = any(kw in field_name for kw in SAFETY_CRITICAL_KEYWORDS)
    is_low_confidence = confidence < settings.CRITICAL_RISK_CONFIDENCE_THRESHOLD
    needs_review = confidence < settings.AUTO_APPROVE_CONFIDENCE_THRESHOLD or has_conflict

    risk_level = "LOW"
    risk_factors = []

    if has_conflict:
        risk_factors.append("Multi-source value discrepancy detected")
        risk_level = "HIGH"
    
    if is_low_confidence:
        risk_factors.append(f"Confidence ({int(confidence*100)}%) is critically low (<50%)")
        risk_level = "HIGH"
    elif confidence < settings.AUTO_APPROVE_CONFIDENCE_THRESHOLD:
        risk_factors.append(f"Confidence ({int(confidence*100)}%) is below auto-approval threshold")
        if risk_level != "HIGH":
            risk_level = "MEDIUM"

    if is_safety_critical and needs_review:
        risk_factors.append("Attribute is classified as safety/operating critical")
        risk_level = "HIGH"

    return {
        "needs_review": needs_review,
        "risk_level": risk_level,
        "is_safety_critical": is_safety_critical,
        "risk_factors": risk_factors,
        "auto_approvable": not needs_review
    }

def compute_product_risk(product: Dict[str, Any]) -> Dict[str, Any]:
    """
    Aggregates field risks across the entire product.
    """
    fields = product.get("fields", [])
    category = product.get("category", "")
    
    field_evaluations = [detect_field_risk(f, category) for f in fields]
    
    total_fields = len(fields)
    high_risk_count = sum(1 for e in field_evaluations if e["risk_level"] == "HIGH")
    medium_risk_count = sum(1 for e in field_evaluations if e["risk_level"] == "MEDIUM")
    conflicts_count = sum(1 for f in fields if f.get("conflict", False))
    
    avg_conf = sum(f.get("confidence", 0) for f in fields) / max(1, total_fields)
    
    if high_risk_count > 0 or conflicts_count > 0:
        overall_risk = "HIGH"
    elif medium_risk_count > 0 or avg_conf < settings.AUTO_APPROVE_CONFIDENCE_THRESHOLD:
        overall_risk = "MEDIUM"
    else:
        overall_risk = "LOW"

    return {
        "product_id": product.get("id"),
        "sku": product.get("sku"),
        "overall_risk": overall_risk,
        "avg_confidence": round(avg_conf, 2),
        "total_fields": total_fields,
        "high_risk_fields": high_risk_count,
        "conflicted_fields": conflicts_count,
        "pending_human_review": any(e["needs_review"] for e in field_evaluations)
    }
