"""
Legacy entry point — delegates to multi-store index builder.
"""

from rag.embeddings.embedding_generator import build_all_indexes


def build_faiss_index():
    """Build all stores; returns guidelines index + merged chunks for backward compatibility."""
    stores = build_all_indexes()
    g_index, g_chunks = stores.get("guidelines", (None, []))
    all_chunks = []
    for name in ("guidelines", "examples", "rules"):
        _, chunks = stores.get(name, (None, []))
        all_chunks.extend(chunks or [])
    return g_index, all_chunks
