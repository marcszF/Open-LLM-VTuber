# Phase 2: Backend Runtime Reliability - Research

**Researched:** 2026-03-25
**Domain:** Backend startup/config/service-context reliability hardening
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Build backend reliability around a modular companion architecture (Vision, Web Research, Action, Memory, Decision, Voice as separate components).
- Keep components isolated behind explicit interfaces so failures in one module do not crash the whole runtime.
- Preserve compatibility with existing Open-LLM-VTuber agent/service architecture.
- Ollama is the required primary backend for the companion decision layer.
- Backend must support structured JSON action outputs from the decision system.
- Runtime must include health checks and clear degraded-mode behavior when provider modules fail.
- Computer action capabilities must be safety-first by default (whitelist-based, explicit confirmation for sensitive actions).
- Backend should prevent uncontrolled execution paths and require policy checks before tool actions.
- Unsafe or untrusted actions must fail closed (deny by default).
- Near real-time behavior is required; avoid heavy per-loop computation and blocking operations.
- Use bounded/background processing for continuous tasks (screen awareness and web operations).
- Add caching and request limits to avoid repeated heavy operations and excessive web requests.
- Response pipeline must support Brazilian Portuguese defaults end-to-end.
- TTS path must support high-quality pt-BR voices with speed/pitch controls exposed through configuration.
- Keep voice response generation naturalness-focused while preserving low-latency runtime behavior.

### Claude's Discretion
- Exact subsystem naming and internal file/module split.
- Internal policy representation for action whitelist and safety levels.
- Choice of startup validation order and reliability checks, as long as fail-safe behavior is maintained.

### Deferred Ideas (OUT OF SCOPE)
- Full vision pipeline implementation (continuous capture + OCR/game-context extraction).
- Full advanced web research execution engine and ranking pipeline.
- Full computer-control action executor implementation for mouse/keyboard operations.
- Full long-term vector memory system with semantic recall runtime.
- Full decision-agent behavior loop for dynamic action selection across tools.
- Full personality/tone adaptation layer and broad companion behavior tuning.
- Full game-assistance workflow implementation and optimization.
</user_constraints>

## Summary

The current backend already has clear initialization seams (`run_server.py`, `WebSocketServer.initialize`, `ServiceContext.load_from_config`) that can be hardened without architecture disruption. Phase 2 should prioritize deterministic startup behavior, explicit degraded-mode reporting, and policy-controlled action/tool execution paths.

Config drift is a primary reliability risk: runtime config read/validation (`config_manager/utils.py`), template sync (`upgrade_codes/config_sync.py`), and version upgrades can diverge operationally. Hardening should establish structured preflight checks and clearer failure classes before server bootstrap.

Service context initialization is broad and asynchronous, with optional MCP components and provider-specific factories. This area is the right place to introduce health-state reporting and component isolation guarantees for future companion modules.

**Primary recommendation:** Deliver Phase 2 in two execution plans: (1) startup/config preflight hardening and reproducibility checks, (2) service-context health/safety policy integration with explicit verification scripts.

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| FastAPI + Uvicorn | repo declared | server runtime | Existing serving and websocket transport path |
| Pydantic config models | repo internal config manager | typed config validation | Existing configuration contract layer |
| Loguru | repo declared | diagnostics and operational logs | Existing startup/runtime logging baseline |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| ruamel.yaml + yaml/chardet | repo declared | config sync and parsing | Template/user-config consistency and migration checks |
| MCP optional package | optional | tool integrations | Enabled only when configured and available |
| Ollama provider in agent config | existing option | local LLM backend target | Required backend choice for this initiative |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Broad refactor now | Incremental reliability hardening in existing startup/service_context seams | Lower execution risk and preserves compatibility |

## Architecture Patterns

### Recommended reliability layering for Phase 2
1. **Preflight layer** before `server.initialize()`:
   - Config/schema/version checks
   - dependency capability checks
   - startup policy and action-policy readiness checks
