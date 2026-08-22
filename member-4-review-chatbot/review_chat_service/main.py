"""
CatalogIQ — Member 4 Review & Chatbot FastAPI Service Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .api.review_routes import router as review_router
from .api.chatbot_routes import router as chatbot_router
from .rag.document_loader import load_catalog_documents
from .rag.chunker import chunk_catalog_fields
from .rag.vector_store import vector_store

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ingest & Index Catalog into Vector Store
    docs = load_catalog_documents()
    chunks = chunk_catalog_fields(docs)
    vector_store.clear()
    vector_store.add_chunks(chunks)
    print(f"[{settings.APP_NAME}] RAG Index initialized with {len(chunks)} chunks across {len(docs)} fields.")
    yield
    print(f"[{settings.APP_NAME}] Shutdown complete.")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Member 4: Human-in-the-loop confidence validation review board and RAG AI Chatbot with source citations.",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(review_router)
app.include_router(chatbot_router)

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.VERSION,
        "indexed_chunks": len(vector_store.chunks)
    }

# Mount Frontend UI Static Files
import os
from fastapi.staticfiles import StaticFiles

frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    @app.get("/", tags=["System"])
    def root():
        return {
            "message": f"Welcome to {settings.APP_NAME} (Member 4)",
            "docs_url": "/docs",
            "review_endpoints": "/api/review/queue",
            "chat_endpoints": "/api/chat/completions"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("review_chat_service.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
