# Next Demo Requirements Baseline

This document is the agreed baseline for the next development cycle.
Use this as the source of truth before implementing any new changes.

## 1) Success Definition

The application is considered successful only if it demonstrates all of the following:

1. Generates a project-specific baseline IPP from NewPar/IPMS project data + PM context.
2. Preserves Word document fidelity in preview and updates (not generic HTML-only rendering).
3. Supports iterative section improvement with controlled apply-to-baseline behavior.
4. Runs standards-based document review and improves until confidence score >= 8.5/10.

Simple document generation alone is NOT sufficient.

---

## 2) Core Product Workflow (Target)

1. PM loads project and document type.
2. PM provides additional context in natural language.
3. System generates baseline IPP.
4. PM reviews full document or specific sections.
5. PM requests section improvements with specific prompts.
6. System previews proposed updates, then applies selected changes to baseline.
7. Standards review engine evaluates document quality and compliance score.
8. Iteration loop continues until threshold (>= 8.5/10) or user stop.

---

## 3) RAG Behavior Correction (Critical)

### Current issue (must be fixed)

- Output is over-copying from past IPPs and IMS documents.
- This leads to generic or reused content that is not project-specific.

### Intended RAG behavior

#### A) Past IPPs role

- Serve as **style/reference exemplars**:
  - structure
  - tone
  - level of detail
  - section writing patterns
- Use direct content carry-over only for genuinely static reusable text.
- Do NOT copy project-specific content from prior IPPs into new project IPP.

#### B) IMS documents role

- Serve as **guardrails and process guidance**:
  - what should be done
  - how it should be done
  - process compliance constraints
- IMS content should guide generation logic, not dominate generated narrative.

#### C) Primary source of truth for output

1. NewPar/IPMS project data (project-specific facts).
2. PM-provided context.
3. Tailoring/process rules.
4. Reference style from past IPPs.
5. IMS procedural constraints.

Generation must prioritize project specificity first, compliance second, style third.

---

## 4) Document Fidelity Requirements

1. Preview should represent Word document format as closely as possible.
2. Section updates must preserve formatting intent:
   - paragraph boundaries
   - heading hierarchy
   - table presence and structure
   - spacing and style consistency
3. Update operations should avoid destructive overwrite of unrelated styling/content.

---

## 5) Quality and Accuracy Requirements

Need measurable confidence against manual PM-authored baseline quality:

- Section relevance to selected project
- Tailoring compliance
- Coverage completeness
- Auditability/readiness
- Clarity and actionability of plan

Introduce score framework (0-10) and target >= 8.5 for demo success.

---

## 6) Standards Review Bot Requirements

Review bot should evaluate generated IPP against:

- ISO-aligned requirements (as defined for the use case)
- Audit requirements
- CMMI Dev 3.0 expectations
- Internal process/tailoring obligations

Output should include:

- confidence score
- per-section issues
- missing evidence/compliance gaps
- recommended corrective prompts

System should support iterative correction until score target is met.

---

## 7) UX Expectations for Next Demo

1. PM can clearly see where to:
   - review content
   - prompt improvements
   - preview proposals
   - apply updates
2. Review flow must be efficient for section-by-section refinement.
3. Updated document must remain downloadable at every stage.

---

## 8) Non-Goals / Clarifications

- Goal is not to create a synthetic copy of historical IPPs.
- Goal is not to output compliance claims without traceable rationale.
- Goal is to generate project-specific, process-compliant, high-confidence planning content.

---

## 9) Implementation Guiding Principle

The system should behave like:

- **Planner:** creates project-specific plan content.
- **Process expert:** enforces tailoring and standards.
- **Editor:** supports iterative section refinement.
- **Reviewer:** quantifies quality and drives improvement loop.

It should NOT behave like a copy-and-paste engine over reference documents.

---

## 10) Current RAG System Evaluation (As-Is)

This section evaluates whether the current multi-layer RAG stack is sufficient for the next-demo target.

### Summary verdict

Current architecture is a good prototype foundation, but **not yet sufficient** to reliably meet next-demo quality requirements (project specificity, formatting fidelity, standards-based confidence scoring).

### Observations from current implementation

1. **Single generic retrieval query per section**
   - Current query shape is broadly "section + IMS guidelines".
   - It does not explicitly separate retrieval intent by source type (project facts vs IMS guardrails vs style exemplars).
   - Result: high risk of generic content and source over-dominance.

2. **No source-role control in generation**
   - Retrieved knowledge is merged into one blob and sent to generation prompt.
   - No source attribution weighting or hard constraints to prevent over-copy.
   - Result: model can overuse past IPP/IMS language.

