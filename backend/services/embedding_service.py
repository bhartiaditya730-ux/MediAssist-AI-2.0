"""
Modular Embedding Service for RAG Pipeline.
Reuses a cached SentenceTransformer model instance across requests.
"""

import os
from functools import lru_cache
from typing import List
import numpy as np

DEFAULT_EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = DEFAULT_EMBEDDING_MODEL):
    """Load and cache the SentenceTransformer embedding model."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def embed_texts(texts: List[str], model_name: str = DEFAULT_EMBEDDING_MODEL) -> np.ndarray:
    """Encode a list of texts into L2-normalized float32 embeddings."""
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    model = get_embedding_model(model_name)
    vectors = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    return np.asarray(vectors, dtype=np.float32)
