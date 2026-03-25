# Requirements: Open-LLM-VTuber Delivery Baseline

**Defined:** 2026-03-25
**Core Value:** Users can hold low-friction, real-time voice conversations with a configurable AI companion that feels responsive and stable on their own hardware.

## v1 Requirements

### Planning Baseline

- [x] **PLAN-01**: Team can read a single project baseline document that captures current value, constraints, and decisions.
- [x] **PLAN-02**: Team can trace each v1 requirement to exactly one roadmap phase.
- [x] **PLAN-03**: Team can execute phase workflows with plans, summaries, and verification artifacts stored under `.planning/phases/`.

### Backend Runtime

- [x] **BACK-01**: Service startup path is documented and validated for local execution.
- [x] **BACK-02**: Configuration loading and upgrade path are documented with known failure points.
- [x] **BACK-03**: Core runtime modules have explicit stabilization tasks tracked in executable plans.

### Conversation Pipeline

- [ ] **PIPE-01**: Voice pipeline boundaries (ASR, LLM, TTS) are documented with integration risk notes.
- [ ] **PIPE-02**: Phase plans exist for interruption handling and streaming reliability improvements.
- [ ] **PIPE-03**: Verification criteria exist for end-to-end conversation loop behavior.

### UX and Release Readiness

- [ ] **UXRL-01**: Frontend/desktop UX hardening scope is defined as a dedicated phase.
- [ ] **UXRL-02**: Release-readiness checks (docs, packaging, regression checks) are represented in roadmap phases.
- [ ] **UXRL-03**: Each release-facing requirement has a measurable success criterion.

## v2 Requirements

### Deferred Enhancements

- **MEM-01**: Reintroduce and redesign long-term memory architecture.
- **AUTO-01**: Add richer proactive behavior orchestration beyond baseline reliability goals.

## Out of Scope

| Feature | Reason |
|---------|--------|
| New persona systems unrelated to reliability | Not required to establish delivery baseline |
| Major UI redesign in this cycle | Defer until architecture and pipeline phases are complete |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PLAN-01 | Phase 1 | Complete |
| PLAN-02 | Phase 1 | Complete |
| PLAN-03 | Phase 1 | Complete |
| BACK-01 | Phase 2 | Complete |
| BACK-02 | Phase 2 | Complete |
| BACK-03 | Phase 2 | Complete |
| PIPE-01 | Phase 3 | Pending |
| PIPE-02 | Phase 3 | Pending |
| PIPE-03 | Phase 3 | Pending |
| UXRL-01 | Phase 4 | Pending |
| UXRL-02 | Phase 4 | Pending |
| UXRL-03 | Phase 4 | Pending |

**Coverage:**
- v1 requirements: 12 total
- Mapped to phases: 12
- Unmapped: 0

---
*Requirements defined: 2026-03-25*
*Last updated: 2026-03-25 after Phase 2 completion*
