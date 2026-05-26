import numpy as np
from sentence_transformers import SentenceTransformer

from rag.config import get_config
from rag.embeddings.embedding_generator import build_all_indexes
from rag.vector_store.index_manager import load_index

_model = None
_stores = {}


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    return _model


def _ensure_stores():
    global _stores
    if _stores:
        return
    for name in ("guidelines", "examples", "rules"):
        index, chunks, _ = load_index(name)
        if index is None or not chunks:
            continue
        _stores[name] = (index, chunks)
    if len(_stores) < 3:
        built = build_all_indexes()
        _stores = {k: (v[0], v[1]) for k, v in built.items() if v[0] is not None}


def _search_store(store_name: str, query_vector: np.ndarray, top_k: int) -> list[dict]:
    if store_name not in _stores:
        return []
    index, chunks = _stores[store_name]
    if index is None or index.ntotal == 0:
        return []
    distances, indices = index.search(query_vector, min(top_k, index.ntotal))
    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx < 0 or idx >= len(chunks):
            continue
        chunk = dict(chunks[idx])
        chunk["distance"] = float(dist)
        chunk["score"] = 1.0 / (1.0 + float(dist))
        results.append(chunk)
    return results


def _example_metadata_bonus(chunk: dict, context: dict) -> float:
    """Prefer examples whose text mentions project domain or delivery model."""
    bonus = 0.0
    text = (chunk.get("text") or "").lower()
    for key in ("domain", "delivery_model", "process_category", "project_type"):
        val = str(context.get(key) or "").strip().lower()
        if val and val in text:
            bonus += 0.05
    return min(bonus, 0.15)


def retrieve_for_section(section_name: str, context: dict) -> dict:
    """
    Multi-store retrieval with enriched queries.
    Returns {guidelines: [...], examples: [...], rules: [...]} chunk dicts.
    """
    _ensure_stores()
    cfg = get_config()["retrieval"]
    top_k = cfg.get("top_k_fetch", 6)
    final_k = cfg.get("top_k", 3)

    domain = context.get("domain", "")
    process = context.get("process_category", "")
    project = context.get("project_name", "")

    model = _get_model()

    queries = {
        "guidelines": (
            f"How should the '{section_name}' section be structured and written "
            f"in an Integrated Project Plan? IMS process guidance for {process}."
        ),
        "examples": (
            f"Well-written '{section_name}' section example for "
            f"{domain} {context.get('project_type', '')} project. Structure and tone only."
        ),
        "rules": (
            f"Is '{section_name}' mandatory or optional for process category {process}? "
            f"Tailoring and compliance rules."
        ),
    }

    out = {}
    qv_base = None

    for store_name, query in queries.items():
        qv = np.array([model.encode(query)]).astype("float32")
        hits = _search_store(store_name, qv, top_k)
        if store_name == "examples":
            min_score = cfg.get("example_similarity_min", 0.35)
            for h in hits:
                h["score"] = h.get("score", 0) + _example_metadata_bonus(h, context)
            hits = [h for h in hits if h.get("score", 0) >= min_score]
        hits.sort(key=lambda x: x.get("score", 0), reverse=True)
        out[store_name] = hits[:final_k]

    return out


def format_knowledge(retrieved: dict) -> dict:
    """Plain text blocks per channel for prompts."""
    formatted = {}
    for channel, chunks in retrieved.items():
        parts = []
        for i, c in enumerate(chunks, 1):
            parts.append(
                f"[{channel.upper()} {i} | {c.get('file_name', 'unknown')}]\n{c.get('text', '')[:1200]}"
            )
        formatted[channel] = "\n\n".join(parts) if parts else "No relevant content retrieved."
    return formatted
