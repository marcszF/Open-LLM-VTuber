# Conversation Pipeline Verification Matrix (PIPE-03)

Last updated: 2026-03-25

## Objective

Provide executable verification checks for the ASR -> LLM -> TTS conversation loop and proxy queue behavior after Phase 3 hardening.

## Scenarios

| Scenario | Expected result | Main evidence |
|---|---|---|
| Normal voice turn | Exactly one turn lifecycle with terminal signal | `conversation-chain-start` then `conversation-chain-end` in order |
| Missing playback ACK | Turn does not deadlock; finalization continues after timeout | Warning log with playback timeout and terminal control still emitted |
| Interrupt during active turn | Active task is cancelled and queue can continue | `interrupt-signal` received, task cancellation logged, next input accepted |
| Rapid sequential triggers | No overlapping individual tasks for same `client_uid` | Log shows replacement/cancel of previous task before starting new one |
| Raw audio VAD path | Raw int16 audio is normalized before ASR handoff | `websocket_handler` normalization path (`/32768.0`) |
| Proxy terminal recovery | Proxy queue clears active state on end/interrupted/error | `conversation_active=false` after terminal proxy signal |

## Quick Checks

1. Start server and connect a client websocket.
2. Send `mic-audio-data` + `mic-audio-end` for a normal turn.
3. Confirm control sequence includes:
   - `conversation-chain-start`
   - `backend-synth-complete` (max once per turn)
   - `force-new-message`
   - `conversation-chain-end`
4. Simulate missing `frontend-playback-complete` from client:
   - verify timeout warning appears
   - verify turn still reaches `conversation-chain-end`
5. While a turn is active, send another trigger for same client:
   - verify previous task cancellation log
   - verify only one active task path remains
6. Through proxy mode, force server-side `error`/`interrupt`/terminal controls:
   - verify queue `conversation_active` is released
   - verify queued text-input resumes forwarding

## Pass Criteria

- No indefinite wait on playback ack path.
- No duplicate terminal synthesis completion events in a single turn.
- Raw audio path uses normalized float32 input for ASR.
- Proxy queue recovers after terminal outcomes and continues processing.
- Conversation lifecycle remains websocket-compatible for existing clients.

