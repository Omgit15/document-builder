from docx import Document

from rag.config import get_config, project_path
from rag.rules.section_matcher import match_sections
from rag.rules.tailoring_engine import get_required_sections
from rag.skills.base import Skill
from rag.skills.models import ProjectContext, SectionApplicability


class ComplianceSkill(Skill):
    name = "compliance"
    description = "Applies tailoring rules and maps process elements to template sections."

    def run(self, context: ProjectContext, doc: Document | None = None, **kwargs) -> list[SectionApplicability]:
        rules = get_required_sections(context.process_category)
        if doc is None:
            template_path = project_path(get_config()["paths"]["template_path"])
            doc = Document(template_path)

        headings = [
            p.text.strip()
            for p in doc.paragraphs
            if p.style.name.startswith("Heading") and p.text.strip()
        ]
        mapping = match_sections(list(rules.keys()), headings)

        matrix = []
        for process, status in rules.items():
            heading = mapping.get(process, "")
            justification = ""
            if str(status).upper() == "NA":
                justification = (
                    f"Not mandatory for process category '{context.process_category}' per tailoring matrix."
                )
            elif heading:
                justification = f"Mandatory section mapped to template heading '{heading}'."
            matrix.append(
                SectionApplicability(
                    process_element=process,
                    section_heading=heading or "",
                    status=str(status).strip().upper(),
                    justification=justification,
                )
            )
        return matrix

    def to_plan(self, matrix: list[SectionApplicability]) -> list[dict]:
        seen = set()
        plan = []
        for item in matrix:
            if not item.section_heading or item.section_heading in seen:
                continue
            seen.add(item.section_heading)
            plan.append(
                {
                    "process": item.process_element,
                    "section": item.section_heading,
                    "status": item.status,
                    "justification": item.justification,
                }
            )
        return plan
