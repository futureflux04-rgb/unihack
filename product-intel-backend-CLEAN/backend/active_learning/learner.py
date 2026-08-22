from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.active_learning.corrections import (
    ensure_corrections_file,
    read_corrections,
    write_corrections,
    save_correction_entry,
)
from backend.active_learning.examples import get_few_shot_examples


class FeedbackRequest(BaseModel):
    product_category: Optional[str] = Field(
        default=None, description="Product category (e.g. Electronics, Furniture)"
    )
    category: Optional[str] = Field(
        default=None, description="Product category alias"
    )
    field_name: str = Field(
        ..., description="Name of the field being corrected"
    )
    wrong_value: Optional[str] = Field(
        default=None, description="Incorrectly extracted value"
    )
    original_value: Optional[str] = Field(
        default=None, description="Incorrectly extracted value alias"
    )
    corrected_value: str = Field(
        ..., description="Human-corrected value"
    )

    class Config:
        extra = "ignore"


def record_feedback(feedback: FeedbackRequest) -> Dict[str, Any]:
    """
    Record human feedback and corrections for active learning.
    Appends correction to /data/corrections.json grouped by product_category.
    """
    # Use product_category if present, otherwise category
    category = feedback.product_category if feedback.product_category is not None else (feedback.category or "")

    # Use wrong_value if present, otherwise original_value
    wrong_value = feedback.wrong_value if feedback.wrong_value is not None else (feedback.original_value or "")

    result = save_correction_entry(
        category=category,
        field_name=feedback.field_name,
        wrong_value=wrong_value,
        corrected_value=feedback.corrected_value,
    )

    return {
        "message": "Feedback recorded successfully",
        "category": result["category"],
        "entry": result["entry"],
    }
