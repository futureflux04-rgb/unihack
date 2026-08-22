"""
Review Routes — Endpoints for Review Queue management, Risk Triage, Approvals, Rejections, and Corrections
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from ..review.review_queue import review_queue
from ..review.approval import approve_field, batch_approve_fields
from ..review.rejection import reject_field
from ..review.correction import record_correction, get_correction_history

router = APIRouter(prefix="/api/review", tags=["Review Workflow"])

class ApproveRequest(BaseModel):
    field_id: str
    reviewer_id: str = "Member-4"

class BatchApproveRequest(BaseModel):
    product_id: str
    min_confidence: float = 0.75
    reviewer_id: str = "Member-4"

class RejectRequest(BaseModel):
    field_id: str
    reason: str = ""
    reviewer_id: str = "Member-4"

class CorrectionRequest(BaseModel):
    field_id: str
    corrected_value: str
    reason: str = ""
    reviewer_id: str = "Member-4"

@router.get("/queue")
def get_review_queue(
    filter_type: str = Query("all", description="Filter by: all, critical, conflicts, done"),
    search: str = Query("", description="Search term for product name, SKU, or category")
):
    """
    Returns priority-ranked review queue products with confidence and risk calculations.
    """
    products = review_queue.get_all_products(filter_type=filter_type, search=search)
    return {
        "status": "success",
        "total_products": len(products),
        "filter": filter_type,
        "items": products
    }

@router.get("/product/{product_id}")
def get_product_details(product_id: str):
    """
    Retrieves full field breakdown, source citations, and active decision state for a product.
    """
    product = review_queue.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")
    return {
        "status": "success",
        "product": product
    }

@router.post("/approve")
def approve_field_endpoint(req: ApproveRequest):
    """
    Approves a single field value as accurate.
    """
    try:
        return approve_field(req.field_id, req.reviewer_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/batch-approve")
def batch_approve_endpoint(req: BatchApproveRequest):
    """
    Batch-approves all non-conflicted fields >= confidence threshold for a product.
    """
    try:
        return batch_approve_fields(req.product_id, req.min_confidence, req.reviewer_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/reject")
def reject_field_endpoint(req: RejectRequest):
    """
    Rejects a field and routes it back for re-extraction.
    """
    try:
        return reject_field(req.field_id, req.reason, req.reviewer_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/correct")
async def correct_field_endpoint(req: CorrectionRequest):
    """
    Applies human correction and streams feedback telemetry to Member 1 Active Learning pipeline.
    """
    try:
        return await record_correction(req.field_id, req.corrected_value, req.reason, req.reviewer_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/history/corrections")
def get_corrections_history_endpoint(category: str = ""):
    """
    Returns recent human corrections used for few-shot learning and telemetry audits.
    """
    return {
        "status": "success",
        "history": get_correction_history(category)
    }
