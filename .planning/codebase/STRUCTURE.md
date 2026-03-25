# Codebase Structure

**Analysis Date:** 2026-03-25

## Directory Layout

```text
Open-LLM-VTuber/
|- src/open_llm_vtuber/      # Core backend modules (agent, asr, tts, vad, config, routes)
|- frontend/                 # Web frontend submodule assets
|- web_tool/                 # Auxiliary web tool static app
|- scripts/                  # Utility scripts and launch helpers
|- config_templates/         # Default configuration templates by locale/version
|- upgrade_codes/            # Upgrade and migration utilities
|- prompts/                  # Prompt text assets loaded by runtime
|- chat_history/             # Persisted chat logs/session data
|- models/                   # Local model cache target (runtime-configured)
|- live2d-models/            # Live2D model assets
|- backgrounds/              # Background assets
|- avatars/                  # Avatar image assets
|- run_server.py             # Main server entrypoint
|- conf.yaml                 # Primary runtime config
|- pyproject.toml            # Project metadata and dependencies
|- requirements.txt          # Additional dependency channel
|- README.md                 # Product and setup documentation
|- .claude/                  # GSD workflow engine and agent definitions
\- .planning/                # Execution planning artifacts (created in this workflow)
```

## Directory Purposes

**`src/open_llm_vtuber/`:**
- Purpose: Main application source code
- Contains: Python modules for runtime services and integrations
- Key files: `server.py`, `service_context.py`, provider/factory modules
- Subdirectories: `agent/`, `asr/`, `tts/`, `vad/`, `config_manager/`, `mcpp/`, `utils/`

**`frontend/`:**
- Purpose: User-facing web client surface
- Contains: static frontend assets and libraries
- Key files: `index.html`, `libs/`
- Subdirectories: frontend implementation details (submodule-managed)

**`upgrade_codes/`:**
- Purpose: Versioned config and migration logic
- Contains: upgrade routines and shared upgrade constants/language maps
- Key files: `upgrade_manager.py`, `upgrade_core/*`, `from_version/*`

**`config_templates/`:**
- Purpose: Default configuration references and localized config scaffolds
- Contains: baseline config YAML files and documentation

**`.planning/`:**
- Purpose: GSD planning state, roadmap, per-phase plans/summaries/verification
- Contains: `PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md`, `phases/`, `codebase/`

## Key File Locations

**Entry Points:**
- `run_server.py`: startup orchestration, config sync, context initialization, server boot
- `src/open_llm_vtuber/server.py`: FastAPI app assembly and route/static mounting

**Configuration:**
- `conf.yaml`: runtime configuration instance
- `config_templates/`: default template variants
- `pyproject.toml`: dependency/runtime bounds

**Core Logic:**
- `src/open_llm_vtuber/service_context.py`: subsystem initialization and lifecycle
- `src/open_llm_vtuber/agent/`, `asr/`, `tts/`, `vad/`: provider implementations and factories
- `src/open_llm_vtuber/config_manager/`: typed config and validation path

**Documentation:**
- `README.md`: user/project overview
- `.claude/get-shit-done/`: workflow and template references
- `.planning/`: execution-time planning artifacts

## Naming Conventions

**Files:**
- Python modules use `snake_case.py`
- Markdown docs use `UPPERCASE.md` for major docs and `kebab/snake` variants elsewhere
- GSD phase artifacts follow `{phase}-{artifact}.md` patterns

**Directories:**
- Python package paths are lowercase with underscores
- Asset/config directories are lowercase with hyphen/underscore mix from historical usage

**Special Patterns:**
- Phase directories: `.planning/phases/{padded-phase}-{slug}/`
- Plan files: `{phase}-{plan}-PLAN.md`
- Summary files: `{phase}-{plan}-SUMMARY.md`

## Where to Add New Code

**Backend feature work:**
- Primary code: `src/open_llm_vtuber/` by subsystem
- Config/schema changes: `src/open_llm_vtuber/config_manager/` + `config_templates/`
- Migration support: `upgrade_codes/`

**Frontend feature work:**
- Primary code: `frontend/` (respect submodule ownership and sync workflow)

**Planning/governance artifacts:**
- Roadmap/requirements/state: `.planning/`
- Phase-specific artifacts: `.planning/phases/{phase-dir}/`

## Special Directories

**`frontend/` (submodule-managed):**
- Purpose: front-end code and bundled assets
- Source: Git submodule
- Committed: yes, but ownership and update flow differ from main tree

**`cache/`, `chat_history/`, `logs/`:**
- Purpose: runtime-generated artifacts
- Source: created/updated at runtime
- Committed: typically no (operational data)

---

*Structure analysis: 2026-03-25*
*Update when directory structure changes*
