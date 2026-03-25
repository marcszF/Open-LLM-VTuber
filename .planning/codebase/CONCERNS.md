# Codebase Concerns

**Analysis Date:** 2026-03-25

## Tech Debt

**Configuration drift across runtime/template/upgrade layers:**
- Issue: Runtime config (`conf.yaml`), template defaults (`config_templates/`), and migrations (`upgrade_codes/`) can diverge.
- Files: `conf.yaml`, `config_templates/*`, `upgrade_codes/*`
- Why: Incremental versioned updates and localization expansion over time.
- Impact: Upgrade regressions and inconsistent runtime behavior.
- Fix approach: add explicit config ownership map and drift checks in Phase 2.
- risk note: this is a high risk area because drift can silently bypass expected upgrade paths.

**Submodule dependency fragility for frontend:**
- Issue: Frontend availability depends on submodule health.
- Files: `frontend/`, `run_server.py` (`check_frontend_submodule`)
- Why: frontend is maintained as separate submodule lifecycle.
- Impact: startup can succeed partially while user-facing UI is missing or stale.
- Fix approach: tighten startup diagnostics and operational guidance in release checks.

## Known Bugs / Risky Behavior Signals

**Startup-time integration failures can halt full service availability:**
- Symptoms: server fails during initialization and exits.
- Trigger: invalid config/provider setup or unavailable dependencies.
- Files: `run_server.py`, `src/open_llm_vtuber/service_context.py`
- Workaround: adjust config/provider setup and retry with verbose logs.
- Root cause: high integration breadth with multiple optional providers.

## Security Considerations

**Wide-open CORS defaults in static serving path:**
- Risk: permissive CORS headers and middleware increase exposure surface.
- Files: `src/open_llm_vtuber/server.py` (`CORSStaticFiles`, CORS middleware)
- Current mitigation: extension restrictions for avatar static files.
- Recommendations: tighten allowed origins/headers where deployment context allows.

**Credential handling relies on operator-managed config/env hygiene:**
- Risk: misconfigured provider credentials or accidental leakage in local workflows.
- Files: `conf.yaml`, provider settings paths in `config_manager/`
- Current mitigation: typed config and validation path.
- Recommendations: document minimum secret-handling guardrails and redaction practices.

## Performance Bottlenecks (Potential)

**Long-running voice session resource pressure:**
- Problem: multiple engines and optional integrations are kept in runtime context.
- Files: `src/open_llm_vtuber/service_context.py`
- Cause: broad feature support and optional subsystem initialization.
- Improvement path: instrument lifecycle metrics and add targeted teardown/reload checks.

## Fragile Areas

**ServiceContext initialization graph:**
- Why fragile: many optional and required components are initialized conditionally.
- Common failures: provider mismatch, optional dependency absence, config incompatibilities.
- Safe modification: change one subsystem boundary at a time and validate startup.
- Test coverage: automated coverage appears limited; relies heavily on runtime checks.

**Upgrade pipeline and version-specific sync logic:**
- Why fragile: multiple versioned scripts and constants must stay synchronized.
- Common failures: config mismatch after upgrades, language/template divergence.
- Safe modification: pair any schema/template change with upgrade path review.
- Test coverage: formal automated regression checks are not yet clearly visible.

## Dependencies at Risk

**Broad provider matrix complexity:**
- Risk: upstream SDK/API changes can break individual provider adapters.
- Impact: runtime failures in selected provider modes.
- Migration plan: isolate adapter contract assumptions and maintain compatibility notes per provider.

## Missing Critical Features (for Delivery Reliability)

**Automated regression suite for critical startup/integration paths:**
- Problem: heavy dependence on manual/runtime checks for core flows.
- Current workaround: lint + manual startup and behavior checks.
- Blocks: fast confidence in refactors and upgrades.
- Implementation complexity: medium.

## Test Coverage Gaps

**Config and upgrade regression validation:**
- What's not tested: end-to-end compatibility between templates, runtime config, and upgrade scripts.
- Risk: silent drift reaching users after updates.
- Priority: High
- Difficulty to test: medium (requires fixture matrix and versioned scenarios).

---

*Concerns audit: 2026-03-25*
*Update as issues are fixed or new ones discovered*