2. **Runtime health layer** in `ServiceContext`:
   - component init status map
   - degraded vs ready state
   - explicit reasons and guidance in logs/status payloads
3. **Safety policy layer** for action/tool invocation:
   - whitelist enforcement
   - explicit confirmation gates
   - deny-by-default behavior

### Pattern 1: Fail-safe bootstrap
**What:** classify startup checks as critical vs optional; fail critical, degrade optional.
**When to use:** startup path in `run_server.py` and service initialization.

### Pattern 2: Policy-gated tool/action execution
**What:** validate action intent against policy before execution.
**When to use:** agent/tool execution integration points.

### Anti-Patterns to Avoid
- Hard-failing startup for every optional module.
- Silent fallback behavior without structured health signals.
- Action execution without centralized policy checks.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Free-form action decisions | ad-hoc string parsing | structured JSON action schema + validator | safer orchestration and lower ambiguity |
| Per-feature safety checks | scattered if-statements | shared action policy guard module | consistent deny-by-default enforcement |
| Startup diagnostics spread across files | duplicated logging paths | centralized preflight report object | reproducible operator debugging |

## Common Pitfalls

### Pitfall 1: Config sync success but runtime incompatibility
**What goes wrong:** config merge passes, but runtime init still fails due semantic/provider mismatch.
**Why it happens:** key-level sync does not guarantee behavioral compatibility.
**How to avoid:** add semantic preflight checks for critical provider combinations and required fields.
**Warning signs:** startup errors after successful sync/merge logs.

### Pitfall 2: Optional integration instability hidden from operators
**What goes wrong:** modules silently degrade and users only notice missing behavior later.
**Why it happens:** warnings exist but no consolidated health status surface.
**How to avoid:** produce explicit component health summary at startup and expose via runtime status endpoint.
**Warning signs:** repeated warnings in logs with unclear operational impact.

### Pitfall 3: Action safety bypass through direct tool calls
**What goes wrong:** unsafe operations execute without policy confirmation.
**Why it happens:** no single enforcement gate.
**How to avoid:** mandatory centralized action policy check in the execution path.
**Warning signs:** tool calls executed from multiple pathways with inconsistent checks.

## Code Examples

### Existing startup sequence anchor
```python
config: Config = validate_config(read_yaml("conf.yaml"))
server = WebSocketServer(config=config)
await server.initialize()
```

### Existing optional MCP degradation signal
```python
if use_mcpp and not is_mcp_available():
    logger.warning("...Starting without MCP tools...")
```

## Open Questions

1. **Runtime status surface transport**
   - What we know: startup logs already exist.
   - What's unclear: best path for structured health exposure (log-only vs route payload).
   - Recommendation: add both startup summary log and lightweight status payload.

2. **Action confirmation UX coupling**
   - What we know: policy must enforce explicit confirmation for sensitive actions.
   - What's unclear: where confirmation loop is mediated in current websocket flow.
   - Recommendation: implement backend policy hook first; bind UI/interaction flow in later phase.

## Sources

### Primary (HIGH confidence)
- `run_server.py`
- `src/open_llm_vtuber/server.py`
- `src/open_llm_vtuber/service_context.py`
- `src/open_llm_vtuber/config_manager/utils.py`
- `upgrade_codes/config_sync.py`
- `src/open_llm_vtuber/config_manager/agent.py`
- `src/open_llm_vtuber/agent/agents/basic_memory_agent.py`

### Secondary (MEDIUM confidence)
- `.planning/codebase/ARCHITECTURE.md`
- `.planning/codebase/CONCERNS.md`

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Startup/config hardening path: HIGH
- Service-context reliability path: HIGH
- Action-policy integration path: MEDIUM (exact execution hook placement to be finalized in execution)

**Research date:** 2026-03-25
**Valid until:** 2026-04-24
