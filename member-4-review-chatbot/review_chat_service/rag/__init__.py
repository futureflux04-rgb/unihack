"""
RAG Package — Document loading, chunking, dense vector retrieval & hybrid search
"""
from .document_loader import load_catalog_documents
from .chunker import chunk_catalog_fields
from .embeddings import get_embedding, cosine_similarity
from .vector_store import VectorStore, vector_store
from .retriever import HybridRetriever, retriever

__all__ = [
    "load_catalog_documents",
    "chunk_catalog_fields",
    "get_embedding",
    "cosine_similarity",
    "VectorStore",
    "vector_store",
    "HybridRetriever",
    "retriever"
]
