"""
Retriever — Hybrid BM25 keyword matching + dense vector similarity retrieval
"""

import re
from typing import List, Dict, Any, Optional
from .vector_store import vector_store

class HybridRetriever:
    def __init__(self, vs=vector_store):
        self.vs = vs

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        product_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes hybrid retrieval combining vector similarity with exact SKU/token matching.
        """
        filters = {}
        if product_filter:
            filters["product_id"] = product_filter

        vector_results = self.vs.search(query, top_k=top_k * 2, filter_metadata=filters or None)

        # Keyword boost
        query_tokens = set(re.findall(r"\w+", query.lower()))
        reranked = []

        for res in vector_results:
            text_tokens = set(re.findall(r"\w+", res["text"].lower()))
            overlap = len(query_tokens.intersection(text_tokens))
            
            # Boost score
            hybrid_score = res["score"] + (overlap * 0.1)
            reranked.append({**res, "hybrid_score": round(hybrid_score, 4)})

        reranked.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return reranked[:top_k]

retriever = HybridRetriever()
