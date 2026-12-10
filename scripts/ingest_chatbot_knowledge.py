"""
Repeatable Knowledge Base Ingestion Script for MediAssist AI Chatbot.
- Reads data/chatbot_knowledge/sources_metadata.json and markdown documents
- Deduplicates documents via SHA-256 content hash
- Splits into overlapping chunks
- Generates normalized SentenceTransformer embeddings
- Persists FAISS IndexFlatIP + chunks.json + ingestion_manifest.json
"""

import hashlib
import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.services.embedding_service import embed_texts

KNOWLEDGE_DIR = os.path.join(PROJECT_ROOT, "data", "chatbot_knowledge")
METADATA_PATH = os.path.join(KNOWLEDGE_DIR, "sources_metadata.json")
VECTORSTORE_DIR = os.path.join(PROJECT_ROOT, "data", "chatbot_vectorstore")
INDEX_PATH = os.path.join(VECTORSTORE_DIR, "index.faiss")
CHUNKS_PATH = os.path.join(VECTORSTORE_DIR, "chunks.json")
MANIFEST_PATH = os.path.join(VECTORSTORE_DIR, "ingestion_manifest.json")


def chunk_text(text: str, max_chars: int = 520, overlap: int = 80) -> List[str]:
    """Split cleaned text into overlapping paragraph-aware chunks."""
    paragraphs = [p.strip() for p in text.replace("\r\n", "\n").split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip() if current else para
        else:
            if current:
                chunks.append(current)
            if len(para) <= max_chars:
                current = para
            else:
                start = 0
                while start < len(para):
                    end = start + max_chars
                    chunks.append(para[start:end].strip())
                    start = end - overlap
                current = ""
    if current:
        chunks.append(current)
    return chunks


def ingest_knowledge(force: bool = False) -> Dict[str, Any]:
    """Run repeatable, deduplicated knowledge ingestion into FAISS."""
    import faiss

    if not os.path.exists(METADATA_PATH):
        raise FileNotFoundError(f"Metadata file not found: {METADATA_PATH}")

    os.makedirs(VECTORSTORE_DIR, exist_ok=True)
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        sources = json.load(f)

    # Deduplicate by doc_id and content hash
    seen_hashes = set()
    seen_doc_ids = set()
    all_chunks: List[Dict[str, Any]] = []
    doc_hashes: Dict[str, str] = {}

    for src in sources:
        doc_id = src["doc_id"]
        if doc_id in seen_doc_ids:
            continue
        doc_path = os.path.join(KNOWLEDGE_DIR, src["filename"])
        if not os.path.exists(doc_path):
            print(f"[WARN] Missing document file: {doc_path}")
            continue

        with open(doc_path, "r", encoding="utf-8") as df:
            raw_text = df.read().strip()

        content_hash = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
        if content_hash in seen_hashes:
            print(f"[SKIP] Duplicate content hash for {doc_id}")
            continue

        seen_doc_ids.add(doc_id)
        seen_hashes.add(content_hash)
        doc_hashes[doc_id] = content_hash

        pieces = chunk_text(raw_text)
        for idx, piece in enumerate(pieces):
            all_chunks.append(
                {
                    "chunk_id": f"{doc_id}__chunk_{idx}",
                    "doc_id": doc_id,
                    "title": src["title"],
                    "organization": src["organization"],
                    "source_url": src["source_url"],
                    "topic": src.get("topic", "general"),
                    "retrieved_date": src.get("retrieved_date", ""),
                    "text": piece,
                }
            )

    # Check if manifest already matches exact hashes
    if not force and os.path.exists(MANIFEST_PATH) and os.path.exists(INDEX_PATH) and os.path.exists(CHUNKS_PATH):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as mf:
            old_manifest = json.load(mf)
        if old_manifest.get("doc_hashes") == doc_hashes:
            print(f"[UP-TO-DATE] Vectorstore already matches {len(doc_hashes)} documents ({len(all_chunks)} chunks). Skipping re-embedding.")
            return {
                "status": "up_to_date",
                "documents": len(doc_hashes),
                "chunks": len(all_chunks),
            }

    texts = [c["text"] for c in all_chunks]
    vectors = embed_texts(texts)
    dim = vectors.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(vectors)

    faiss.write_index(index, INDEX_PATH)
    with open(CHUNKS_PATH, "w", encoding="utf-8") as cf:
        json.dump(all_chunks, cf, indent=2)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as mf:
        json.dump(
            {
                "ingested_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "documents": len(doc_hashes),
                "chunks": len(all_chunks),
                "embedding_dim": dim,
                "doc_hashes": doc_hashes,
            },
            mf,
            indent=2,
        )

    print(f"[INGESTED] {len(doc_hashes)} unique documents -> {len(all_chunks)} chunks (dim={dim}) saved to {VECTORSTORE_DIR}")
    return {"status": "ingested", "documents": len(doc_hashes), "chunks": len(all_chunks), "dim": dim}


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    ingest_knowledge(force=force_flag)
