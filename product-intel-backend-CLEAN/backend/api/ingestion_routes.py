from typing import Any, Dict, Optional
from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status

from backend.extraction.extractor import extract_product_fields
from backend.ingestion import save_uploaded_file
from backend.validation.cross_validator import validate_fields

router = APIRouter(tags=["Ingestion", "Pipeline"])


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_file(file: UploadFile = File(...)):
    """Upload a single file (PDF, Image, CSV) and return its metadata."""
    return await save_uploaded_file(file)


@router.post("/process", status_code=status.HTTP_200_OK)
async def process_pipeline(
    file: UploadFile = File(..., description="Primary file to upload and extract (PDF, Image, CSV)"),
    additional_sources: Optional[UploadFile] = File(
        None, description="Optional secondary file upload for cross-source validation"
    ),
    category: Optional[str] = Query(
        None, description="Optional product category for few-shot active learning"
    ),
):
    """
    End-to-end processing pipeline:
    1. Ingestion: Saves uploaded file(s) to /uploads.
    2. Extraction: Extracts structured product fields using Gemini (or CSV parser) with few-shot examples.
    3. Validation: Merges extracted sources and assigns confidence scores.
    4. Response: Returns consolidated product intelligence metadata and validated fields.
    """
    # 1. Ingest primary file
    primary_meta = await save_uploaded_file(file)
    primary_file_id = primary_meta["file_id"]
    primary_file_type = primary_meta["file_type"]
    primary_filename = primary_meta["original_filename"]

    # 2. Extract primary file fields
    primary_extracted = extract_product_fields(
        file_id=primary_file_id,
        file_type=primary_file_type,
        category=category,
    )

    if "error" in primary_extracted and "not found" in primary_extracted["error"].lower():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=primary_extracted["error"],
        )

    sources: list[Dict[str, Any]] = [primary_extracted]
    additional_meta: Optional[Dict[str, str]] = None

    # 3. Ingest and extract optional secondary file if provided
    if additional_sources and additional_sources.filename:
        additional_meta = await save_uploaded_file(additional_sources)
        add_extracted = extract_product_fields(
            file_id=additional_meta["file_id"],
            file_type=additional_meta["file_type"],
            category=category,
        )
        sources.append(add_extracted)

    # 4. Cross-source validation & confidence scoring
    validated_fields = validate_fields(sources)

    # Determine resolved category from input, validated fields, or primary extracted
    resolved_category = (
        category
        or (validated_fields.get("category", {}).get("value") if isinstance(validated_fields.get("category"), dict) else None)
        or primary_extracted.get("category")
    )

    response_payload: Dict[str, Any] = {
        "file_id": primary_file_id,
        "original_filename": primary_filename,
        "file_type": primary_file_type,
        "category": resolved_category,
        "fields": validated_fields,
    }

    if additional_meta:
        response_payload["additional_source"] = {
            "file_id": additional_meta["file_id"],
            "original_filename": additional_meta["original_filename"],
            "file_type": additional_meta["file_type"],
        }

    return response_payload
