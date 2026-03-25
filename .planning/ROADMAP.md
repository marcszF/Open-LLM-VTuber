# Roadmap: Open-LLM-VTuber Delivery Baseline

## Overview

This roadmap prioritizes execution reliability for the current Open-LLM-VTuber codebase. It starts by establishing planning and architecture visibility, then moves through backend/runtime stabilization, conversation pipeline hardening, and frontend/release readiness.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Planning Baseline and Codebase Mapping** - Establish planning artifacts and baseline architecture/risk visibility. (completed 2026-03-25)
- [x] **Phase 2: Backend Runtime Reliability** - Stabilize startup/config/runtime concerns in core backend services. (completed 2026-03-25)
- [x] **Phase 3: Conversation and Voice Pipeline Hardening** - Improve ASR/LLM/TTS pipeline reliability and verification. (completed 2026-03-25)
- [ ] **Phase 4: UX and Release Readiness** - Harden frontend/desktop experience and release-facing quality checks. (awaiting human verification)

## Phase Details

### Phase 1: Planning Baseline and Codebase Mapping
**Goal**: Create reliable planning and architecture baseline artifacts that future phases can execute against.
**Depends on**: Nothing (first phase)
**Requirements**: PLAN-01, PLAN-02, PLAN-03
**Success Criteria** (what must be TRUE):
  1. `.planning/` contains complete baseline docs (`PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md`) aligned to current project reality.
  2. A codebase map exists under `.planning/codebase/` with architecture, stack, conventions, and current concerns.
  3. Phase 1 has executable plans with completion summaries and verification artifact(s).
**Plans**: 2 plans

Plans:
- [x] 01-01-PLAN.md: Build stack, structure, and architecture baseline docs.
- [x] 01-02-PLAN.md: Build conventions, integrations, testing, and concerns baseline docs.

### Phase 2: Backend Runtime Reliability
**Goal**: Reduce backend runtime instability by hardening startup, configuration, and service-context boundaries.
**Depends on**: Phase 1
**Requirements**: BACK-01, BACK-02, BACK-03
**Success Criteria** (what must be TRUE):
  1. Local backend startup path is documented and reproducible.
  2. Configuration and upgrade flows have explicit failure-mode handling guidance.
  3. Runtime stabilization tasks are implemented and verified through phase plans.
**Plans**: 2 plans

Plans:
- [x] 02-01-PLAN.md: Implement startup preflight and config drift diagnostics.
- [x] 02-02-PLAN.md: Add service health visibility and action safety policy gating.

### Phase 3: Conversation and Voice Pipeline Hardening
**Goal**: Improve conversation loop resilience across ASR, LLM, and TTS interactions.
**Depends on**: Phase 2
**Requirements**: PIPE-01, PIPE-02, PIPE-03
**Success Criteria** (what must be TRUE):
  1. Pipeline boundaries and critical integrations are documented with known risks.
  2. Phase plans implement interruption and streaming reliability improvements.
  3. Verification confirms expected behavior for end-to-end voice interaction paths.
**Plans**: 2 plans

Plans:
- [x] 03-01-PLAN.md: Define PT-BR companion profile contracts, prompts, and non-destructive config wiring.
- [x] 03-02-PLAN.md: Implement conversation/voice reliability hardening and verification coverage.

### Phase 4: UX and Release Readiness
**Goal**: Ensure user-facing surfaces and release process are stable and reviewable.
**Depends on**: Phase 3
**Requirements**: UXRL-01, UXRL-02, UXRL-03
**Success Criteria** (what must be TRUE):
  1. Frontend and desktop hardening scope is implemented through phase plans.
  2. Release-readiness checks are captured and executed.
  3. User-facing success criteria are explicitly verified before completion.
**Plans**: 2 plans

Plans:
- [x] 04-01-PLAN.md: Harden web-tool UX with readiness visibility and backend readiness route.
- [x] 04-02-PLAN.md: Add release-readiness automation script, checklist, and regression matrix.

## Progress

**Execution Order:**
Phases execute in numeric order: 2 -> 2.1 -> 2.2 -> 3 -> 3.1 -> 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Planning Baseline and Codebase Mapping | 2/2 | Complete | 2026-03-25 |
| 2. Backend Runtime Reliability | 2/2 | Complete | 2026-03-25 |
| 3. Conversation and Voice Pipeline Hardening | 2/2 | Complete | 2026-03-25 |
| 4. UX and Release Readiness | 2/2 | Awaiting verification | - |
