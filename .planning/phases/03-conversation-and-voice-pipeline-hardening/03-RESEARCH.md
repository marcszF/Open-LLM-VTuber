# Phase 3: Conversation and Voice Pipeline Hardening - Research

**Researched:** 2026-03-25  
**Domain:** Conversation loop resilience (ASR -> LLM -> TTS)  
**Confidence:** HIGH

## User Constraints

### Locked by roadmap and requirements
- Phase goal is fixed: improve conversation loop resilience across ASR, LLM, and TTS.
- This phase depends on Phase 2 runtime reliability outputs.
- Required outcomes are fixed:
  - `PIPE-01`: document voice pipeline boundaries and integration risks.
  - `PIPE-02`: produce plan(s) for interruption and streaming reliability improvements.
  - `PIPE-03`: define verification criteria for end-to-end conversation loop behavior.

### Prior decisions to honor
- Keep planning architecture/path-reference driven before broad implementation expansion.
- Keep risk-focused docs for downstream planning and verification.
- Reuse Phase 2 reliability controls (preflight diagnostics, centralized action policy, runtime health via `/health`).

### Current user focus
- Improve Brazilian Portuguese ASR reliability with `faster_whisper`.
- Preserve websocket/agent pipeline compatibility and real-time usability.

### Explicit phase boundary (do not expand scope)
- In scope: ASR/LLM/TTS conversation loop contracts, interruption handling, streaming reliability, and verification.
- Out of scope: frontend redesign, release packaging, non-voice feature expansion.

## Pipeline Boundaries and Integration Contracts (PIPE-01)

| Boundary | Primary code paths | Contract to preserve | Known risk notes |
|---|---|---|---|
| Trigger ingress | `src/open_llm_vtuber/websocket_handler.py` (`_handle_audio_data`, `_handle_raw_audio_data`, `_handle_conversation_trigger`) | Existing websocket message types and control flow must remain compatible | Audio buffering uses repeated `np.append` (latency/memory risk); raw-audio conversion path has scaling risk |
| Conversation task orchestration | `src/open_llm_vtuber/conversations/conversation_handler.py` | One active conversation turn per session key, clean cancellation on interrupt | Individual path overwrites task without guard; possible overlapping/orphaned tasks |
| ASR boundary | `src/open_llm_vtuber/conversations/conversation_utils.py` (`process_user_input`), `src/open_llm_vtuber/asr/asr_interface.py`, `src/open_llm_vtuber/asr/faster_whisper_asr.py`, `src/open_llm_vtuber/service_context.py` (`init_asr`) | `async_transcribe_np(np.ndarray)->str` remains stable; pt-BR defaults preserved | Empty-transcript handling exists but raw-audio normalization mismatch can degrade accuracy |
| LLM streaming boundary | `src/open_llm_vtuber/agent/agents/basic_memory_agent.py`, `src/open_llm_vtuber/agent/stateless_llm/*` | Agent stream continues to emit sentence/tool status events without protocol break | Tool/event streaming can delay turn completion; interruption semantics vary by agent type |
| TTS streaming boundary | `src/open_llm_vtuber/conversations/tts_manager.py`, `src/open_llm_vtuber/conversations/conversation_utils.py`, `src/open_llm_vtuber/utils/stream_audio.py` | Ordered audio payload delivery and existing payload schema (`type=audio`) stay compatible | `backend-synth-complete` currently emitted twice per turn; cancellation cleanup is partial |
| Turn finalization/ack boundary | `src/open_llm_vtuber/conversations/conversation_utils.py`, `src/open_llm_vtuber/message_handler.py` | Preserve `frontend-playback-complete` handshake semantics | Wait is currently unbounded (no timeout), so turn can deadlock and block follow-up messages |
| Proxy compatibility boundary | `src/open_llm_vtuber/proxy_handler.py`, `src/open_llm_vtuber/proxy_message_queue.py` | Existing queueing and `conversation-chain-end` semantics preserved | Queue release depends heavily on end/control signals; error paths can leave queue active |

## High-Risk Failure Modes (Planning-Critical)

1. **Unbounded playback wait can stall turns** (HIGH)  
   Evidence: `conversation_utils.finalize_conversation_turn()` waits for `frontend-playback-complete` via `message_handler.wait_for_response()` without timeout.
2. **Duplicate synthesis completion event** (MEDIUM)  
   Evidence: `backend-synth-complete` sent in both `single_conversation.py`/`group_conversation.py` and again in `conversation_utils.finalize_conversation_turn()`.
3. **Audio buffer growth/CPU overhead during input accumulation** (HIGH)  
   Evidence: repeated `np.append` in websocket audio handlers creates copy-heavy growth.
4. **Raw-audio path amplitude mismatch for ASR** (HIGH)  
   Evidence: `np.frombuffer(...int16).astype(np.float32)` is not normalized back to `[-1,1]`.
