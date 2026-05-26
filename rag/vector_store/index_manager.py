import json
import os
import pickle
from pathlib import Path

import faiss
import numpy as np

from rag.config import get_config, project_path


def _store_paths(store_name: str) -> tuple[Path, Path, Path]:
    index_dir = Path(project_path(get_config()["paths"]["index_dir"]))
    index_dir.mkdir(parents=True, exist_ok=True)
    return (
        index_dir / f"{store_name}.index",
        index_dir / f"{store_name}_chunks.pkl",
        index_dir / f"{store_name}_meta.json",
    )


def save_index(store_name: str, index, chunks: list, meta: dict | None = None) -> None:
    index_path, chunks_path, meta_path = _store_paths(store_name)
    faiss.write_index(index, str(index_path))
    with open(chunks_path, "wb") as f:
        pickle.dump(chunks, f)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta or {}, f, indent=2)
    print(f"Saved {store_name} index ({index.ntotal} vectors) -> {index_path}")


def load_index(store_name: str):
    index_path, chunks_path, meta_path = _store_paths(store_name)
    if not index_path.exists() or not chunks_path.exists():
        return None, None, None
    index = faiss.read_index(str(index_path))
    with open(chunks_path, "rb") as f:
        chunks = pickle.load(f)
    meta = {}
    if meta_path.exists():
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    return index, chunks, meta


def build_flat_index(chunks: list) -> tuple:
    if not chunks:
        return None, []
    embeddings = [c["embedding"] for c in chunks]
    vectors = np.array(embeddings).astype("float32")
    dimension = vectors.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(vectors)
    return index, chunks


def index_is_stale(store_name: str, source_dirs: list[str]) -> bool:
    _, _, meta = load_index(store_name)
    if not meta:
        return True
    saved_mtime = meta.get("built_at_mtime", 0)
    latest = 0.0
    for folder in source_dirs:
        p = Path(project_path(folder))
        if not p.exists():
            continue
        for file in p.rglob("*.docx"):
            latest = max(latest, file.stat().st_mtime)
    return latest > saved_mtime
