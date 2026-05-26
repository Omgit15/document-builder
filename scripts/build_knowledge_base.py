#!/usr/bin/env python
"""
Build or rebuild all FAISS knowledge indexes (guidelines, examples, rules).

Usage (from project root):
  python scripts/build_knowledge_base.py
  python scripts/build_knowledge_base.py --force
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from rag.embeddings.embedding_generator import build_all_indexes  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Build FAISS knowledge base indexes")
    parser.add_argument("--force", action="store_true", help="Rebuild even if indexes exist")
    args = parser.parse_args()
    os.chdir(ROOT)
    print(f"Project root: {ROOT}\n")
    result = build_all_indexes(force=args.force)
    for name, (index, chunks) in result.items():
        n = index.ntotal if index is not None else 0
        print(f"  {name}: {n} vectors, {len(chunks or [])} chunks")
    print("\nDone.")


if __name__ == "__main__":
    main()
