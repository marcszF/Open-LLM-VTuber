# Phase 1: Planning Baseline and Codebase Mapping - Context

**Gathered:** 2026-03-25
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 1 delivers execution-ready planning and architecture baseline artifacts for the existing Open-LLM-VTuber repository. It covers planning docs and codebase mapping only; it does not include net-new product functionality or deep runtime refactors.

</domain>

<decisions>
## Implementation Decisions

### Mapping Scope
- Include backend, frontend, scripts, and upgrade paths in the codebase map.
- Prioritize architecture boundaries, data/control flow, and operational hotspots over exhaustive file-by-file commentary.
- Keep outputs under `.planning/codebase/` so later phases can reference them directly in plans.

### Risk Framing
- Explicitly call out configuration drift and migration risk across `conf.yaml`, `config_templates`, and upgrade scripts.
- Identify integration hotspots where LLM/ASR/TTS provider abstractions can fail due interface mismatch.
- Track operational risks around runtime startup, state continuity, and long-running voice sessions.

### Documentation Style
- Use concise sections with direct file path references and actionable notes.
- Prefer checklists and clearly labeled concerns for downstream planner/executor consumption.
- Keep baseline docs updateable in later phases rather than treating them as one-time static artifacts.

### Claude's Discretion
- Exact section naming inside each codebase map document.
- Level of detail per subsystem, as long as core boundaries and risks are clear.
- Final ordering of generated baseline artifacts.

</decisions>

<specifics>
## Specific Ideas

- Keep phase artifacts aligned with existing GSD templates to reduce downstream parsing issues.
- Build documents that can be consumed both by humans and by plan-generation prompts.
- Use minimal ceremony: clarity and execution readiness over narrative depth.

</specifics>

<deferred>
## Deferred Ideas

- Full architectural redesign for v2 rewrite.
- New provider/plugin architecture implementation.
- Broad UI/UX overhaul beyond baseline readiness framing.

</deferred>

---

*Phase: 01-planning-baseline-and-codebase-mapping*
*Context gathered: 2026-03-25*