3. **No explicit anti-copy / novelty constraints**
   - No lexical overlap limits against retrieved chunks.
   - No "project specificity" guard before accepting output.
   - Result: outputs may be structurally good but semantically reused.

4. **Tailoring is applied, but compliance evidence is not validated**
   - Tailoring matrix determines section applicability.
   - There is no post-generation validator ensuring required controls/evidence are present per standard.
   - Result: section presence != compliance completeness.

5. **Document update engine is structurally functional, not style-fidelity complete**
   - Section replacement by heading boundary works.
   - Table handling currently fills rows/cells in a simplistic way.
   - Run-level formatting (font, color, mixed emphasis, spacing rules) not preserved deterministically.

6. **No quantitative document correctness loop**
   - No standards reviewer/scorer integrated to iteratively improve toward target confidence score.
   - Result: no measurable proof of quality progression to >= 8.5.

7. **Performance improvements exist (parallel mode), quality governance does not**
   - Parallel section generation improves speed.
   - No quality gate to block low-confidence sections before final baseline acceptance.

8. **Traceability is missing**
   - No section-level "why this was generated" evidence trail.
   - No source citations per section (project fields used, IMS clauses used, style reference used).
   - Result: weak auditability and hard stakeholder trust conversations.

---

## 11) Tech / Algorithm Requirements to Add (Mandatory)

These are the implementation requirements derived from the evaluation above.

### A) Retrieval architecture requirements

1. **Multi-channel retrieval pipeline**
   - Channel 1: Project facts (NewPar/IPMS + PM context) [highest priority]
   - Channel 2: Tailoring and process obligations
   - Channel 3: IMS procedural guardrails
   - Channel 4: Past IPP style exemplars (structure/tone only)

2. **Section intent-aware retrieval**
   - Query template must include section goal + required evidence fields + project-specific anchors.
   - Top-k should be independently tuned per channel, not globally shared.

3. **Source weighting policy**
   - Hard policy: project facts dominate.
   - IMS contributes constraints/checklist logic.
   - Past IPPs contribute style signals, not primary content payload.

### B) Generation control requirements

4. **Two-stage generation**
   - Stage 1: Section fact plan (structured bullets of project-specific points and mandatory controls).
   - Stage 2: Natural-language drafting from approved fact plan.

5. **Anti-copy guard**
   - Similarity cap against reference chunks for non-static sections.
   - Reject/regenerate if overlap exceeds threshold without static-content exception.

6. **Project-specificity validator**
   - Require section to reference relevant project entities (scope, constraints, team/process data, PM context).
   - Reject generic outputs lacking project anchors.

### C) Standards and correctness requirements

7. **Standards rule engine**
   - Encode ISO/audit/CMMI checks as section-level control rules.
   - Rules produce pass/fail plus missing evidence diagnostics.

8. **Confidence scoring framework (0-10)**
   - Weighted dimensions:
     - project specificity
     - tailoring compliance
     - standards coverage
     - clarity/actionability
     - document consistency
   - Target gate: >= 8.5 required for "ready" status.

9. **Iterative reviewer loop**
   - Reviewer proposes corrective prompts per low-scoring section.
   - Regenerate only affected sections.
   - Re-score until threshold or max iterations reached.

### D) Word-fidelity and editing requirements

10. **Style-preserving section writer**
    - Preserve paragraph style ids, spacing, numbering, run-level formatting where possible.
    - Table updates must map generated content into table semantics (not blanket fill).

11. **Word-first preview strategy**
    - Provide native-like document preview pathway aligned to `.docx` output.
    - HTML summary may exist, but must not be presented as authoritative formatting preview.

### E) Governance and traceability requirements

12. **Section-level traceability object**
    - For each section store:
      - project fields used
      - tailoring rules applied
      - IMS constraints used
      - style references used
      - reviewer score before/after

13. **Quality gate before finalization**
    - "Download final" enabled only when:
      - mandatory sections complete
      - no critical compliance gap
      - confidence threshold met (or user explicitly overrides with warning)

### F) Performance requirements (without quality regression)

14. **Parallel generation with quality checkpoints**
    - Keep parallel mode for speed.
    - Add post-generation validators before sections are accepted into baseline.

15. **Caching and deterministic behavior**
    - Cache retrieval indexes and static standards check artifacts.
    - Lock reviewer rubric version for repeatable scores across runs.

---

## 12) Definition of "Good" for Next Demo

For the next demo, the system must demonstrate:

1. Fast baseline generation (parallel allowed).
2. Section-level improvement with style-safe apply.
3. Standards review output with explainable score.
4. Iterative improvement progression toward >= 8.5.
5. Final downloadable document with traceable confidence rationale.

