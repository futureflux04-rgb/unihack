from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status

from backend.extraction.extractor import extract_product_fields

router = APIRouter(tags=["Extraction"])


@router.post("/extract/{file_id}", status_code=status.HTTP_200_OK)
def extract_fields(
    file_id: str,
    file_type: str = Query(..., description="Type of file: 'pdf', 'image', or 'csv'"),
    category: Optional[str] = Query(None, description="Optional product category for few-shot learning"),
):
    """
    Extract structured product fields from an uploaded file ID.
    """
    result = extract_product_fields(file_id=file_id, file_type=file_type, category=category)

    # If the file specifically does not exist, return a 404
    if "error" in result and "not found" in result["error"].lower():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["error"],
        )

    return result
