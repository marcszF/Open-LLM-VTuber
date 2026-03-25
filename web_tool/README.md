# Web Tool

## Why?
The Open-LLM-VTuber project uses ASR and TTS engines for real-time voice conversations. The web tool exposes those same backend engines in a lightweight UI for direct testing, troubleshooting, and release smoke checks.

## What is Web Tool?
The web tool is a repository-owned page served by the backend.

- URL: `http://localhost:12393/web-tool`
- Runtime model source: current backend `conf.yaml` runtime
- Purpose: direct ASR/TTS interaction with explicit health and readiness visibility

## Readiness-First Behavior
On page load, the tool fetches both `GET /health` and `GET /readiness` before interaction.

The readiness panel shows:
- Backend runtime status and last health update
- Frontend `web_tool` artifact checks (`index.html`, `main.js`, `recorder.js`)
- Degraded/failed hints to guide recovery before ASR/TTS testing

Use **Refresh Readiness** whenever runtime state changes.

## ASR Status Signals
ASR interactions now surface explicit statuses instead of silent failures.

- `loading`: recording/upload processing is in progress
- `ready`: transcription completed successfully
- `no speech detected`: backend returned empty/no-speech signal; user is prompted to retry with clearer/longer audio
- `error`: request or parsing failure with actionable guidance

## TTS Status Signals
TTS websocket flow now reports explicit runtime states.

- `loading`: websocket/audio generation in progress
- `ready`: websocket connected and final audio generated
- `reconnecting`: websocket disconnected/error and auto-retry is active
- `error`: generation or payload failure requiring retry

## Acceptance and Troubleshooting Path
For full UX acceptance checks and troubleshooting flow, see:

- `doc/frontend-desktop-ux-hardening.md`

This runbook is the source of truth for frontend-desktop UX hardening validation.
