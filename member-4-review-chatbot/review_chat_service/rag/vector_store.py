"""
Vector Store — In-memory vector database with metadata filtering and top-k nearest neighbor lookup
"""

from typing import List, Dict, Any, Optional
import numpy as np
from .embeddings import get_embedding, cosine_similarity

class VectorStore:
    def __init__(self):
        self.chunks: List[Dict[str, Any]] = []
        self.vectors: List[np.ndarray] = []

    def clear(self):
        self.chunks.clear()
        self.vectors.clear()

    def add_chunks(self, chunks: List[Dict[str, Any]]):
        for chunk in chunks:
            vec = get_embedding(chunk["text"])
            self.chunks.append(chunk)
            self.vectors.append(vec)

    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        if not self.chunks:
            return []

        q_vec = get_embedding(query)
        scores = []

        for idx, vec in enumerate(self.vectors):
            chunk = self.chunks[idx]
            
            # Apply metadata filter
            if filter_metadata:
                match = True
                for k, v in filter_metadata.items():
                    if chunk["metadata"].get(k) != v:
                        match = False
                        break
                if not match:
                    continue

            sim = cosine_similarity(q_vec, vec)
            scores.append((sim, chunk))

        # Sort by similarity descending
        scores.sort(key=lambda x: x[0], reverse=True)
        return [
            {**item[1], "score": round(item[0], 4)}
            for item in scores[:top_k]
        ]

vector_store = VectorStore()
