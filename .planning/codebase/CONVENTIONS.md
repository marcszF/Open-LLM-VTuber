# Coding Conventions

**Analysis Date:** 2026-03-25

## Naming Patterns

**Files:**
- Backend modules use `snake_case.py`
- Directories under `src/open_llm_vtuber/` are lowercase subsystem names
- Planning artifacts use `NN-XX-PLAN.md`, `NN-XX-SUMMARY.md`, `NN-VERIFICATION.md`

**Functions:**
- Python function/method names are generally `snake_case`
- Handler and initializer names use verb-led forms (`init_*`, `load_*`, `run`, `parse_*`)

**Variables:**
- `snake_case` for local variables and instance fields
- Constants often use `UPPER_SNAKE_CASE` where applicable

**Types/Classes:**
- Classes use `PascalCase` (`WebSocketServer`, `ServiceContext`)
- Interface-like abstractions also use `PascalCase` names with explicit role suffixes (`ASRInterface`, `TTSInterface`)

## Code Style

**Formatting/Linting:**
- Ruff is the active style and lint gate (`.pre-commit-config.yaml`)
- `ruff` and `ruff-format` hooks are expected in contributor workflows
- Python typing is used in key service modules; consistency should be maintained in new code

**General style:**
- Prefer explicit method responsibilities and small initializer functions
- Keep log lines informative and contextual in runtime-critical paths

## Import Organization

Observed patterns in backend modules:
1. Standard library imports
2. Third-party imports
3. Internal package imports

Additional notes:
- Avoid circular imports in subsystem boundaries
- Keep factory/interface imports local to their owning subsystem when possible

## Error Handling

**Patterns:**
- Fail fast on critical startup failures (`run_server.py` exits on context init failure)
- Log exceptions with context (`logger.error`, optional `exc_info=True` patterns)
- Use warnings for optional/degraded paths instead of hard failures when possible (for example optional MCP dependency availability)

## Logging

**Framework:**
- `loguru` is standard in runtime modules

**Patterns:**
- Startup paths include informative status logs
- Errors include context and should be actionable
- Runtime warnings are used for non-fatal degradation

## Comments and Docstrings

**When to comment:**
- Clarify why a non-obvious operational decision exists (for example CORS/static behavior)
- Document integration caveats and resource lifecycle expectations

**Docstrings:**
- Common in top-level classes and key methods
- Preserve docstrings on public/runtime entry abstractions

## Function and Module Design

**Function design:**
- Keep config parsing, initialization, and runtime execution concerns separated
- Prefer explicit helper methods (`init_*`, `_init_*`) over deeply nested flows

**Module design:**
- Subsystem directories map to runtime concerns (`asr`, `tts`, `agent`, `vad`, `mcpp`)
- Factories and interfaces should remain the integration boundary for provider-specific implementations

## Execution Guardrails for Future Phases

- Keep planning artifacts in `.planning/` synchronized with implemented changes.
- Prefer incremental edits with verification hooks over broad speculative rewrites.
- Avoid modifying frontend submodule structure without explicit submodule workflow awareness.

---

*Convention analysis: 2026-03-25*
*Update when patterns change*
