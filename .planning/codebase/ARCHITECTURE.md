# Architecture

**Analysis Date:** 2026-03-25

## Pattern Overview

**Overall:** Modular monolith backend with WebSocket-centric interaction flow and static frontend serving.

**Key Characteristics:**
- Single-process server startup orchestrated from `run_server.py`
- Config-driven factory initialization for ASR/TTS/VAD/Agent subsystems
- Shared `ServiceContext` abstraction for session and integration lifecycle
- Static asset hosting and WebSocket transport exposed by FastAPI app

## Layers

**Entry and Boot Layer:**
- Purpose: initialize environment, logging, config sync, and server launch
- Contains: `run_server.py`, upgrade manager interactions, config validation
- Depends on: config manager, server assembly layer
- Used by: operator command (`uv run run_server.py`)

**Server Assembly Layer:**
- Purpose: build FastAPI app, wire routes/middleware/static mounts
- Contains: `src/open_llm_vtuber/server.py`, route initializers
- Depends on: service context layer, config data
- Used by: boot layer

**Service Context and Integration Layer:**
- Purpose: initialize and hold runtime engines (agent/asr/tts/vad/translate/mcp)
- Contains: `src/open_llm_vtuber/service_context.py`, factory modules
- Depends on: subsystem modules and provider adapters
- Used by: routes and session handlers

**Subsystem Implementation Layer:**
- Purpose: provider-specific behavior and reusable abstractions
- Contains: `src/open_llm_vtuber/{agent,asr,tts,vad,translate,mcpp}/`
- Depends on: external SDKs and internal interfaces
- Used by: service context and runtime request handling

## Data Flow

**Server Startup Flow:**
1. `run_server.py` initializes logging and environment cache variables.
2. Config sync and validation execute (`read_yaml`, `validate_config`, upgrade sync).
3. `WebSocketServer(config)` constructs FastAPI app and mounts routes/static handlers.
4. `await server.initialize()` loads `ServiceContext` from typed config and factories.
5. Uvicorn serves client WebSocket and static frontend routes.

**Session Interaction Flow (high level):**
1. Client connects through WebSocket route.
2. Route handlers access shared/default `ServiceContext`.
3. User audio/text events traverse ASR -> Agent -> TTS pipeline (depending on mode/config).
4. Responses and assets flow back to client through WebSocket and mounted static/cache endpoints.

**State Management:**
- Runtime engine state held in `ServiceContext` instances.
- Persistent conversation history stored in `chat_history/`.
- Config state sourced from `conf.yaml` and upgrade logic.

## Key Abstractions

**`ServiceContext`:**
- Purpose: central runtime container for engines and session-scoped integrations
- Examples: `asr_engine`, `tts_engine`, `agent_engine`, MCP components
- Pattern: orchestration object with initialization methods and lifecycle controls

**Factory Interfaces:**
- Purpose: decouple provider selection from runtime call sites
- Examples: `ASRFactory`, `TTSFactory`, `VADFactory`, `AgentFactory`, `TranslateFactory`
- Pattern: config-driven factory dispatch to concrete implementations

**Route Initializers:**
- Purpose: isolate route registration and endpoint wiring from core startup
- Examples: `init_client_ws_route`, `init_webtool_routes`, `init_proxy_route`
- Pattern: composition-oriented route registration

## Entry Points

**Primary Runtime Entry:**
- Location: `run_server.py`
- Triggers: local execution command (`uv run run_server.py`)
- Responsibilities: setup, config sync/validation, server and context startup

**Server Composition Entry:**
- Location: `src/open_llm_vtuber/server.py`
- Triggers: invoked by `run_server.py`
- Responsibilities: FastAPI app assembly, middleware/static mount setup, initialization bridge

## Error Handling

**Strategy:** fail-fast during boot for critical initialization failures, log-rich diagnostics throughout runtime.

**Patterns:**
- Boot/initialization exceptions logged and terminate startup when context cannot initialize.
- Service-context and integration setup includes warnings for optional/degraded paths (for example MCP optional dependency flow).
- Route/runtime paths rely on logging plus interface-level error propagation.

## Cross-Cutting Concerns

**Logging:**
- `loguru` used for startup/runtime diagnostics (`run_server.py` and subsystem modules).

**Validation:**
- Config validation centralized in config manager before server boot.

**Security/Transport:**
- CORS and static file restrictions configured at server assembly layer.
- Frontend static assets and web tool served from mounted directories.

**Planning Link:**
- See `.planning/codebase/STRUCTURE.md` for physical file map.
- See `.planning/codebase/CONCERNS.md` for risk hotspots tied to this architecture.

---

*Architecture analysis: 2026-03-25*
*Update when major patterns change*
