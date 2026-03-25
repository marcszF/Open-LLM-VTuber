# Testing Patterns

**Analysis Date:** 2026-03-25

## Test Framework

**Runner status (current repository):**
- No first-class backend unit/integration test suite detected in current baseline scan
- Quality gates are currently centered on static checks and manual/runtime verification

**Lint/format quality gates:**
- Ruff via pre-commit hooks
- Formatting via `ruff-format`

**Run Commands (baseline):**
```bash
uv run ruff check .
uv run ruff format .
uv run run_server.py --verbose
```

## Test File Organization

Observed baseline:
- No dedicated `tests/` tree with active automated test suite found in current scan
- Verification currently relies on lint checks plus runtime/manual behavior checks

## Verification Structure Used in This Planning Workflow

For phase execution, verification is expected at three levels:
1. Artifact existence (`Test-Path` checks)
2. Artifact substance (non-placeholder content and path-level references)
3. Workflow verification reports (`NN-VERIFICATION.md`) for phase closure

## Mocking and Fixtures

Current baseline:
- No central mocking/fixture conventions documented in repository-level test tooling
- Future backend stabilization phases should define subsystem-specific test doubles as needed

## Coverage

**Current status:**
- No enforced code coverage threshold detected in current baseline
- Coverage and automated regression gaps are an explicit concern for upcoming phases

## Test Types (Current Reality)

**Static checks:**
- Ruff lint and formatting checks

**Runtime checks:**
- Server startup and manual interaction checks through `run_server.py`
- Behavior validation in real execution environment (voice loop, frontend interaction)
- Operators should verify startup logs and basic interaction flow before closing runtime changes.

## Recommended Baseline Improvements (Deferred to Later Phases)

- Introduce subsystem-level automated tests for config manager and service context initialization.
- Add reproducible smoke checks for startup and key route availability.
- Add phase-specific verification scripts where manual checks are currently dominant.

---

*Testing analysis: 2026-03-25*
*Update when test patterns change*
