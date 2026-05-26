import json
from concurrent.futures import ThreadPoolExecutor, as_completed

from docx import Document

from rag.ai.generic_section_generator import generate_section
from rag.config import get_config, project_path
from rag.skills.compliance_skill import ComplianceSkill
from rag.skills.models import ProjectContext, project_context_from_dict
from rag.skills.pm_skill import PMSkill
from rag.skills.review_skill import ReviewAuditSkill
from rag.skills.registry import get_registry
from rag.template.template_analyzer import analyze_template


class OrchestratorAgent:
    """Plans section generation, dispatches typed generation, runs validation."""

    def __init__(self, enabled_skills: list[str] | None = None):
        self.registry = get_registry()
        self.enabled_skills = enabled_skills
        self.pm_skill = PMSkill()
        self.compliance_skill = ComplianceSkill()
        self.review_skill = ReviewAuditSkill()
        self._template_specs = None

    def _resolve_enabled_skills(self, context: dict) -> list[str]:
        if self.enabled_skills:
            return self.enabled_skills
        from_context = context.get("enabled_skills")
        if from_context:
            return list(from_context)
        pipeline = self.registry.pipeline_for_document("IPP")
        return [s.name for s in pipeline]

    def _get_specs(self):
        if self._template_specs is None:
            self._template_specs = analyze_template()
        return self._template_specs

    def prepare(self, context: dict, doc: Document) -> tuple[dict, list[dict]]:
        enabled = self._resolve_enabled_skills(context)
        self.enabled_skills = enabled

        project_ctx = project_context_from_dict(context)
        enriched = self.pm_skill.run(project_ctx) if "pm" in enabled else project_ctx.to_dict()
        enriched["enabled_skills"] = enabled
        enriched["_active_skill_instructions"] = self.registry.format_instructions_for_prompt(
            enabled, phase="generation"
        )

        matrix = self.compliance_skill.run(project_ctx, doc=doc)
        plan = self.compliance_skill.to_plan(matrix)
        specs = self._get_specs()
        for item in plan:
            key = item["section"].strip().lower()
            spec = specs.get(key)
            if spec:
                item["section_type"] = spec.section_type
                item["section_spec"] = spec
        return enriched, plan

    def generate_section_content(self, section: str, context: dict, enriched: dict, plan_item: dict):
        spec = plan_item.get("section_spec")
        if spec is None:
            from rag.template.template_analyzer import get_section_spec

            spec = get_section_spec(section, self._get_specs())
        merged = {**context, **enriched}
        return generate_section(
            section, merged, section_spec=spec, enriched_context=enriched
        )

    def generate_all_parallel(self, plan: list[dict], context: dict, enriched: dict, max_workers: int = 4) -> dict:
        results = {}
        tasks = [p for p in plan if "NA" not in p["status"]]
        if not tasks:
            return results

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(
                    self.generate_section_content, t["section"], context, enriched, t
                ): t["section"]
                for t in tasks
            }
            for future in as_completed(futures):
                section = futures[future]
                try:
                    results[section] = future.result()
                except Exception as e:
                    print(f"Generation failed for {section}: {e}")
                    results[section] = "Content generation failed."
        return results

    def validate(self, context: dict, plan: list[dict], generated: dict):
        project_ctx = project_context_from_dict(context)
        text_generated = {
            k: (json.dumps(v) if isinstance(v, list) else str(v))
            for k, v in generated.items()
        }
        if "review-audit" not in (self.enabled_skills or context.get("enabled_skills", [])):
            from rag.skills.models import ValidationResult

            return ValidationResult(passed=True, score=10.0, issues=[], suggestions=[])

        review_instructions = self.registry.format_instructions_for_prompt(
            self._resolve_enabled_skills(context), phase="review"
        )
        return self.review_skill.run(
            project_ctx, plan, text_generated, skill_instructions=review_instructions
        )
