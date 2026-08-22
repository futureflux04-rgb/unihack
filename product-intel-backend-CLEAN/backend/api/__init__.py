from backend.api.extraction_routes import router as extraction_router
from backend.api.ingestion_routes import router as ingestion_router
from backend.api.validation_routes import router as validation_router

__all__ = [
    "ingestion_router",
    "extraction_router",
    "validation_router",
]
