from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from knowledge_service.database import Source

def map_source(
    field_name: str,
    field_value: str,
    source_id: str,
    db: Optional[Session] = None
) -> Dict[str, Any]:
    """
    Maps an extracted field to its source. If a db session is provided,
    enriches the returned metadata with file_name, source_type, etc.
    """
    metadata = {
        "field_name": str(field_name),
        "value": str(field_value),
        "source_id": str(source_id)
    }

    if db is not None:
        try:
            source = db.query(Source).filter(Source.id == source_id).first()
            if source:
                metadata.update({
                    "file_name": source.file_name,
                    "source_type": source.source_type,
                    "source_url": source.source_url,
                    "page_count": source.page_count
                })
        except Exception:
            # Prevent failure if database is inaccessible
            pass

    return metadata
