from rag.skills.base import Skill
from rag.skills.models import ProjectContext


class PMSkill(Skill):
    name = "pm"
    description = "Enriches project context with structured scope, stakeholders, and milestones."

    def run(self, context: ProjectContext, **kwargs) -> dict:
        enriched = context.to_dict()
        scope = enriched.get("project_scope") or ""
        enriched["enriched_scope"] = scope
        enriched["stakeholders"] = self._infer_stakeholders(enriched)
        enriched["milestones"] = self._infer_milestones(enriched)
        if enriched.get("additional_context"):
            enriched["pm_notes"] = enriched["additional_context"]
        return enriched

    def _infer_stakeholders(self, ctx: dict) -> str:
        parts = []
        if ctx.get("customer"):
            parts.append(f"Customer: {ctx['customer']}")
        parts.append("Project Manager, Development Team, Quality Manager")
        if ctx.get("criticality", "").lower().find("safety") >= 0:
            parts.append("Safety Officer")
        return "; ".join(parts)

    def _infer_milestones(self, ctx: dict) -> str:
        model = (ctx.get("delivery_model") or "").lower()
        if "agile" in model:
            return "Inception, Sprint cycles, Release, Closure"
        return "Planning, Execution, Monitoring, Closure"
