---
name: compliance
description: Applies process tailoring rules and maps IMS process elements to IPP template sections. Use when determining mandatory vs NA sections, process category tailoring, or compliance with the process tailoring matrix.
license: Proprietary
compatibility: Requires data/process_tailoring_matrix.xlsx and IPP template DOCX
metadata:
  author: genai-ipp-builder
  version: "1.0"
  implementation: rag.skills.compliance_skill.ComplianceSkill
  phase: generation
  section_types: conditional
---

# Compliance Skill — Process Tailoring

## When to Use

- At document generation start, before filling sections
- When process category is known (e.g. Task based Projects, Agile, etc.)
- When marking sections as Mandatory (M) or Not Applicable (NA)

## Instructions

1. Load tailoring rules from `data/process_tailoring_matrix.xlsx` for the project's **process category**.
2. Map each **process element** to the closest template heading using semantic matching (threshold ≥ 0.70).
3. For **NA** sections:
   - Insert clear NA text for narrative sections
   - Mark **all data rows** in section tables as N/A (not only a single placeholder paragraph)
   - Include justification referencing the tailoring matrix
4. For **Mandatory** sections, ensure generation runs — do not skip silently.
5. Do not mark a section NA without matrix justification.

## References

- Process tailoring matrix: `data/process_tailoring_matrix.xlsx`
- Tailoring guideline documents in IMS knowledge store
