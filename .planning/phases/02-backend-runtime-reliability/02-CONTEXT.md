# Phase 2: Backend Runtime Reliability - Context

**Gathered:** 2026-03-25
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase hardens backend runtime reliability in Open-LLM-VTuber: startup flow, configuration consistency, service initialization, and safe operational defaults. It does not implement the full assistant feature set end-to-end; it prepares the backend foundation required for those capabilities.

</domain>

<decisions>
## Implementation Decisions

### Runtime foundation for the assistant system
- Build backend reliability around a modular companion architecture (Vision, Web Research, Action, Memory, Decision, Voice as separate components).
- Keep components isolated behind explicit interfaces so failures in one module do not crash the whole runtime.
- Preserve compatibility with existing Open-LLM-VTuber agent/service architecture.

### LLM and orchestration constraints
- Ollama is the required primary backend for the companion decision layer.
- Backend must support structured JSON action outputs from the decision system.
- Runtime must include health checks and clear degraded-mode behavior when provider modules fail.

### Safety and control defaults
- Computer action capabilities must be safety-first by default (whitelist-based, explicit confirmation for sensitive actions).
- Backend should prevent uncontrolled execution paths and require policy checks before tool actions.
- Unsafe or untrusted actions must fail closed (deny by default).

### Performance and realtime constraints
- Near real-time behavior is required; avoid heavy per-loop computation and blocking operations.
- Use bounded/background processing for continuous tasks (screen awareness and web operations).
- Add caching and request limits to avoid repeated heavy operations and excessive web requests.

### Voice behavior requirements (backend-relevant)
- Response pipeline must support Brazilian Portuguese defaults end-to-end.
- TTS path must support high-quality pt-BR voices with speed/pitch controls exposed through configuration.
- Keep voice response generation naturalness-focused while preserving low-latency runtime behavior.

### Claude's Discretion
- Exact subsystem naming and internal file/module split.
- Internal policy representation for action whitelist and safety levels.
- Choice of startup validation order and reliability checks, as long as fail-safe behavior is maintained.

</decisions>

<specifics>
## Specific Ideas

- The target assistant style is Jarvis-like: proactive, context-aware, and task-capable.
- Continuous screen awareness should be optimized for relevance extraction, not raw frame forwarding.
- Web research should prioritize structured summaries from high-value sources (guides/tutorials).
- Memory should separate short-term context from long-term semantic retrieval.

</specifics>

<deferred>
## Deferred Ideas

These are important but exceed Phase 2 boundary and should be planned in later phases:

- Full vision pipeline implementation (continuous capture + OCR/game-context extraction).
- Full advanced web research execution engine and ranking pipeline.
- Full computer-control action executor implementation for mouse/keyboard operations.
- Full long-term vector memory system with semantic recall runtime.
- Full decision-agent behavior loop for dynamic action selection across tools.
- Full personality/tone adaptation layer and broad companion behavior tuning.
- Full game-assistance workflow implementation and optimization.

</deferred>

---

*Phase: 02-backend-runtime-reliability*
*Context gathered: 2026-03-25*