5. **Individual turn concurrency race** (HIGH)  
   Evidence: `conversation_handler.py` assigns a new `current_conversation_tasks[client_uid]` without checking/canceling active prior task.
6. **Proxy queue can remain active on missing terminal control** (HIGH)  
   Evidence: proxy queue release relies on `conversation-chain-end`/interrupt toggles.
7. **Disconnect resource cleanup ordering bug** (MEDIUM)  
   Evidence: `websocket_handler.handle_disconnect()` pops `client_contexts` before trying `context.close()`.
8. **Interrupt support inconsistency across agent implementations** (MEDIUM)  
   Evidence: `handle_interrupt()` in some agents is a no-op (`letta_agent`, `hume_ai`).

## Plan Shape Recommendation (PIPE-02)

### 03-01: Contract and risk baseline (no behavior break)
- Deliver a phase doc that defines authoritative conversation sequence contracts:
  - Trigger -> ASR -> LLM stream -> TTS payload stream -> playback ack -> turn end.
  - Interrupt branch and proxy branch contracts.
- Add a concrete risk register tied to code paths above.
- Define compatibility constraints: keep websocket message names/payload keys stable.

### 03-02: Reliability hardening implementation
- Interruption reliability:
  - Enforce single active turn per individual client key.
  - Ensure interrupt always results in deterministic terminal state emission.
  - Cancel/drain pending TTS work on interruption.
- Streaming reliability:
  - Add bounded playback-ack timeout with safe fallback (no deadlock).
  - Emit `backend-synth-complete` exactly once per turn.
  - Replace append-heavy audio buffering strategy with chunk accumulation + single concat.
- pt-BR ASR reliability:
  - Keep forced `faster_whisper` language behavior (`pt`) and explicit config logging.
  - Normalize raw-audio VAD path before ASR handoff.
  - Preserve fallback UX for empty transcript.
- Proxy resilience:
  - Ensure queue state resets on explicit terminal outcomes (end/interrupted/error terminal).

## Real-Time Performance and Robustness Guidance

- Keep all external provider calls async/non-blocking in the main loop; isolate heavy operations per stage.
- Track per-turn stage timings (`asr_ms`, `llm_first_token_ms`, `tts_first_payload_ms`, `turn_total_ms`).
- Prefer deterministic timeout/fallback behavior over indefinite waits.
- Avoid protocol churn; add optional fields only when needed, keep existing frontend-required keys unchanged.

## Verification Targets (PIPE-03)

| Scenario | Measurable pass criteria | Primary checks |
|---|---|---|
| Normal voice turn | Exactly 1 `conversation-chain-start` and 1 terminal (`conversation-chain-end`) per trigger | Message-order assertion from websocket log trace |
| Playback ack missing | Turn exits via timeout fallback; no indefinite wait | Timeout path test around `wait_for_response` integration |
| Interrupt during LLM/TTS | Active turn cancels and terminal interrupt/end state emitted; no orphan continuation | Cancellation + no-extra-audio-after-cancel assertion |
| Rapid sequential turns | No overlapping active individual turn tasks | Task-map/state assertions in conversation handler |
| Raw-audio VAD path | Audio handed to ASR is normalized and transcribed consistently | Unit/integration check on raw-audio conversion path |
| Proxy queued text inputs | Queue progresses after each turn terminal signal, including failure terminal path | Proxy queue state transition tests |
| pt-BR ASR fixtures | Non-empty transcription on representative pt-BR clips; no script-garbage output regressions | Fixture-based ASR smoke set with expected keyword checks |

## Rollback-Safe Migration Sequence

1. Add instrumentation and assertions first (no behavior changes).
2. Add timeout and single-turn guards behind config flags.
3. Add buffer/normalization fixes behind flags.
4. Run verification matrix and compare latency/behavior traces.
5. Flip defaults only after pass; keep flags for immediate rollback.

## Sources

### Primary (HIGH confidence)
- `src/open_llm_vtuber/websocket_handler.py`
- `src/open_llm_vtuber/conversations/conversation_handler.py`
- `src/open_llm_vtuber/conversations/single_conversation.py`
- `src/open_llm_vtuber/conversations/group_conversation.py`
- `src/open_llm_vtuber/conversations/conversation_utils.py`
- `src/open_llm_vtuber/conversations/tts_manager.py`
- `src/open_llm_vtuber/asr/faster_whisper_asr.py`
- `src/open_llm_vtuber/service_context.py`
- `src/open_llm_vtuber/message_handler.py`
- `src/open_llm_vtuber/proxy_handler.py`
- `src/open_llm_vtuber/proxy_message_queue.py`
- `src/open_llm_vtuber/routes.py`
- `conf.yaml`
- `config_templates/conf.PTBR.default.yaml`
- `.planning/ROADMAP.md`
- `.planning/REQUIREMENTS.md`
- `.planning/STATE.md`
