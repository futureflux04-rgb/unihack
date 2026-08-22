import json
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from knowledge_service.database import get_db, Product, Source, ExtractedField, TraceabilityRecord
from knowledge_service.traceability.source_mapper import map_source
from knowledge_service.traceability.location_mapper import parse_source_location

router = APIRouter(prefix="/api/traceability", tags=["traceability"])

# Pydantic schemas
class TraceabilityCreate(BaseModel):
    product_id: str
    product_name: Optional[str] = "Placeholder Product"
    brand: Optional[str] = "Placeholder Brand"
    category: Optional[str] = "Placeholder Category"
    sku: Optional[str] = None
    
    field_name: str
    field_value: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    
    source_id: str
    file_name: Optional[str] = "unknown_file"
    source_type: Optional[str] = "pdf"  # pdf, image, csv, excel, url
    source_url: Optional[str] = None
    page_count: Optional[int] = None
    
    page_number: Optional[int] = None
    snippet: Optional[str] = None
    bbox_x1: Optional[float] = None
    bbox_y1: Optional[float] = None
    bbox_x2: Optional[float] = None
    bbox_y2: Optional[float] = None
    source_location: Optional[str] = None
    
    auto_approved: bool = False
    review_required: bool = False
    review_time: float = 0.0
    manual_time: float = 0.0

@router.post("", status_code=status.HTTP_201_CREATED)
def create_traceability_record(data: TraceabilityCreate, db: Session = Depends(get_db)):
    """
    Creates a new traceability record and associated product/source/extracted field.
    Auto-creates parent Product/Source records if they do not exist to prevent foreign key issues.
    """
    try:
        # 1. Ensure Source exists
        source = db.query(Source).filter(Source.id == data.source_id).first()
        if not source:
            source = Source(
                id=data.source_id,
                file_name=data.file_name or "unknown_file",
                source_type=data.source_type or "pdf",
                source_url=data.source_url,
                page_count=data.page_count
            )
            db.add(source)
            db.commit()
            db.refresh(source)

        # 2. Ensure Product exists
        product = db.query(Product).filter(Product.id == data.product_id).first()
        if not product:
            product = Product(
                id=data.product_id,
                product_name=data.product_name or "Placeholder Product",
                brand=data.brand or "Placeholder Brand",
                category=data.category or "Placeholder Category",
                sku=data.sku
            )
            db.add(product)
            db.commit()
            db.refresh(product)

        # 3. Create ExtractedField
        ext_field = ExtractedField(
            product_id=data.product_id,
            field_name=data.field_name,
            field_value=data.field_value,
            confidence=data.confidence,
            source_id=data.source_id,
            auto_approved=data.auto_approved,
            review_required=data.review_required,
            review_time=data.review_time,
            manual_time=data.manual_time
        )
        db.add(ext_field)
        db.commit()
        db.refresh(ext_field)

        # 4. Create TraceabilityRecord
        trace = TraceabilityRecord(
            product_id=data.product_id,
            field_id=ext_field.id,
            source_id=data.source_id,
            page_number=data.page_number,
            snippet=data.snippet,
            bbox_x1=data.bbox_x1,
            bbox_y1=data.bbox_y1,
            bbox_x2=data.bbox_x2,
            bbox_y2=data.bbox_y2,
            source_location=data.source_location
        )
        db.add(trace)
        db.commit()
        db.refresh(trace)

        # Build response containing created details
        response_data = {
            "traceability_id": trace.id,
            "product_id": trace.product_id,
            "field_id": trace.field_id,
            "field_name": ext_field.field_name,
            "field_value": ext_field.field_value,
            "source_id": trace.source_id,
            "location_summary": data.source_location or (f"page_{trace.page_number}" if trace.page_number else "")
        }

        return {
            "success": True,
            "data": response_data,
            "message": "Traceability record created successfully"
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to create traceability record: {str(e)}"
            }
        )

@router.get("/{product_id}")
def get_product_traceability(product_id: str, db: Session = Depends(get_db)):
    """
    Returns all traceability records and source details for a product.
    Enables Member 3 frontend to implement click-to-source highlighting.
    """
    # Check product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return {
            "success": False,
            "data": None,
            "message": f"Product with ID '{product_id}' not found"
        }

    traces = db.query(TraceabilityRecord).filter(TraceabilityRecord.product_id == product_id).all()
    results = []

    for t in traces:
        # Retrieve field details
        field = t.extracted_field
        source = t.source
        
        bbox = None
        if t.bbox_x1 is not None and t.bbox_y1 is not None and t.bbox_x2 is not None and t.bbox_y2 is not None:
            bbox = [t.bbox_x1, t.bbox_y1, t.bbox_x2, t.bbox_y2]

        results.append({
            "field": field.field_name if field else "",
            "value": field.field_value if field else "",
            "source": {
                "id": t.source_id,
                "file_name": source.file_name if source else "unknown",
                "source_type": source.source_type if source else "unknown",
                "page": t.page_number,
                "snippet": t.snippet,
                "bbox": bbox,
                "location_details": parse_source_location(t.source_location)
            }
        })

    return {
        "success": True,
        "data": results,
        "message": f"Traceability records retrieved for product {product_id}"
    }

@router.get("/{product_id}/{field_name}")
def get_field_traceability(product_id: str, field_name: str, db: Session = Depends(get_db)):
    """
    Returns the traceability record for a specific field of a product.
    """
    trace = db.query(TraceabilityRecord).join(ExtractedField).filter(
        TraceabilityRecord.product_id == product_id,
        ExtractedField.field_name == field_name
    ).first()

    if not trace:
        return {
            "success": False,
            "data": None,
            "message": f"Traceability record for product '{product_id}' and field '{field_name}' not found"
        }

    source = trace.source
    field = trace.extracted_field
    
    bbox = None
    if trace.bbox_x1 is not None and trace.bbox_y1 is not None and trace.bbox_x2 is not None and trace.bbox_y2 is not None:
        bbox = [trace.bbox_x1, trace.bbox_y1, trace.bbox_x2, trace.bbox_y2]

    result = {
        "field": field.field_name,
        "value": field.field_value,
        "source": {
            "id": trace.source_id,
            "file_name": source.file_name if source else "unknown",
            "source_type": source.source_type if source else "unknown",
            "page": trace.page_number,
            "snippet": trace.snippet,
            "bbox": bbox,
            "location_details": parse_source_location(trace.source_location)
        }
    }

    return {
        "success": True,
        "data": result,
        "message": "Traceability record retrieved successfully"
    }
