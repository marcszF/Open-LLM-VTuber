# External Integrations

**Analysis Date:** 2026-03-25

## APIs and Model Services

**LLM Providers:**
- OpenAI-compatible APIs (`openai`, compatible endpoints) - core agent responses
- Anthropic (`anthropic`) - alternative provider path
- Groq (`groq`) - accelerated inference option
- Additional provider support noted in project docs (Gemini, Claude endpoints, DeepSeek, LM Studio, vLLM, etc.) through config-driven adapters

**ASR Providers:**
- Local/offline options (for example sherpa-onnx, whisper variants)
- Cloud options (for example Azure ASR, Groq Whisper)
- Integration boundary: `src/open_llm_vtuber/asr/` + ASR factory/config

**TTS Providers:**
- Local and cloud TTS engines (`pyttsx3`, `edge-tts`, other adapters)
- Integration boundary: `src/open_llm_vtuber/tts/` + TTS factory/config

## Data and Storage Integrations

**Local storage areas:**
- `chat_history/` for conversation persistence
- `cache/` for generated/transient runtime assets
- `models/` for local model cache targets (`HF_HOME`, `MODELSCOPE_CACHE`)

**Configuration sources:**
- `conf.yaml` as runtime configuration source
- `config_templates/` and `upgrade_codes/` as template/migration sources

## Authentication and Identity

**Current pattern:**
- Provider/API credential handling is environment/config driven
- Secret values are expected from user environment/config and should not be hardcoded

**MCP Integration Path:**
- Optional MCP support via `mcp` package and `src/open_llm_vtuber/mcpp/*`
- Degraded mode is supported when optional dependency is unavailable

## Monitoring and Observability

**Logging:**
- Application logging through `loguru`
- Runtime logs emitted to console and rotating `logs/` files from startup script

**Operational diagnostics:**
- Startup and initialization paths surface warnings/errors for missing integrations and initialization failures

## CI/CD and Repository Integrations

**Repository automation:**
- GitHub Actions badges indicate quality/security workflows (CodeQL, Ruff)
- Pre-commit hooks enforce lint/format behavior locally

**Submodule dependency:**
- `frontend/` is submodule-backed and initialized via git submodule workflow

## Environment Configuration

**Development:**
- Requires local config (`conf.yaml`) and dependency environment from `uv`/Python setup
- Optional environment settings for provider keys and mirror endpoints

**Runtime behavior:**
- WebSocket/API host/port and proxy toggles from config
- Provider selections and behavior toggles from config modules

## Integration Hotspots (Phase-Relevant)

- Provider boundary compatibility across LLM/ASR/TTS adapters
- MCP optional dependency and server registration lifecycle
- Frontend submodule availability during startup
- Config-template-upgrade consistency across `conf.yaml`, templates, and upgrade scripts

---

*Integration audit: 2026-03-25*
*Update when adding/removing external services*
