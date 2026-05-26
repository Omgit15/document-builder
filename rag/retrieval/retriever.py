"""
Backward-compatible retriever wrapper.
Uses multi-store retrieval; returns merged text list for legacy callers.
"""

from rag.retrieval.multi_retriever import format_knowledge, retrieve_for_section


def retrieve_docs(query: str, top_k: int = 3, context: dict | None = None):
    """Legacy API: extract section name from generic query when possible."""
    ctx = context or {}
    section_name = query.split(" in Integrated")[0].strip().strip('"')
    if not section_name:
        section_name = query
    retrieved = retrieve_for_section(section_name, ctx)
    formatted = format_knowledge(retrieved)
    return [formatted["guidelines"], formatted["examples"], formatted["rules"]]
