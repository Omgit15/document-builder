"""
Agent Skills registry — https://agentskills.io/specification

Discovers skill directories containing SKILL.md, parses YAML frontmatter + markdown body,
and supports progressive disclosure (discovery → activation).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from rag.config import project_path

FRONTMATTER_PATTERN = re.compile(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n(.*)", re.DOTALL)
SPEC_URL = "https://agentskills.io/specification"


@dataclass
class AgentSkillDefinition:
    """Parsed agentskills.io skill."""

    name: str
    description: str
    instructions: str
    skill_dir: Path
    skill_md_path: Path
    license: str = ""
    compatibility: str = ""
    metadata: dict = field(default_factory=dict)
    allowed_tools: str = ""
    section_types: list[str] = field(default_factory=list)
    implementation: str = ""
    references: list[str] = field(default_factory=list)
    scripts: list[str] = field(default_factory=list)
    assets: list[str] = field(default_factory=list)

    @property
    def discovery_summary(self) -> dict:
        """Stage 1: metadata only (~100 tokens)."""
        return {
            "name": self.name,
            "description": self.description,
            "license": self.license,
            "compatibility": self.compatibility,
            "metadata": self.metadata,
            "section_types": self.section_types,
            "spec": SPEC_URL,
            "path": str(self.skill_dir),
        }

    @property
    def activation_payload(self) -> dict:
        """Stage 2: full instructions for LLM / agent."""
        return {
            **self.discovery_summary,
            "instructions": self.instructions,
            "references": self.references,
            "scripts": self.scripts,
            "assets": self.assets,
        }


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_PATTERN.match(text)
    if not match:
        raise ValueError("SKILL.md must start with YAML frontmatter (--- ... ---)")
    raw_yaml, body = match.group(1), match.group(2).strip()
    data = yaml.safe_load(raw_yaml) or {}
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML mapping")
    return data, body


def _list_optional_files(skill_dir: Path, subdir: str, extensions: tuple[str, ...]) -> list[str]:
    folder = skill_dir / subdir
    if not folder.is_dir():
        return []
    files = []
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.suffix.lower() in extensions:
            files.append(str(path.relative_to(skill_dir)).replace("\\", "/"))
    return files


def load_skill_from_dir(skill_dir: Path) -> AgentSkillDefinition:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        raise FileNotFoundError(f"Missing SKILL.md in {skill_dir}")

    text = skill_md.read_text(encoding="utf-8")
    meta, instructions = _parse_frontmatter(text)

    name = str(meta.get("name", "")).strip()
    if not name:
        raise ValueError(f"SKILL.md missing required 'name' in {skill_dir}")
    if name != skill_dir.name:
        raise ValueError(
            f"Skill name '{name}' must match directory '{skill_dir.name}' (agentskills.io spec)"
        )

    description = str(meta.get("description", "")).strip()
    if not description:
        raise ValueError(f"SKILL.md missing required 'description' in {skill_dir}")

    metadata = meta.get("metadata") or {}
    if not isinstance(metadata, dict):
        metadata = {}

    section_types_raw = metadata.get("section_types", "")
    if isinstance(section_types_raw, str):
        section_types = [s.strip() for s in section_types_raw.split(",") if s.strip()]
    elif isinstance(section_types_raw, list):
        section_types = [str(s) for s in section_types_raw]
    else:
        section_types = []

    return AgentSkillDefinition(
        name=name,
        description=description,
        instructions=instructions,
        skill_dir=skill_dir.resolve(),
        skill_md_path=skill_md.resolve(),
        license=str(meta.get("license", "") or ""),
        compatibility=str(meta.get("compatibility", "") or ""),
        metadata={str(k): str(v) for k, v in metadata.items()},
        allowed_tools=str(meta.get("allowed-tools", meta.get("allowed_tools", "")) or ""),
        section_types=section_types,
        implementation=str(metadata.get("implementation", "") or ""),
        references=_list_optional_files(skill_dir, "references", (".md", ".txt", ".json", ".yaml", ".yml")),
        scripts=_list_optional_files(skill_dir, "scripts", (".py", ".sh", ".js", ".ps1")),
        assets=_list_optional_files(
            skill_dir, "assets", (".md", ".txt", ".json", ".yaml", ".docx", ".html")
        ),
    )


class SkillRegistry:
    """Discovers and loads agentskills.io skill folders."""

    def __init__(self, roots: list[str] | None = None):
        self.roots = roots or self._default_roots()
        self._skills: dict[str, AgentSkillDefinition] = {}
        self._loaded = False

    @staticmethod
    def _default_roots() -> list[str]:
        return ["skills", ".cursor/skills"]

    def discover(self, force: bool = False) -> dict[str, AgentSkillDefinition]:
        if self._loaded and not force:
            return self._skills

        found: dict[str, AgentSkillDefinition] = {}
        for root_rel in self.roots:
            root = Path(project_path(root_rel))
            if not root.is_dir():
                continue
            for child in sorted(root.iterdir()):
                if not child.is_dir():
                    continue
                try:
                    skill = load_skill_from_dir(child)
                    found[skill.name] = skill
                except (ValueError, FileNotFoundError) as e:
                    print(f"Skipping skill folder {child.name}: {e}")

        self._skills = found
        self._loaded = True
        return self._skills

    def get(self, name: str) -> AgentSkillDefinition | None:
        self.discover()
        return self._skills.get(name)

    def list_discovery(self) -> list[dict]:
        self.discover()
        return [s.discovery_summary for s in self._skills.values()]

    def activate(self, name: str) -> dict | None:
        skill = self.get(name)
        return skill.activation_payload if skill else None

    def pipeline_for_document(
        self, document_key: str = "IPP", pipeline_names: list[str] | None = None
    ) -> list[AgentSkillDefinition]:
        self.discover()
        if pipeline_names:
            names = pipeline_names
        else:
            names = self._pipeline_from_config(document_key)
        return [self._skills[n] for n in names if n in self._skills]

    def _pipeline_from_config(self, document_key: str) -> list[str]:
        cfg_path = Path(project_path("config/skills.yaml"))
        if not cfg_path.exists():
            return list(self._skills.keys())
        with open(cfg_path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
        return cfg.get("document_types", {}).get(document_key, {}).get("skills", [])

    def format_instructions_for_prompt(
        self, skill_names: list[str], phase: str = "generation"
    ) -> str:
        """Combine activated skill bodies for injection into LLM prompts."""
        parts = []
        for name in skill_names:
            skill = self.get(name)
            if not skill:
                continue
            meta_phase = skill.metadata.get("phase", "generation")
            if phase == "generation" and meta_phase == "review":
                continue
            if phase == "review" and meta_phase != "review" and name != "review-audit":
                continue
            parts.append(
                f"### Agent Skill: {skill.name}\n"
                f"{skill.description}\n\n"
                f"{skill.instructions}"
            )
        return "\n\n---\n\n".join(parts) if parts else ""


_registry: SkillRegistry | None = None


def get_registry() -> SkillRegistry:
    global _registry
    if _registry is None:
        _registry = SkillRegistry()
    return _registry
