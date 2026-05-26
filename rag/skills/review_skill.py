from rag.skills.base import Skill
from rag.skills.models import ProjectContext, ValidationResult


class ReviewAuditSkill(Skill):
    name = "review_audit"
    description = "Post-generation validation pass for gaps and inconsistencies."

    def run(
        self,
        context: ProjectContext,
        plan: list[dict],
        generated: dict[str, str],
        skill_instructions: str = "",
        **kwargs,
    ) -> ValidationResult:
        _ = skill_instructions  # reserved for future LLM-based audit using SKILL.md body
        issues = []
        suggestions = []

        for item in plan:
            section = item["section"]
            status = item["status"]
            if "NA" in status:
                continue
            content = generated.get(section, "")
            if not content or str(content).strip() in ("", "Content generation failed."):
                issues.append(f"Missing or failed content for section: {section}")
            elif len(str(content)) < 80 and item.get("section_type") != "table":
                suggestions.append(f"Section '{section}' may be too brief; consider expanding.")

        project_name = context.project_name
        if project_name:
            for section, content in generated.items():
                if project_name.lower() not in str(content).lower() and len(str(content)) > 200:
                    suggestions.append(
                        f"Section '{section}' may lack project-specific naming."
                    )
                    break

        score = max(0.0, 10.0 - len(issues) * 2.0 - len(suggestions) * 0.5)
        return ValidationResult(
            passed=len(issues) == 0,
            score=round(score, 1),
            issues=issues,
            suggestions=suggestions,
        )
