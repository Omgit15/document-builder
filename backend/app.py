import os
from pathlib import Path

import yaml
from docx import Document
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from rag.builder.template_document_builder import generate_document
from rag.data_loader.excel_loader import (
    get_project_context,
    get_project_list,
    load_projects_from_excel,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

EXCEL_PATH = "data/newpar/ipms_dump.xlsx"
PROJECT_ROOT = os.path.abspath(os.getcwd())


class GenerateRequest(BaseModel):
    project_name: str | None = None
    context: dict
    generation_mode: str = "sequential"


class ReviewSectionRequest(BaseModel):
    file_path: str
    section_name: str
    review_prompt: str
    context: dict


class ReviewSectionPreviewRequest(BaseModel):
    file_path: str
    section_name: str
    review_prompt: str
    context: dict


class ApplySectionUpdateRequest(BaseModel):
    file_path: str
    section_name: str
    updated_text: str


def _extract_sections(file_path: str):
    doc = Document(file_path)
    sections = []
    active_section = None

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        if para.style.name.startswith("Heading"):
            if active_section:
                active_section["full_text"] = active_section["full_text"].strip()
                active_section["preview"] = active_section["full_text"][:240]
                sections.append(active_section)

            active_section = {"title": text, "full_text": ""}
            continue

        if active_section:
            active_section["full_text"] += f"{text}\n"

    if active_section:
        active_section["full_text"] = active_section["full_text"].strip()
        active_section["preview"] = active_section["full_text"][:240]
        sections.append(active_section)

    return sections


def _get_section_text(file_path: str, section_name: str):
    sections = _extract_sections(file_path)
    for section in sections:
        if section["title"] == section_name:
            return section["full_text"]
    return ""


def _replace_section_text(file_path: str, section_name: str, new_text: str):
    doc = Document(file_path)
    updated = False

    for para in doc.paragraphs:
        if para.style.name.startswith("Heading") and para.text.strip() == section_name:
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

            insertion_anchor = para._element
            lines = [line.strip() for line in new_text.splitlines() if line.strip()]
            if not lines:
                lines = ["Content updated."]

            for line in lines:
                new_p = OxmlElement("w:p")
                insertion_anchor.addnext(new_p)
                paragraph = Paragraph(new_p, para._parent)
                paragraph.text = line
                insertion_anchor = new_p

            updated = True
            break

    if not updated:
        raise HTTPException(status_code=404, detail="Section not found in generated document")

    doc.save(file_path)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/skills")
def list_skills(document_type: str = "Integrated Project Plan (IPP)"):
    """Discover agentskills.io skills (metadata only — progressive disclosure stage 1)."""
    from rag.skills.registry import SPEC_URL, get_registry

    registry = get_registry()
    registry.discover()

    config_path = Path(PROJECT_ROOT) / "config" / "skills.yaml"
    cfg = {}
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}

    doc_key = "IPP"
    doc_cfg = cfg.get("document_types", {}).get(doc_key, {})
    pipeline_names = doc_cfg.get("skills", [])

    pipeline = []
    for sid in pipeline_names:
        skill = registry.get(sid)
        if not skill:
            continue
        summary = skill.discovery_summary
        pipeline.append(
            {
                "id": skill.name,
                "name": skill.name,
                "description": skill.description,
                "section_types": skill.section_types,
                "license": skill.license,
                "compatibility": skill.compatibility,
                "metadata": skill.metadata,
                "spec": SPEC_URL,
                "skill_path": str(skill.skill_dir),
                "order": len(pipeline) + 1,
            }
        )

    return {
        "format": "agentskills.io",
        "spec_url": cfg.get("spec_url", SPEC_URL),
        "document_type": document_type,
        "document_key": doc_key,
        "pipeline": pipeline,
        "all_skills": registry.list_discovery(),
    }


@app.get("/skills/{skill_name}")
def get_skill(skill_name: str, activate: bool = False):
    """Get skill metadata, or full activation payload (instructions + resources)."""
    from rag.skills.registry import get_registry

    registry = get_registry()
    skill = registry.get(skill_name)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill not found: {skill_name}")

    if activate:
        return {"format": "agentskills.io", **skill.activation_payload}
    return {"format": "agentskills.io", **skill.discovery_summary}


@app.get("/projects")
def list_projects():
    df = load_projects_from_excel(EXCEL_PATH)
    return {"projects": get_project_list(df)}


