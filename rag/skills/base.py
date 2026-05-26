from abc import ABC, abstractmethod

from rag.skills.models import ProjectContext, SectionOutput, ValidationResult


class Skill(ABC):
    name: str = "base"
    description: str = ""
    applicable_section_types: list[str] = []
    applicable_document_types: list[str] = ["IPP"]

    @abstractmethod
    def run(self, context: ProjectContext, **kwargs):
        raise NotImplementedError

    def validate(self, output) -> ValidationResult:
        return ValidationResult(passed=True, score=10.0)
