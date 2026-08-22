"""
Embeddings Module — Lightweight semantic vector generation and cosine distance calculations
"""

import math
import re
import numpy as np
from typing import List

DIMENSIONS = 128

def _hash_token(token: str) -> int:
    return abs(hash(token)) % DIMENSIONS

def get_embedding(text: str) -> np.ndarray:
    """
    Generates a deterministic L2-normalized 128-dimensional embedding vector
    from character n-grams and token frequencies. Zero external heavy dependencies.
    """
    vec = np.zeros(DIMENSIONS, dtype=np.float32)
    tokens = re.findall(r"\w+", text.lower())
    
    if not tokens:
        return vec

    for token in tokens:
        idx = _hash_token(token)
        vec[idx] += 1.0
        # Sub-word n-grams for typo resilience
        if len(token) > 3:
            for i in range(len(token) - 2):
                ngram = token[i:i+3]
                vec[_hash_token(ngram)] += 0.4

    # L2 normalize
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm
    return vec

def cosine_similarity(v1: np.ndarray, v2: np.ndarray) -> float:
    dot = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(dot / (norm1 * norm2))