@app.get("/projects/{project_name}")
def project_context(project_name: str):
    df = load_projects_from_excel(EXCEL_PATH)
    project_names = get_project_list(df)
    if project_name not in project_names:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"context": get_project_context(df, project_name)}

@app.post("/generate")
def generate(req: GenerateRequest):
    result = generate_document(req.context, req.generation_mode)
    file_path = result.get("file_path")
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=500, detail="Document generated but file not found")

    sections_summary = _extract_sections(file_path)
    return {
        "status": "success",
        "file_path": file_path,
        "sections_summary": sections_summary,
        "validation": result.get("validation"),
    }


@app.post("/review-section")
def review_section(req: ReviewSectionRequest):
    if not os.path.exists(req.file_path):
        raise HTTPException(status_code=404, detail="Generated file not found")
    if not req.review_prompt.strip():
        raise HTTPException(status_code=400, detail="Review prompt cannot be empty")

    from rag.llm.copilot_client import generate_with_copilot

    existing_text = _get_section_text(req.file_path, req.section_name)
    if not existing_text:
        raise HTTPException(status_code=404, detail="Section not found or section content empty")

    prompt = f"""
You are improving one section in an Integrated Project Plan.

Section name: {req.section_name}

Project context:
{req.context}

Current section content:
{existing_text}

Improvement request from PM:
{req.review_prompt}

Return only the revised section content.
"""
    improved_text = generate_with_copilot(prompt).strip()
    if not improved_text:
        raise HTTPException(status_code=500, detail="No improved text generated")

    _replace_section_text(req.file_path, req.section_name, improved_text)
    sections_summary = _extract_sections(req.file_path)

    return {
        "status": "success",
        "file_path": req.file_path,
        "section_name": req.section_name,
        "previous_text": existing_text,
        "updated_text": improved_text,
        "sections_summary": sections_summary,
    }


@app.get("/document-sections")
def document_sections(file_path: str):
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Generated file not found")
    return {"sections_summary": _extract_sections(file_path)}


@app.post("/review-section-preview")
def review_section_preview(req: ReviewSectionPreviewRequest):
    if not os.path.exists(req.file_path):
        raise HTTPException(status_code=404, detail="Generated file not found")
    if not req.review_prompt.strip():
        raise HTTPException(status_code=400, detail="Review prompt cannot be empty")

    from rag.llm.copilot_client import generate_with_copilot

    existing_text = _get_section_text(req.file_path, req.section_name)
    if not existing_text:
        raise HTTPException(status_code=404, detail="Section not found or section content empty")

    prompt = f"""
You are improving one section in an Integrated Project Plan.

Section name: {req.section_name}

Project context:
{req.context}

Current section content:
{existing_text}

Improvement request from PM:
{req.review_prompt}

Return only the revised section content.
"""
    improved_text = generate_with_copilot(prompt).strip()
    if not improved_text:
        raise HTTPException(status_code=500, detail="No improved text generated")

    return {
        "status": "success",
        "file_path": req.file_path,
        "section_name": req.section_name,
        "previous_text": existing_text,
        "proposed_text": improved_text,
    }


@app.post("/apply-section-update")
def apply_section_update(req: ApplySectionUpdateRequest):
    if not os.path.exists(req.file_path):
        raise HTTPException(status_code=404, detail="Generated file not found")
    if not req.updated_text.strip():
        raise HTTPException(status_code=400, detail="Updated text cannot be empty")

    previous_text = _get_section_text(req.file_path, req.section_name)
    if not previous_text:
        raise HTTPException(status_code=404, detail="Section not found or section content empty")

    _replace_section_text(req.file_path, req.section_name, req.updated_text.strip())
    sections_summary = _extract_sections(req.file_path)

    return {
        "status": "success",
        "file_path": req.file_path,
        "section_name": req.section_name,
        "previous_text": previous_text,
        "updated_text": req.updated_text.strip(),
        "sections_summary": sections_summary,
    }


@app.get("/download-document")
def download_document(file_path: str):
    absolute_path = os.path.abspath(file_path)
    if not absolute_path.startswith(PROJECT_ROOT):
        raise HTTPException(status_code=400, detail="Invalid file path")
    if not os.path.exists(absolute_path):
        raise HTTPException(status_code=404, detail="Document not found")

    return FileResponse(
        absolute_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=os.path.basename(absolute_path),
    )