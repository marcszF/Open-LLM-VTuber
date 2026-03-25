# Release Readiness Checklist

## Purpose
Provide a deterministic operator checklist for release sign-off with measurable pass criteria and explicit stop-ship gates.

## Requirement Traceability

| Requirement | Coverage in this checklist | Evidence |
|---|---|---|
| UXRL-01 | Runtime and UX readiness are validated before release via startup and live smoke checks. | Gates 2 and 4 |
| UXRL-02 | Release-readiness checks are executable through script and command sequence. | Gates 1, 3, 4 |
| UXRL-03 | Each gate has explicit pass criteria and stop-ship conditions. | All gates + stop-ship section |

## Execution Order

Run gates in order and stop on first failure.

### Gate 1: Static and Lint Baseline (UXRL-02, UXRL-03)

Commands:

```bash
python -m py_compile run_server.py src/open_llm_vtuber/routes.py scripts/release_readiness_check.py
uv run ruff check run_server.py src scripts
```

Pass criteria:
- All commands exit with code `0`.
- No syntax errors or lint errors in modified runtime/release-check paths.

Stop-ship conditions:
- Any non-zero exit code.
- Lint violations in runtime or release-readiness files.

### Gate 2: Startup and Preflight Gate (UXRL-01, UXRL-03)

Commands:

```bash
uv run run_server.py --verbose
```

Pass criteria:
- Startup preflight does not report critical failures.
- Backend starts and binds on configured host/port.
- `/health` and `/readiness` routes are registered and reachable once server is up.

Stop-ship conditions:
- Startup aborts due to preflight critical issues.
- Runtime fails to initialize or server exits unexpectedly.

### Gate 3: Offline Release Artifact Gate (UXRL-02, UXRL-03)

Commands:

```bash
python scripts/release_readiness_check.py --offline
```

Pass criteria:
- Script exits with code `0`.
- Structured summary reports `failed: 0`.
- Required artifacts, docs, packaging metadata, and readiness route signatures all pass.

Stop-ship conditions:
- Any `FAIL` in checker output.
- Missing required artifact or packaging/readiness metadata.

### Gate 4: Live Endpoint Smoke Gate (UXRL-01, UXRL-02, UXRL-03)

Commands (run while backend is active):

```bash
python scripts/release_readiness_check.py --base-url http://127.0.0.1:12393
curl -i http://127.0.0.1:12393/health
curl -i http://127.0.0.1:12393/readiness
curl -i http://127.0.0.1:12393/web-tool
```

Pass criteria:
- Live checker exits with code `0`.
- `/health` returns `200` with `type=health`.
- `/readiness` returns `200` with `type=readiness` and boolean `ready`.
- `/web-tool` resolves to the web tool page (directly or via redirect).

Stop-ship conditions:
- Live checker reports any `FAIL`.
- Endpoint contract mismatch (status code, payload shape, or missing route).

### Gate 5: Regression Matrix Spot Checks (UXRL-01, UXRL-03)

Commands:

```bash
rg -n "scenario|expected|failure triage|/health|/readiness|ASR|TTS|frontend" doc/release-readiness-regression-matrix.md
```

Pass criteria:
- Regression matrix exists and documents measurable expected results and failure triage for release-critical scenarios.

Stop-ship conditions:
- Matrix missing required scenarios or measurable outcomes.

## Global Stop-Ship Rules

Release is blocked if any of the following occurs:

- Any checklist gate fails pass criteria.
- `scripts/release_readiness_check.py` returns non-zero in offline or live mode.
- Health/readiness endpoints fail contract checks.
- Required release docs (`doc/release-readiness-checklist.md`, `doc/release-readiness-regression-matrix.md`) are missing.

## Sign-Off Record

Capture this evidence in the release ticket:

- Command outputs for Gates 1 to 5.
- `release_readiness_check.py` structured summaries (offline and live).
- Any waivers approved by maintainers (none by default).
