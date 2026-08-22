"""
Source Citation Models — Data contracts for clickable document evidence and visual OCR grounding
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class BoundingBox(BaseModel):
    page: int = 1
    x: float = 120.0
    y: float = 340.0
    width: float = 240.0
    height: float = 32.0
    ocr_confidence: float = 0.94

class SourceEvidence(BaseModel):
    doc_name: str
    doc_type: str = "pdf"  # pdf, csv, image, url
    location: str
    snippet: str
    bounding_box: Optional[BoundingBox] = None

class Citation(BaseModel):
    field_id: str
    field_name: str
    sku: str
    product_name: str
    category: str
    extracted_value: str
    confidence: float
    sources: List[SourceEvidence] = Field(default_factory=list)
    anchor_tag: str = ""
