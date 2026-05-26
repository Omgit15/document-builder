# GenAI IPP Builder - Phased Implementation Plan

## Objective

Deliver a compelling PM workflow where project data + PM natural-language context produce a baseline IPP, followed by section-wise review and targeted section improvement.

## Phase 1 (Demo-Ready End-to-End Flow)

### Demo Story

1. PM selects project from IPMS dump-backed list.
2. PM views rich project overview in tabbed format.
3. PM adds additional natural-language context.
4. PM generates baseline IPP document.
5. PM sees section-by-section overview of generated baseline.
6. PM goes to Review tab, selects a section, and writes a precise improvement prompt.
7. System updates that specific section and returns refreshed overview.

### Backend Deliverables

- `POST /generate` returns:
  - generation status
  - output file path
  - section summaries (`title`, `preview`, `full_text`)
- Add section extraction helper from generated `.docx`.
- Add `POST /review-section` endpoint:
  - input: `file_path`, `section_name`, `review_prompt`, `context`
  - output: previous section text, updated section text, refreshed section summaries
- Basic error handling that keeps demo resilient.

### Frontend Deliverables

- Generate tab shows:
  - generation action and status
  - section overview cards from backend response
- Review tab shows:
  - section selector
  - review prompt box
  - update action
  - before/after section output snippet
- Keep existing visual design system and navigation consistent.

### Acceptance Criteria

- One complete PM workflow works without manual backend intervention.
- Generated `.docx` is created and editable via Review flow.
- Section overview updates after section improvement.
- No fatal crash on normal happy-path demo.

## Phase 2 (Reliability and Performance)

- Cache IPMS dataframe with reload strategy.
- Avoid repeated heavy initialization where possible.
- Unique output file naming to avoid overwrite collisions.
- Typed request models and stricter validation.
- Structured logging with sensitive-data-safe output.

## Phase 3 (Security and Architecture Hardening)

- Remove any hardcoded secret patterns; env-only secret management.
- Environment-based CORS policy.
- API auth and rate limiting.
- Background jobs for long-running generation/review.
- Artifact lifecycle/download strategy.

## Phase 4 (Quality and Release Readiness)

- Unit tests for mapping/extraction/update logic.
- API contract tests.
- UI smoke tests for full PM flow.
- Release checklist and runbook.

## Immediate Next Step

Implement Phase 1 fully first to maximize demo impact.
