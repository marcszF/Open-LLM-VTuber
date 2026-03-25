# Technology Stack

**Analysis Date:** 2026-03-25

## Languages

**Primary:**
- Python (>=3.10,<3.13) - backend runtime, orchestration, provider integrations

**Secondary:**
- JavaScript/HTML/CSS - frontend submodule and browser runtime assets
- YAML - runtime configuration (`conf.yaml`, templates, upgrade mappings)

## Runtime

**Environment:**
- Python interpreter (3.10-3.12 range from `pyproject.toml`)
- Uvicorn ASGI server for FastAPI app hosting

**Package Manager:**
- `uv`-based Python workflow (`uv.lock` present)
- Additional environment support via Pixi (`[tool.pixi.*]` in `pyproject.toml`)
- Lockfiles: `uv.lock` and `pixi.lock` present

## Frameworks

**Core:**
- FastAPI (`fastapi[standard]>=0.115.8`) - HTTP/WebSocket server surface
- Starlette components - static mounting and middleware behavior

**Testing/Quality:**
- Ruff (`ruff>=0.8.6`, pre-commit hooks) - linting and formatting baseline

**Build/Dev:**
- Uvicorn (`uvicorn[standard]>=0.33.0`) - local/runtime server execution
- Pre-commit (`.pre-commit-config.yaml`) - quality gate automation

## Key Dependencies

**Critical:**
- `openai`, `anthropic`, `groq` - LLM provider integrations
- `sherpa-onnx`, whisper-related deps, ASR stack modules - speech recognition pipeline
- TTS-related deps (`edge-tts`, `pyttsx3`, provider adapters) - speech synthesis pipeline
- `loguru` - runtime logging and diagnostics
- `pyyaml` / `ruamel-yaml` - config loading and migration operations

**Infrastructure:**
- `websocket-client` and FastAPI WebSocket routes - conversation transport
- `mcp[cli]` (optional at runtime) - MCP tool integration path

## Configuration

**Environment:**
- Runtime config in `conf.yaml`, with templates under `config_templates/`
- Startup sets model cache roots via `HF_HOME` and `MODELSCOPE_CACHE` in `run_server.py`
- Provider behavior controlled through config modules in `src/open_llm_vtuber/config_manager/`

**Build:**
- Python project metadata and dependency declarations in `pyproject.toml`
- Upgrade/migration behavior in `upgrade_codes/`

## Platform Requirements

**Development:**
- Windows, macOS, Linux supported
- Python runtime within declared range
- Git submodule support required for `frontend/` synchronization

**Production/Runtime:**
- Local machine execution (offline-capable deployments supported)
- GPU/CPU mix depends on selected ASR/TTS/LLM backends

---

*Stack analysis: 2026-03-25*
*Update after major dependency changes*
