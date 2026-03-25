# Frontend/Desktop UX Hardening Runbook

## Purpose
Define the UX hardening contract for the repository web tool so operators and contributors can validate readiness-first ASR/TTS behavior before release.

## Scope
- Frontend surface: `web_tool/index.html`, `web_tool/main.js`
- Backend readiness route: `GET /readiness`
- Existing runtime health route: `GET /health`
- Non-goal: changes to websocket conversation/agent pipeline semantics

## Readiness and Health Contract
The web tool must surface backend readiness before users start ASR or TTS actions.

Required signals:
1. `GET /health` exposes runtime component status summary.
2. `GET /readiness` exposes deterministic readiness payload including frontend `web_tool` artifacts and runtime summary.
3. UI readiness panel shows actionable status text (`loading`, `ready`, `error`/degraded guidance).

## UX Acceptance Checks
Use these acceptance checks during local verification.

1. Startup readiness visibility
- Open `http://localhost:12393/web-tool`.
- Confirm readiness panel populates from `/health` and `/readiness` before any ASR/TTS action.
- Pass condition: readiness status is explicit and not blank.

2. ASR happy path
- Record/upload clear speech.
- Pass condition: ASR transitions `loading -> ready`, transcription text appears.

3. ASR no speech path
- Submit silence/near-silence audio.
- Pass condition: status shows `no speech detected` with retry guidance.

4. TTS happy path
- Enter text and click Generate Speech.
- Pass condition: TTS transitions `loading -> ready`, audio player and download button are usable.

5. TTS reconnect path
- Interrupt backend or websocket route temporarily.
- Pass condition: status shows `reconnecting` and auto-retry guidance; recovery to `ready` occurs when backend returns.

6. Protocol compatibility guard
- Confirm no changes to `/client-ws` payload semantics or agent turn protocol.
- Pass condition: conversation websocket behavior remains unchanged.

## Troubleshooting Guide

### Readiness status remains `error`
- Likely cause: backend not running or `/health`/`/readiness` unreachable.
- Action: start backend, verify routes, click **Refresh Readiness**.

### Readiness shows degraded runtime
- Likely cause: optional or configured runtime components failed initialization.
- Action: inspect `/health` `degraded_reasons`, resolve component setup, restart backend.

### ASR returns no transcription
- Likely cause: low signal, short clip, or noise.
- Action: use louder/longer input and reduce background noise; confirm `no speech detected` hint appears.

### TTS stuck reconnecting
- Likely cause: websocket instability or backend restart.
- Action: wait for auto-reconnect; if persistent, reload page and verify readiness endpoints first.

## Verification Commands
- `rg -n "readiness|no speech|reconnecting|/health|/readiness|status" web_tool/index.html web_tool/main.js`
- `python -m py_compile src/open_llm_vtuber/routes.py`
- `rg -n "readiness|runtime|frontend|web_tool" src/open_llm_vtuber/routes.py`
- `Test-Path doc/frontend-desktop-ux-hardening.md`
- `rg -n "readiness|acceptance|troubleshooting|health|ASR|TTS" web_tool/README.md doc/frontend-desktop-ux-hardening.md`
