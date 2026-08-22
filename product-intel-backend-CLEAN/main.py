import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.ingestion_routes import router as ingestion_router
from backend.api.extraction_routes import router as extraction_router
from backend.api.validation_routes import router as validation_router

app = FastAPI(
    title="Product Intelligence API",
    description="Backend for AI-based structured data extraction, cross-source validation, and feedback loop.",
    version="0.1.0",
)

# Enable CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion_router)
app.include_router(extraction_router)
app.include_router(validation_router)


@app.get("/")
def read_root():
    return {"message": "Product Intelligence API is running"}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
