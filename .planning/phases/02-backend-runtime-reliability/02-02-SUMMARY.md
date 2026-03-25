---
phase: 02-backend-runtime-reliability
plan: 02
subsystem: api
tags: [health, service-context, action-policy, safety, ollama, pt-br, tts]
requires:
  - phase: 02-01
    provides: "Preflight/config diagnostic baseline for runtime stability"
provides:
  - "ServiceContext runtime health model with component-level status and degraded reasons"
  - "Health API route exposing runtime status payload"
  - "Central action policy module with whitelist/confirmation/deny-by-default behavior"
  - "Policy enforcement in agent tool-call flow and MCP tool executor"
  - "Edge TTS rate/pitch config path for pt-BR voice tuning"
affects: [phase-03-conversation-and-voice-pipeline-hardening, phase-04-ux-and-release-readiness]
tech-stack:
  added: []
  patterns:
    - "Component health map as control-plane state for runtime observability"
    - "Centralized safety gate applied before any tool execution path"
key-files:
  created:
    - src/open_llm_vtuber/agent/action_policy.py
  modified:
    - src/open_llm_vtuber/service_context.py
    - src/open_llm_vtuber/routes.py
    - src/open_llm_vtuber/agent/agents/basic_memory_agent.py
    - src/open_llm_vtuber/mcpp/tool_executor.py
    - src/open_llm_vtuber/agent/agent_factory.py
    - src/open_llm_vtuber/config_manager/tts.py
    - src/open_llm_vtuber/tts/tts_factory.py
    - src/open_llm_vtuber/tts/edge_tts.py
    - config_templates/conf.default.yaml
    - config_templates/conf.ZH.default.yaml
key-decisions:
  - "Model action safety as a reusable policy object consumed by both agent and executor paths."
  - "Represent optional modules as degraded/disabled runtime states rather than hidden warnings."
  - "Keep deny-by-default behavior while allowing server/tool whitelist extension via config/env."
patterns-established:
  - "Tool calls are filtered by policy before execution and return structured blocked statuses."
  - "Structured JSON action payloads are policy-evaluated before conversion to tool calls."
duration: 62min
completed: 2026-03-25
---

# Phase 2 Plan 02: Runtime Health and Action Safety Summary

**Added runtime control-plane visibility and centralized action safety gates so backend assistant actions cannot bypass whitelist/confirmation policy.**

## Performance

- **Duration:** 62 min
- **Started:** 2026-03-25T14:09:00Z
- **Completed:** 2026-03-25T15:11:00Z
- **Tasks:** 3
- **Files modified:** 11

## Accomplishments

- Extended `ServiceContext` to maintain component-level health states and a runtime `ready/degraded/failed` status model.
- Added `/health` API route exposing runtime health payload for operator diagnostics.
- Implemented centralized `ActionPolicy` and integrated it into both `BasicMemoryAgent` and `ToolExecutor`.
- Added pre-execution policy gates for prompt JSON tool calls and native tool calls with blocked status propagation.
- Added Edge TTS `rate` and `pitch` configuration path (schema + factory + runtime engine wiring) for pt-BR voice control.

## Task Commits

Tasks were executed, but git commits were skipped because git identity is not configured in this repository (`user.name` / `user.email` missing).

1. **Task 1: Add service health and degraded-mode runtime status** - no commit (identity blocked)
2. **Task 2: Implement centralized action safety policy** - no commit (identity blocked)
3. **Task 3: Align runtime defaults for Ollama and pt-BR voice behavior** - no commit (identity blocked)

## Files Created/Modified

- `src/open_llm_vtuber/agent/action_policy.py` - New central safety policy and structured policy decision model.
- `src/open_llm_vtuber/service_context.py` - Runtime health map/state lifecycle + action policy wiring.
- `src/open_llm_vtuber/routes.py` - Added `GET /health` runtime status endpoint.
- `src/open_llm_vtuber/agent/agents/basic_memory_agent.py` - Structured action JSON handling and pre-execution policy filtering.
- `src/open_llm_vtuber/mcpp/tool_executor.py` - Mandatory policy enforcement before MCP tool execution.
- `src/open_llm_vtuber/agent/agent_factory.py` - Action policy dependency injection into basic memory agent.
- `src/open_llm_vtuber/config_manager/tts.py` - Edge TTS config now supports `rate` and `pitch`.
- `src/open_llm_vtuber/tts/tts_factory.py` - Edge TTS factory now passes `rate` and `pitch`.
- `src/open_llm_vtuber/tts/edge_tts.py` - Edge TTS backend now applies `rate` and `pitch` at synthesis call.
- `config_templates/conf.default.yaml`, `config_templates/conf.ZH.default.yaml` - Template support for edge_tts rate/pitch keys.

## Decisions Made

- Policy enforcement is done in both agent and executor paths to prevent bypass by caller mode differences.
- Runtime health state is computed from component outcomes and kept queryable for operations.
- Kept policy extensibility through environment variables and MCP server whitelist inputs.

## Deviations from Plan

None - plan goals were implemented. Additional supporting changes were made in TTS config/factory files to complete pt-BR speed/pitch wiring.

## Issues Encountered

- Runtime config validation command requiring project dependencies could not run in this environment due missing `pydantic`.

## User Setup Required

None.

## Next Phase Readiness

- Runtime now exposes health state and safe action gates, enabling conversation/voice hardening in phase 3 with better observability and control.

## Self-Check: PASSED

- `python -m py_compile src/open_llm_vtuber/service_context.py src/open_llm_vtuber/routes.py src/open_llm_vtuber/agent/action_policy.py src/open_llm_vtuber/agent/agents/basic_memory_agent.py src/open_llm_vtuber/mcpp/tool_executor.py`
- `python -m py_compile src/open_llm_vtuber/config_manager/tts.py src/open_llm_vtuber/tts/tts_factory.py src/open_llm_vtuber/tts/edge_tts.py src/open_llm_vtuber/agent/agent_factory.py`

---
*Phase: 02-backend-runtime-reliability*
*Completed: 2026-03-25*
