# Phase 1: Planning Baseline and Codebase Mapping - Research

**Researched:** 2026-03-25
**Domain:** Repository baseline mapping and execution-planning architecture
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Include backend, frontend, scripts, and upgrade paths in the codebase map.
- Prioritize architecture boundaries, data/control flow, and operational hotspots over exhaustive file-by-file commentary.
- Keep outputs under `.planning/codebase/` so later phases can reference them directly in plans.
- Explicitly call out configuration drift and migration risk across `conf.yaml`, `config_templates`, and upgrade scripts.
- Identify integration hotspots where LLM/ASR/TTS provider abstractions can fail due interface mismatch.
- Track operational risks around runtime startup, state continuity, and long-running voice sessions.
- Use concise sections with direct file path references and actionable notes.
- Prefer checklists and clearly labeled concerns for downstream planner/executor consumption.
- Keep baseline docs updateable in later phases rather than treating them as one-time static artifacts.

### Claude's Discretion
- Exact section naming inside each codebase map document.
- Level of detail per subsystem, as long as core boundaries and risks are clear.
- Final ordering of generated baseline artifacts.

### Deferred Ideas (OUT OF SCOPE)
- Full architectural redesign for v2 rewrite.
- New provider/plugin architecture implementation.
- Broad UI/UX overhaul beyond baseline readiness framing.
</user_constraints>

## Summary

Phase 1 should produce a durable project map rather than implementation changes. The current repository already exposes clear subsystem boundaries (`src/open_llm_vtuber/*`, `frontend/`, `upgrade_codes/`, `config_templates/`) and a stable startup entrypoint (`run_server.py`) that can anchor architecture documentation. This is enough to produce actionable baseline artifacts without adding runtime risk.

The highest-value deliverable in this phase is not breadth but traceability: mapping where key concerns live (startup path, config sync, provider integrations, state/session continuity) and where reliability work should concentrate in subsequent phases. This enables targeted plans in Phases 2-4.

**Primary recommendation:** Produce the full `.planning/codebase/` baseline set now and bind it to verification criteria in Phase 1 plan artifacts.

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.10-3.12 | Runtime for backend and orchestration | Declared in `pyproject.toml`, governs compatibility envelope |
| FastAPI + Uvicorn | 0.115.8+ / 0.33.0+ | WebSocket/API server runtime | Existing production path uses these in `run_server.py` |
| Loguru | 0.7.2+ | Structured logging | Already used for startup/runtime observability |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Anthropic/OpenAI/Groq/etc. SDKs | Mixed in `pyproject.toml` | Provider adapters | For provider-specific integration boundaries |
| sherpa-onnx / whisper variants / TTS backends | Mixed | Voice I/O pipeline modules | For ASR/TTS feature and reliability analysis |
| Tomli / YAML tooling | Current repo deps | Config parsing and upgrade flows | For config consistency and migration work |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Immediate stack changes | Keep current stack and map hotspots first | Lower risk; supports phased stabilization |

**Installation:**
```bash
uv sync
```

## Architecture Patterns

### Recommended Project Structure
```text
src/open_llm_vtuber/
|- server.py and service context wiring
|- agent, asr, tts, vad, translate modules
|- config_manager and integration boundaries
frontend/
|- web UI assets and submodule contents
upgrade_codes/
|- config/version migration logic
```

### Pattern 1: Entry-point orchestrator + modular subsystems
**What:** `run_server.py` performs environment setup, config loading/validation, context initialization, and server startup while subsystem implementations live in dedicated modules.
**When to use:** For documenting control flow and pinpointing phase-2 reliability tasks.

### Pattern 2: Config-driven provider composition
**What:** Runtime behavior is composed from YAML config and provider implementations across LLM/ASR/TTS modules.
**When to use:** For identifying drift risk and integration mismatches.

### Anti-Patterns to Avoid
- Treating planning docs as one-shot outputs that are not updated during execution phases.
- Mixing implementation changes with baseline mapping tasks in this phase.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Architecture baseline capture | Ad-hoc scratch notes per session | Structured `.planning/codebase/*.md` artifacts | Keeps phase context reusable and parseable |
| Phase traceability | Manual memory of requirement mapping | `REQUIREMENTS.md` traceability table + roadmap links | Prevents scope drift and orphaned requirements |

**Key insight:** Consistent artifact structure is more valuable in Phase 1 than deep technical novelty.

## Common Pitfalls

### Pitfall 1: Config drift blindness
**What goes wrong:** Runtime behavior and config templates diverge across `conf.yaml`, template defaults, and upgrade scripts.
**Why it happens:** Changes are made in one layer without synchronized documentation.
**How to avoid:** Explicitly document config ownership and drift risks in concerns docs.
**Warning signs:** Frequent upgrade sync edits and localized fixes across template/version scripts.

### Pitfall 2: Hidden integration coupling
**What goes wrong:** Provider modules appear modular but have implicit assumptions on data shape or lifecycle.
**Why it happens:** Interfaces evolve without a central contract map.
**How to avoid:** Capture integration boundaries and known hotspots in architecture docs.
**Warning signs:** Repeated fixes in `service_context` and module bridge code.

### Pitfall 3: Planning artifacts not tied to execution
**What goes wrong:** Documentation exists but no plan/verification path enforces usage.
**Why it happens:** Missing must-haves and verification criteria in plans.
**How to avoid:** Build phase plans that explicitly create and verify baseline docs.
**Warning signs:** Plans list vague goals without artifact-level checks.

## Code Examples

### Startup orchestration boundary
```python
# run_server.py (existing path)
config: Config = validate_config(read_yaml("conf.yaml"))
server = WebSocketServer(config=config)
asyncio.run(server.initialize())
uvicorn.run(app=server.app, host=server_config.host, port=server_config.port)
```

### Module boundary discovery anchor
```text
src/open_llm_vtuber/
|- agent/
|- asr/
|- tts/
|- config_manager/
|- service_context.py
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Ad-hoc context in chat history | Structured `.planning/` workflow artifacts | Current GSD baseline | Enables phase-wise execution and verification continuity |

## Open Questions

1. **Frontend submodule boundary depth**
   - What we know: frontend exists as a submodule-backed area.
   - What's unclear: exact ownership boundaries for upcoming UX hardening work.
   - Recommendation: document at high level in phase 1, detail in phase 4 planning.

2. **Provider interface contract granularity**
   - What we know: many providers are supported across ASR/LLM/TTS.
   - What's unclear: whether all adapters share normalized contracts.
   - Recommendation: capture hotspots now; deeper contract audit in phase 3.

## Sources

### Primary (HIGH confidence)
- `README.md` (project scope/features/runtime modes)
- `pyproject.toml` (runtime/dependency constraints)
- `run_server.py` (startup orchestration and runtime entrypoint)
- `src/open_llm_vtuber/` directory structure (subsystem boundaries)

### Secondary (MEDIUM confidence)
- Existing repository layout and current local working tree signals

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - directly sourced from repository files
- Architecture: MEDIUM - inferred from structure and entrypoint code
- Pitfalls: MEDIUM - inferred from code layout and active-change signals

**Research date:** 2026-03-25
**Valid until:** 2026-04-24
