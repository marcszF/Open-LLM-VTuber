# Conversation Pipeline Contracts (Phase 3)

Last updated: 2026-03-25

## Purpose

Define non-breaking contracts for the Open-LLM-VTuber conversation loop and companion profile behavior.
These rules are compatibility boundaries for ASR -> LLM -> TTS and related control signals.

## Primary Turn Sequence Contract

Expected lifecycle:

1. `conversation-chain-start`
2. audio/text trigger accepted
3. ASR transcription (when audio input is used)
4. LLM streaming response
5. TTS audio payload streaming (`type=audio`)
6. `backend-synth-complete` (exactly once per turn)
7. frontend playback ack (`frontend-playback-complete`) or timeout fallback
8. terminal turn control (`conversation-chain-end` or interrupt terminal path)

Compatibility requirement:
- Keep existing websocket message names and payload keys stable.
- Avoid protocol churn; if a new key is needed, add it as optional.

## Companion Behavior Contract (PT-BR)

- Always respond in Brazilian Portuguese by default.
- Natural, conversational, human-like language.
- No bracketed roleplay tags: `[smirk]`, `[neutral]`, `[laugh]`, etc.
- Tone adaptation by context:
  - gameplay: concise and tactical
  - casual: warm and fluid
  - explanations: clear and practical
- Text must remain TTS-friendly (short/medium sentences, natural pauses).

## Decision Output Contract

Structured actions must map to action-policy semantics:

- `{"action":"respond","message":"..."}`
- `{"action":"search","query":"..."}`
- `{"action":"screen","query":"..."}`
- `{"action":"analyze_screen","query":"..."}`
- `{"action":"tool","tool_name":"...","arguments":{...}}`
- `{"action":"act","tool_name":"...","arguments":{...}}`

Web research behavior contract:
- step 1: search
- step 2: read relevant source/tool result
- step 3: summarize with respond action

Screen behavior contract:
- prefer structured screen context (text/ui/game-state extraction)
- do not push raw images to LLM unless strictly necessary

## TTS Compatibility Contract

- Preserve `edge_tts` baseline compatibility in PT-BR companion flow.
- Maintain compatible `tts_preprocessor_config` behavior (ignore brackets/parentheses/asterisks as configured).
- Do not introduce text formatting that degrades spoken output quality.

## Integration Boundaries

### ASR Boundary
- Interface contract: `async_transcribe_np(np.ndarray) -> str`
- Empty/noisy audio should fail safe with empty text and friendly fallback path.
- PT-BR behavior should remain forced/stable when configured.

### LLM Boundary
- Keep compatibility with `basic_memory_agent`.
- Companion profile must be opt-in and non-destructive (no overwrite of existing profiles).
- Ollama `qwen2.5` must remain a supported baseline path.

### TTS Boundary
- Maintain ordered payload emission for audio stream.
- Avoid duplicate synthesis completion events in a single turn.

### Playback Ack Boundary
- `frontend-playback-complete` wait path must be bounded (timeout fallback).
- No indefinite deadlock on missing frontend ack.

### Proxy Boundary
- Queue state must recover on terminal signals (`conversation-chain-end`, interrupted, recoverable error terminal).
- No stuck `conversation_active` state after abnormal turn termination.

## Known Risks

### ASR
- Risk: wrong language or noisy input leads to garbage transcription.
- Impact: bad agent decisions and poor UX.
- Mitigation: force PT language when needed, VAD/no-speech filtering, empty-text fallback.

### LLM
- Risk: inconsistent structured action output.
- Impact: tool call failures or unsafe action attempts.
- Mitigation: explicit decision contract prompt + action policy checks.

### TTS
- Risk: non-speakable formatting or duplicate completion signaling.
- Impact: broken rhythm, duplicated terminal state, playback confusion.
- Mitigation: TTS-focused prompt rules and single terminalization path.

### Playback-Ack
- Risk: missing frontend ack creates indefinite wait.
- Impact: conversation deadlock and blocked follow-up turns.
- Mitigation: bounded timeout fallback and deterministic terminal signal.

### Proxy
- Risk: queue state not reset on all terminal outcomes.
- Impact: queued user inputs stop progressing.
- Mitigation: explicit queue reset on end/interrupted/error-terminal flows.

## Non-Destructive Profile Management

- New companion profile must live in `characters/ptbr_companion_v1.yaml`.
- Existing profiles/templates remain untouched.
- Companion config template is opt-in (`config_templates/conf.PTBR.companion.default.yaml`).

