import os

from docx import Document
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

from rag.builder.docx_insertion import fill_table_with_text, mark_table_na
from rag.config import get_config, project_path
from rag.orchestrator.orchestrator import OrchestratorAgent

BASE_DIR = os.getcwd()
OUTPUT_PATH = os.path.join(BASE_DIR, "Generated_IPP.docx")


def normalize(text):
    return text.strip().lower()


def get_section_table(start_para):
    current = start_para._element
    while True:
        next_element = current.getnext()
        if next_element is None:
            return None
        if next_element.tag.endswith("p"):
            next_para = Paragraph(next_element, start_para._parent)
            if next_para.style.name.startswith("Heading"):
                return None
        if next_element.tag.endswith("tbl"):
            from docx.table import Table

            return Table(next_element, start_para._parent)
        current = next_element


def _clear_section_content(para):
    current_element = para._element
    while True:
        next_element = current_element.getnext()
        if next_element is None:
            break
        if next_element.tag.endswith("p"):
            next_para = Paragraph(next_element, para._parent)
            if next_para.style.name.startswith("Heading"):
                break
        parent = next_element.getparent()
        parent.remove(next_element)


def _insert_content_after_heading(para, content, section_table=None):
    if section_table is not None:
        para._element.addnext(section_table._element)
        fill_table_with_text(section_table, content)
        return

    text = content if isinstance(content, str) else str(content)
    new_p = OxmlElement("w:p")
    para._element.addnext(new_p)
    new_para = Paragraph(new_p, para._parent)
    new_para.text = text


def _apply_plan_to_document(doc, plan, context, orchestrator, enriched, precomputed_ai=None):
    generated_log = dict(precomputed_ai or {})

    for item in plan:
        section = item["section"]
        status = item["status"]
        justification = item.get("justification", "")

        for para in doc.paragraphs:
            if normalize(para.text) != normalize(section):
                continue

            section_table = get_section_table(para)
            _clear_section_content(para)

            if "NA" in status:
                print(f"Marking NA: {section}")
                if section_table:
                    para._element.addnext(section_table._element)
                    mark_table_na(section_table, justification)
                else:
                    na_text = (
                        f"Not Applicable for this process category. {justification}".strip()
                    )
                    _insert_content_after_heading(para, na_text)
                break

            if precomputed_ai is not None and section in precomputed_ai:
                ai_content = precomputed_ai[section]
            else:
                print(f"Generating: {section}")
                try:
                    ai_content = orchestrator.generate_section_content(
                        section, context, enriched, item
                    )
                    if ai_content is None or (
                        isinstance(ai_content, str) and not ai_content.strip()
                    ):
                        raise ValueError("Empty AI response")
                except Exception as e:
                    print(f"AI failed for {section}: {e}")
                    ai_content = "Content generation failed."
                generated_log[section] = ai_content

            if isinstance(ai_content, str) and ai_content.strip().upper() == "NA":
                if section_table:
                    para._element.addnext(section_table._element)
                    mark_table_na(section_table)
                else:
                    _insert_content_after_heading(para, "Not Applicable for this project.")
                break

            _insert_content_after_heading(para, ai_content, section_table)
            break

    return generated_log


def generate_document(context, generation_mode="sequential"):
    template_path = project_path(get_config()["paths"]["template_path"])
    process_category = context.get("process_category", "")
    print(f"\nGenerating IPP for process category: {process_category}\n")

    doc = Document(template_path)
    orchestrator = OrchestratorAgent()
    enriched, plan = orchestrator.prepare(context, doc)

    print("\nSection generation plan:")
    for item in plan:
        print(f"  - {item['section']} [{item['status']}] type={item.get('section_type', 'narrative')}")

    mode = (generation_mode or "sequential").strip().lower()
    precomputed = None

    if mode == "parallel":
        try:
            print("\nParallel generation mode\n")
            precomputed = orchestrator.generate_all_parallel(plan, context, enriched)
        except Exception as e:
            print(f"Parallel mode failed, falling back to sequential: {e}")
            precomputed = None

    generated_log = _apply_plan_to_document(
        doc, plan, context, orchestrator, enriched, precomputed_ai=precomputed
    )

    validation = orchestrator.validate(context, plan, generated_log)
    print(f"\nValidation score: {validation.score}/10")
    if validation.issues:
        print("Issues:", validation.issues)
    if validation.suggestions:
        print("Suggestions:", validation.suggestions[:5])

    doc.save(OUTPUT_PATH)
    print(f"\nDocument saved: {OUTPUT_PATH}")

    return {
        "file_path": OUTPUT_PATH,
        "sections": {},
        "validation": {
            "passed": validation.passed,
            "score": validation.score,
            "issues": validation.issues,
            "suggestions": validation.suggestions,
        },
        "enriched_context": enriched,
    }
