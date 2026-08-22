from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from knowledge_service.config import PORT, HOST, CORS_ORIGINS
from knowledge_service.database import init_db
from knowledge_service.api.traceability_routes import router as traceability_router
from knowledge_service.api.graph_routes import router as graph_router
from knowledge_service.api.benchmark_routes import router as benchmark_router

# Initialize database tables on application startup
init_db()

app = FastAPI(
    title="Product Catalog Intelligence - Knowledge & Verification Service",
    description="Backend service for Traceability, Knowledge Graphs, Ground Truth annotations, and Benchmarking metrics.",
    version="1.0.0"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(traceability_router)
app.include_router(graph_router)
app.include_router(benchmark_router)

@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Product Catalog Intelligence - Knowledge Service",
        "docs_url": "/docs",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "knowledge-service"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("knowledge_service.main:app", host=HOST, port=PORT, reload=True)
