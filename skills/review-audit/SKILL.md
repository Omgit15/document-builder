---
name: review-audit
description: Post-generation quality audit for IPP baseline documents. Use after all sections are generated to score completeness, project specificity, and consistency before delivery.
license: Proprietary
compatibility: Requires generated DOCX baseline from IPP builder
metadata:
  author: genai-ipp-builder
  version: "1.0"
  implementation: rag.skills.review_skill.ReviewAuditSkill
  phase: review
  section_types: ""
---

# Review & Audit Skill

## When to Use

- After baseline IPP generation completes
- Before PM sign-off or document download
- When demo quality threshold is **≥ 8.5 / 10**

## Instructions

1. Verify every **non-NA** planned section has non-empty content (no "Content generation failed").
2. Flag sections under **80 characters** (except table sections) as potentially too brief.
3. Check at least one substantive section mentions the **project name** for specificity.
4. Score: start at 10.0, subtract 2.0 per critical issue, 0.5 per suggestion.
5. `passed` = no critical issues (missing/failed sections).
6. Provide actionable **suggestions** (not generic praise).

## Demo Threshold

- Target score: **8.5 / 10**
- Surface score prominently in the Generate tab for stakeholder demos
