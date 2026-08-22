from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class ProductExtractionResult(BaseModel):
    product_name: Optional[str] = Field(None, description="Name or title of the product")
    category: Optional[str] = Field(None, description="Product category or type")
    material: Optional[str] = Field(None, description="Material or composition")
    dimensions: Optional[str] = Field(None, description="Physical dimensions or size")
    certifications: Optional[Union[str, List[str]]] = Field(
        None, description="Certifications, compliance, or standards"
    )
    other_specs: Dict[str, Any] = Field(
        default_factory=dict,
        description="Dictionary of additional technical, electrical, or physical specifications",
    )


EXTRACTION_SCHEMA_JSON = {
    "product_name": "string or null",
    "category": "string or null",
    "material": "string or null",
    "dimensions": "string or null",
    "certifications": "string, array of strings, or null",
    "other_specs": {
        "key": "value"
    },
}


def create_empty_extraction(category: Optional[str] = None) -> Dict[str, Any]:
    """Create an empty extraction result dictionary."""
    return {
        "product_name": None,
        "category": category,
        "material": None,
        "dimensions": None,
        "certifications": None,
        "other_specs": {},
    }
