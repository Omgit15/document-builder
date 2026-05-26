import time
from pathlib import Path

from sentence_transformers import SentenceTransformer

from rag.chunking.section_chunker import section_chunk
from rag.config import get_config, project_path
from rag.loaders.document_loader import load_documents
from rag.vector_store.index_manager import build_flat_index, save_index

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    return _model


def _embed_chunks(model, docs, source_label: str, store: str) -> list:
    all_chunks = []
    for doc in docs:
        chunks = section_chunk(doc["content"])
        for chunk in chunks:
            embedding = model.encode(chunk["text"])
            all_chunks.append(
                {
                    "store": store,
                    "source": source_label,
                    "file_name": doc["file_name"],
                    "section": chunk["section"],
                    "text": chunk["text"],
                    "embedding": embedding,
                }
            )
    return all_chunks


def _latest_source_mtime(folders: list[str], extra_files: list[str] | None = None) -> float:
    latest = 0.0
    for folder in folders:
        p = Path(project_path(folder))
        if p.exists():
            for file in p.rglob("*.docx"):
                latest = max(latest, file.stat().st_mtime)
    for rel in extra_files or []:
        fp = Path(project_path(rel))
        if fp.exists():
            latest = max(latest, fp.stat().st_mtime)
    return latest or time.time()


def build_guidelines_index(force: bool = False) -> tuple:
    cfg = get_config()["paths"]
    folder = cfg["guidelines_dir"]
    docs = load_documents(project_path(folder))
  # Exclude rules-only files from guidelines corpus
    rules_files = set(cfg.get("rules_files", []))
    docs = [d for d in docs if d["file_name"] not in rules_files]

    model = _get_model()
    chunks = _embed_chunks(model, docs, "IMS", "guidelines")
    index, chunks = build_flat_index(chunks)
    meta = {"built_at_mtime": _latest_source_mtime([folder]), "count": len(chunks)}
    if index is not None:
        save_index("guidelines", index, chunks, meta)
    return index, chunks


def build_examples_index(force: bool = False) -> tuple:
    cfg = get_config()["paths"]
    folder = cfg["examples_dir"]
    docs = load_documents(project_path(folder))
    model = _get_model()
    chunks = _embed_chunks(model, docs, "IPP", "examples")
    index, chunks = build_flat_index(chunks)
    meta = {"built_at_mtime": _latest_source_mtime([folder]), "count": len(chunks)}
    if index is not None:
        save_index("examples", index, chunks, meta)
    return index, chunks


def build_rules_index(force: bool = False) -> tuple:
    cfg = get_config()["paths"]
    rules_files = cfg.get("rules_files", [])
    rules_dir = Path(project_path(cfg["rules_dir"]))
    all_docs = load_documents(str(rules_dir)) if rules_dir.exists() else []
    docs = [d for d in all_docs if d["file_name"] in rules_files] if rules_files else []
    if not docs:
        docs = [
            d
            for d in all_docs
            if "tailoring" in d["file_name"].lower() or "process" in d["file_name"].lower()
        ]

    model = _get_model()
    chunks = _embed_chunks(model, docs, "RULES", "rules")
    index, chunks = build_flat_index(chunks)
    meta = {
        "built_at_mtime": _latest_source_mtime([cfg["rules_dir"]], rules_files),
        "count": len(chunks),
    }
    if index is not None:
        save_index("rules", index, chunks, meta)
    return index, chunks


def build_all_indexes(force: bool = False) -> dict:
    print("Building guidelines index...")
    g_idx, g_chunks = build_guidelines_index(force)
    print("Building examples index...")
    e_idx, e_chunks = build_examples_index(force)
    print("Building rules index...")
    r_idx, r_chunks = build_rules_index(force)
    return {
        "guidelines": (g_idx, g_chunks),
        "examples": (e_idx, e_chunks),
        "rules": (r_idx, r_chunks),
    }
