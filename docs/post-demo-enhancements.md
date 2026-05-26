# Post-Demo Enhancements Backlog

This file tracks improvements intentionally deferred to keep the current demo stable.

## Data Integration

- Replace Excel dump simulation with direct NewPar API integration.
- Create a provider abstraction (`excel` vs `newpar_api`) so switching source does not impact UI components.
- Add backend caching for project metadata and details to reduce repeated fetch latency.

## Project Overview (UI/UX)

- Align Project Overview inner tabs to match NewPar tab sequence exactly, including final field order per tab.
- Add tab-specific empty-state guidance (for missing fields in source) with PM-friendly wording.
- Add progressive disclosure for very long sections (collapsible groups, sticky mini nav).
- Add export/print-friendly Project Overview mode for PM walkthroughs.

## Risk/Signal System

- Make signal label/tone mapping backend-driven (config file or API payload), not hardcoded in frontend.
- Support organization-specific rating vocabularies (e.g., numeric levels, C1/C2/C3, Red/Amber/Green).
- Add tooltip legend explaining rating meaning and source fields.

## Backend/API Hardening

- Add endpoint response contracts/schemas for `tab_sections` and overview metadata.
- Add centralized error model for API responses to improve frontend error handling consistency.
- Add request validation and safe fallbacks for missing/renamed columns in source data.
- Add structured logging (request id, project id, source type, timing).

## Security & Configuration

- Remove hardcoded secret usage patterns; move all credentials to environment variables and secret manager flow.
- Add `.env.example` and startup validation for required environment keys.
- Restrict CORS origins by environment (local/dev/prod) instead of wildcard.

## Performance & Reliability

- Add loading skeletons for overview fields and tabs.
- Debounce/retry strategies for project detail fetches.
- Add monitoring hooks for API latency and generation success/failure.

## QA & Release Readiness

- Add backend unit tests for section mapping and field normalization.
- Add frontend tests for tab rendering, signal logic, and fallback behaviors.
- Add end-to-end smoke flow: load project -> add context -> generate -> review.
- Add a release checklist with demo mode and production mode toggles.

## Suggested Execution Order (After Demo)

1. Security/config cleanup.
2. Data provider abstraction and NewPar API integration.
3. Backend schema hardening.
4. Frontend tab ordering/fidelity enhancements.
5. Tests and release checklist.
