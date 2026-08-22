from fastapi import APIRouter, status

from backend.active_learning.learner import FeedbackRequest, record_feedback
from backend.validation.cross_validator import ValidateRequest, validate_fields

router = APIRouter(tags=["Validation", "Feedback"])


@router.post("/validate", status_code=status.HTTP_200_OK)
def validate_extracted_sources(request: ValidateRequest):
    """
    Cross-source validation endpoint.
    Merges extracted fields from multiple sources and calculates confidence scores.
    """
    return validate_fields(request.sources)


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(feedback: FeedbackRequest):
    """
    Record human feedback and corrections for active learning.
    Appends correction to /data/corrections.json grouped by product_category.
    """
    return record_feedback(feedback)
