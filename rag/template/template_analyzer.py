import re
from dataclasses import dataclass, field

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

from rag.config import project_path, get_config
from rag.template.section_types import SectionType


@dataclass
class SectionSpec:
    heading: str
    section_type: str = SectionType.NARRATIVE.value
    column_names: list[str] = field(default_factory=list)
    expected_row_count: int = 3
    is_conditional: bool = False
    template_guidance: str = ""


def normalize(text: str) -> str:
    return text.strip().lower()


def _get_section_elements(start_para):
    """Paragraphs and tables until next heading."""
    elements = []
    current = start_para._element
    while True:
        nxt = current.getnext()
        if nxt is None:
            break
        if nxt.tag.endswith("p"):
            para = Paragraph(nxt, start_para._parent)
            if para.style.name.startswith("Heading"):
                break
            elements.append(("p", para))
        elif nxt.tag.endswith("tbl"):
            elements.append(("tbl", Table(nxt, start_para._parent)))
        current = nxt
    return elements


def _table_columns(table: Table) -> list[str]:
    if not table.rows:
        return []
    return [cell.text.strip() for cell in table.rows[0].cells]


def _classify_elements(heading: str, elements: list) -> SectionSpec:
    has_table = any(t == "tbl" for t, _ in elements)
    has_list = False
    guidance_parts = []

    for kind, obj in elements:
        if kind == "p":
            text = obj.text.strip()
            if text:
                guidance_parts.append(text[:200])
            if re.match(r"^[\u2022\-\*]|\d+\.", text):
                has_list = True
        elif kind == "tbl":
            cols = _table_columns(obj)
            row_count = max(len(obj.rows) - 1, 1)
            is_cond = "if applicable" in heading.lower() or "optional" in heading.lower()
            if guidance_parts and has_table:
                return SectionSpec(
                    heading=heading,
                    section_type=SectionType.HYBRID.value,
                    column_names=cols,
                    expected_row_count=row_count,
                    is_conditional=is_cond,
                    template_guidance="\n".join(guidance_parts[:3]),
                )
            return SectionSpec(
                heading=heading,
                section_type=SectionType.TABLE.value,
                column_names=cols,
                expected_row_count=row_count,
                is_conditional=is_cond,
                template_guidance="",
            )

    if "refer to" in heading.lower() or "see document" in heading.lower():
        st = SectionType.REFERENCE.value
    elif "if applicable" in heading.lower() or "where applicable" in heading.lower():
        st = SectionType.CONDITIONAL.value
    elif has_list:
        st = SectionType.LIST.value
    else:
        st = SectionType.NARRATIVE.value

    return SectionSpec(
        heading=heading,
        section_type=st,
        is_conditional=st == SectionType.CONDITIONAL.value,
        template_guidance="\n".join(guidance_parts[:3]),
    )


def analyze_template(template_path: str | None = None) -> dict[str, SectionSpec]:
    path = template_path or project_path(get_config()["paths"]["template_path"])
    doc = Document(path)
    specs: dict[str, SectionSpec] = {}

    for para in doc.paragraphs:
        if not para.style.name.startswith("Heading"):
            continue
        heading = para.text.strip()
        if not heading:
            continue
        elements = _get_section_elements(para)
        specs[normalize(heading)] = _classify_elements(heading, elements)

    return specs


def get_section_spec(section_name: str, specs: dict[str, SectionSpec] | None = None) -> SectionSpec:
    if specs is None:
        specs = analyze_template()
    key = normalize(section_name)
    if key in specs:
        return specs[key]
    return SectionSpec(heading=section_name, section_type=SectionType.NARRATIVE.value)
