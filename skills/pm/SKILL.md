---
name: pm
description: Enriches Integrated Project Plan content with project identity, scope, stakeholders, and milestones from NewPar/IPMS data. Use when filling IPP sections about project definition, scope, objectives, stakeholders, or schedule baseline.
license: Proprietary
compatibility: Requires GenAI IPP Builder backend with IPMS Excel dump and OpenAI API
metadata:
  author: genai-ipp-builder
  version: "1.0"
  implementation: rag.skills.pm_skill.PMSkill
  phase: generation
  section_types: narrative,hybrid,list
---

# PM Skill — Project Management Context

## When to Use

- Generating any IPP section that references project identity, scope, or delivery approach
- After project data is loaded from NewPar/IPMS
- Before section-level LLM generation

## Instructions

1. Treat **NewPar/IPMS project fields** as the primary source of truth (project name, customer, domain, scope, delivery model, criticality, process category).
2. Merge **PM additional context** from the user without overriding factual IPMS fields.
3. Infer a concise **stakeholder map** (customer, PM, dev team, quality; add safety officer for safety-critical projects).
4. Infer **milestones** from delivery model (Agile → inception/sprints/release/closure; otherwise planning/execution/monitoring/closure).
5. Never copy content verbatim from past IPP examples — use project facts first.
6. Write in professional enterprise tone suitable for Siemens IMS-aligned IPPs.

## Output Expectations

- Enriched context keys: `stakeholders`, `milestones`, `enriched_scope`, `pm_notes`
- All generated narrative must reference the **current project name** and domain where relevant
