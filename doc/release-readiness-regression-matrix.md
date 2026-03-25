# Release Readiness Regression Matrix

## Scope
Repeatable smoke coverage for user-facing UX and runtime release contracts.

## Matrix

| scenario | steps | expected result (pass criteria) | failure triage hints |
|---|---|---|---|
| frontend asset availability | Run `python scripts/release_readiness_check.py --offline`. | Checker exits `0`; `frontend/index.html`, `web_tool/index.html`, `web_tool/main.js`, and packaging files are `PASS`. | If missing assets fail, restore submodule/files and re-run; inspect `run_server.py` submodule initialization warnings. |
| runtime `/health` response contract | Start backend, run `curl -i http://127.0.0.1:12393/health`. | HTTP `200` with JSON containing `type=health` and `runtime` object. | If non-200 or malformed payload, inspect `src/open_llm_vtuber/routes.py` route registration and startup logs. |
| runtime `/readiness` response contract | Run `curl -i http://127.0.0.1:12393/readiness`. | HTTP `200` with JSON containing `type=readiness`, boolean `ready`, `runtime`, and `artifacts`. | If payload shape differs, check readiness route serialization and artifact path checks under `web_tool/`. |
| web-tool readiness UI bootstrap | Open `http://127.0.0.1:12393/web-tool` and click `Refresh Readiness`. | UI status shows readiness summary before ASR/TTS actions; no blank/ambiguous state. | If readiness panel is empty or errored, verify `/health` and `/readiness` manually, then inspect `web_tool/main.js` fetch flow. |
| ASR no-speech handling | Submit silent/near-silent audio from web tool recorder/upload flow. | ASR status transitions to `no speech detected` with retry guidance (not silent failure). | If status remains loading or blank, inspect `/asr` response (`status=no_speech_detected`) and frontend status mapping logic. |
| ASR normal speech path | Submit clear speech sample via web tool. | Status transitions `loading -> ready`; transcription appears and is non-empty. | If transcription empty on clear speech, inspect ASR engine readiness in `/health.runtime` and backend logs. |
| TTS reconnect behavior | Start TTS generation, then briefly restart backend or interrupt websocket transport. | TTS status displays `reconnecting` guidance and recovers to `ready` after backend is available. | If reconnect does not recover, inspect browser websocket state, backend `/tts-ws` route logs, and retry handler in `web_tool/main.js`. |
| `/web-tool` route availability | Run `curl -i http://127.0.0.1:12393/web-tool` and load route in browser. | Route resolves to web tool page (redirect or direct), returns usable HTML body. | If 404/500 occurs, verify static route wiring in `routes.py` and confirm `web_tool/index.html` exists on disk. |
| integrated live smoke command | Run `python scripts/release_readiness_check.py --base-url http://127.0.0.1:12393`. | Checker exits `0`; live checks for `/health`, `/readiness`, and `/web-tool` all `PASS`. | If any live check fails, use failing endpoint details from structured JSON summary to isolate runtime vs frontend issue. |

## Usage Notes

- Execute this matrix after completing the release checklist gates.
- Record command output and observed UI behavior for each scenario as release evidence.
- Treat any failed expected result as release-blocking until triaged and re-verified.
