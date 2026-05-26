import json
import re

from rag.ai.prompts import build_prompt_for_type
from rag.config import get_config
from rag.llm.copilot_client import generate_with_copilot
from rag.retrieval.multi_retriever import format_knowledge, retrieve_for_section
from rag.template.section_types import SectionType
from rag.template.template_analyzer import get_section_spec


def generate_section(
    section_name: str,
    context: dict,
    section_spec=None,
    enriched_context: dict | None = None,
) -> str | list:
    """
    Generate section content using multi-store RAG and type-specific prompts.
    Returns str for narrative/list; list[dict] for table sections.
    """
    spec = section_spec or get_section_spec(section_name)
    section_type = spec.section_type

    retrieved = retrieve_for_section(section_name, context)
    knowledge = format_knowledge(retrieved)

    prompt = build_prompt_for_type(
        section_type, section_name, context, knowledge, spec, enriched_context
    )

    cfg = get_config()["llm"]
    temp = (
        cfg["temperature_structured"]
        if section_type in (SectionType.TABLE.value, SectionType.LIST.value)
        else cfg["temperature_narrative"]
    )

    response = generate_with_copilot(prompt, temperature=temp)

    if section_type == SectionType.TABLE.value:
        return _parse_table_json(response, spec.column_names)

    return response.strip()


def _parse_table_json(response: str, column_names: list) -> list[dict]:
    text = response.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass
    # Fallback: single column narrative split into rows
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    cols = column_names or ["Description"]
    return [{cols[0]: ln} for ln in lines[:10]]
