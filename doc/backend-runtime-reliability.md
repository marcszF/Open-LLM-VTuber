# Backend Runtime Reliability Guide

This document defines the startup checklist and failure triage flow for backend runtime stability.

## 1. Startup Checklist (Operator Runbook)

1. Validate Python environment and dependencies.
   - `uv sync` (or equivalent environment install)
2. Validate config and startup prerequisites through preflight.
   - `uv run run_server.py --verbose`
   - Startup now runs `startup_preflight` before server initialization.
3. Confirm config drift handling.
   - `upgrade_manager.sync_user_config()` is executed automatically during startup.
   - Check logs for `CONFIG_*` and `CONFIG_SYNC_*` diagnostic codes.
4. Confirm runtime health route after startup.
   - `GET /health`
   - Validate `runtime_status`, `degraded_reasons`, and `components`.

## 2. Startup Stages

1. Logger initialization.
2. Frontend submodule check.
3. Config sync and backup (`conf.yaml` + `conf.yaml.backup`).
4. Preflight checks (`src/open_llm_vtuber/utils/startup_preflight.py`):
   - writable runtime paths (`logs`, `cache`)
   - required files (`pyproject.toml`)
   - config parse + schema validation
   - Ollama-first advisory check
   - MCP dependency advisory check
   - pt-BR TTS advisory checks
5. Service context initialization and component health registration.
6. API startup and runtime route serving.

## 3. Failure Triage

### A. Preflight Critical Failure
- Symptom: server exits before `uvicorn.run`.
- Action:
  1. Find `[PREFLIGHT_*]` and `[CONFIG_*]` entries in logs.
  2. Apply remediation text from logs.
  3. Re-run startup.

### B. Config Drift / Merge Failure
- Symptom: warnings or errors with `CONFIG_SYNC_*`.
- Action:
  1. Compare `conf.yaml` with `config_templates/conf.default.yaml` (or language-specific template).
  2. Resolve YAML syntax/type mismatches.
  3. Re-run startup to regenerate backup and merge.

### C. Degraded Runtime Components
- Symptom: `/health` reports `runtime_status = degraded`.
- Action:
  1. Inspect `degraded_reasons`.
  2. Check component status map for `mcp`, `asr`, `tts`, `translate`, `live2d`.
  3. Fix optional dependency or provider availability.
  4. Restart server and verify health route returns `ready`.

### D. Action/Tool Execution Blocked
- Symptom: tool call status shows blocked/error before execution.
- Action:
  1. Review action policy output in logs (`ACTION_POLICY_*`).
  2. Confirm tool belongs to allowed server/tool whitelist.
  3. Provide explicit confirmation flags for high-risk actions when required.

## 4. Reliability Signals to Monitor

- Preflight summary counts: critical vs warning.
- Config diagnostic codes:
  - `CONFIG_FILE_*`, `CONFIG_YAML_*`, `CONFIG_VALIDATION_*`
  - `CONFIG_SYNC_*`
- Runtime health payload:
  - `runtime_status`
  - `component_count`
  - `degraded_reasons`

