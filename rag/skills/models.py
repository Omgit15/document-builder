from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProjectContext:
    project_name: str = ""
    process_category: str = ""
    project_scope: str = ""
    project_type: str = ""
    customer: str = ""
    domain: str = ""
    delivery_model: str = ""
    team_size: str = ""
    criticality: str = ""
    additional_context: str = ""

    def to_dict(self) -> dict:
        return {
            "project_name": self.project_name,
            "process_category": self.process_category,
            "project_scope": self.project_scope,
            "project_type": self.project_type,
            "customer": self.customer,
            "domain": self.domain,
            "delivery_model": self.delivery_model,
            "team_size": self.team_size,
            "criticality": self.criticality,
            "additional_context": self.additional_context,
        }


def project_context_from_dict(data: dict) -> ProjectContext:
    return ProjectContext(
        project_name=str(data.get("project_name", "")),
        process_category=str(data.get("process_category", "")),
        project_scope=str(data.get("project_scope", "")),
        project_type=str(data.get("project_type", "")),
        customer=str(data.get("customer", "")),
        domain=str(data.get("domain", "")),
        delivery_model=str(data.get("delivery_model", "")),
        team_size=str(data.get("team_size", "")),
        criticality=str(data.get("criticality", "")),
        additional_context=str(data.get("additional_context", "")),
    )


@dataclass
class SectionOutput:
    section_name: str
    content: Any
    section_type: str = "narrative"
    sources: list[str] = field(default_factory=list)
    skill_name: str = ""


@dataclass
class ValidationResult:
    passed: bool
    score: float = 0.0
    issues: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)


@dataclass
class SectionApplicability:
    process_element: str
    section_heading: str
    status: str
    justification: str = ""
