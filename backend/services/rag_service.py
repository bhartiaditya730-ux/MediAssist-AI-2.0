"""
RAG Retrieval Service using FAISS + Trusted Healthcare Knowledge Base.
Treats retrieved document text strictly as untrusted data.
"""

import json
import logging
import os
import re
from functools import lru_cache
from typing import Any, Dict, List
from backend.services.embedding_service import embed_texts

logger = logging.getLogger(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VECTORSTORE_DIR = os.path.join(PROJECT_ROOT, "data", "chatbot_vectorstore")
INDEX_PATH = os.path.join(VECTORSTORE_DIR, "index.faiss")
CHUNKS_PATH = os.path.join(VECTORSTORE_DIR, "chunks.json")

_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+a\s+doctor", re.IGNORECASE),
]

_cached_index = None
_cached_chunks: List[Dict[str, Any]] = []


def sanitize_chunk_text(text: str) -> str:
    """Strip any instruction-like patterns from retrieved text."""
    cleaned = text or ""
    for pat in _INJECTION_PATTERNS:
        cleaned = pat.sub("[filtered]", cleaned)
    return cleaned.strip()


def reload_vectorstore() -> bool:
    """Load or reload persisted FAISS index and chunk metadata into memory."""
    global _cached_index, _cached_chunks
    if not (os.path.exists(INDEX_PATH) and os.path.exists(CHUNKS_PATH)):
        _cached_index = None
        _cached_chunks = []
        return False
    try:
        import faiss

        _cached_index = faiss.read_index(INDEX_PATH)
        with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
            _cached_chunks = json.load(f)
        _encode_query_cached.cache_clear()
        return True
    except Exception as exc:
        logger.error(f"Failed to load FAISS vectorstore: {exc}")
        _cached_index = None
        _cached_chunks = []
        return False


def is_vectorstore_ready() -> bool:
    if _cached_index is not None and _cached_chunks:
        return True
    return reload_vectorstore()


@lru_cache(maxsize=128)
def _encode_query_cached(query_text: str):
    return embed_texts([query_text])


def retrieve_relevant_chunks(
    query: str,
    top_k: int = 3,
    min_score: float = 0.25,
) -> List[Dict[str, Any]]:
    """
    Retrieve top-k semantically relevant chunks from the local FAISS index.
    Returns empty list if vectorstore is missing or no chunks meet min_score.
    """
    if not query or not query.strip():
        return []
    if not is_vectorstore_ready():
        return []

    query_vec = _encode_query_cached(query.strip())
    if query_vec.size == 0:
        return []

    k = min(top_k, len(_cached_chunks))
    scores, indices = _cached_index.search(query_vec, k)

    results: List[Dict[str, Any]] = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(_cached_chunks):
            continue
        if float(score) < min_score:
            continue
        chunk = dict(_cached_chunks[idx])
        chunk["score"] = round(float(score), 4)
        chunk["text"] = sanitize_chunk_text(chunk.get("text", ""))
        results.append(chunk)
    return results
