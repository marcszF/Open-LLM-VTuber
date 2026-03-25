---
phase: 03-conversation-and-voice-pipeline-hardening
plan: 02
subsystem: conversation-runtime
tags: [conversation, websocket, proxy, asr, timeout, interruption, reliability]
requires:
  - phase: 03-01
    provides: "Companion behavior contracts and PT-BR decision/schema constraints"
provides:
  - "Single-active-turn guard for individual conversations"
  - "Bounded playback ACK wait with deterministic finalization"
  - "Removal of duplicate backend-synth-complete emissions"
  - "Chunk-based audio accumulation and raw-audio normalization for ASR handoff"
  - "Proxy queue release on end/interrupted/error terminal outcomes"
  - "PIPE-03 verification matrix document"
affects: [phase-03-conversation-and-voice-pipeline-hardening, phase-04-ux-and-release-readiness]
tech-stack:
  added: []
  patterns:
    - "Deterministic end-of-turn signaling even when frontend ACK is missing"
    - "Chunk accumulation over repeated np.append for streaming audio ingestion"
key-files:
  created:
    - doc/conversation-pipeline-verification.md
  modified:
    - src/open_llm_vtuber/conversations/conversation_handler.py
    - src/open_llm_vtuber/conversations/conversation_utils.py
    - src/open_llm_vtuber/conversations/single_conversation.py
    - src/open_llm_vtuber/conversations/group_conversation.py
    - src/open_llm_vtuber/websocket_handler.py
    - src/open_llm_vtuber/proxy_handler.py
key-decisions:
  - "Finalize turn even after playback ACK timeout to avoid deadlocks."
  - "Centralize backend-synth-complete emission in finalize_conversation_turn."
  - "Normalize int16 raw audio to float32 [-1, 1] before ASR handoff."
patterns-established:
  - "One active conversation task per individual client key."
  - "Proxy queue state release on multiple terminal message classes."
duration: 49min
completed: 2026-03-25
---

# Phase 3 Plan 02: Runtime Hardening Summary

**Hardened conversation runtime paths to prevent turn deadlocks, overlapping tasks, proxy queue stalls, and raw-audio ASR degradation.**

## Performance

- **Duration:** 49 min
- **Started:** 2026-03-25T18:55:00Z
- **Completed:** 2026-03-25T19:44:00Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- Added cancellation guard for overlapping individual conversation tasks.
- Added timeout-aware playback ACK handling while preserving terminal signaling.
- Removed duplicate `backend-synth-complete` send paths.
- Switched websocket audio buffering to chunk accumulation and normalized raw `int16` audio for ASR.
- Fixed disconnect cleanup ordering so context resources close before map removal.
- Improved proxy terminal detection to release queue state on end/interrupted/error cases.
- Added verification matrix document for PIPE-03 scenarios.

## Task Commits

Tasks were executed, but git commit was not created by the helper command in this workspace state.

## Files Created/Modified

- `src/open_llm_vtuber/conversations/conversation_handler.py` - Single-turn replacement/cancel guard.
- `src/open_llm_vtuber/conversations/conversation_utils.py` - Playback ACK timeout and deterministic finalize.
- `src/open_llm_vtuber/conversations/single_conversation.py` - Removed duplicate synth completion emission.
- `src/open_llm_vtuber/conversations/group_conversation.py` - Unified finalization path.
- `src/open_llm_vtuber/websocket_handler.py` - Chunk buffers, raw-audio normalization, disconnect cleanup fix.
- `src/open_llm_vtuber/proxy_handler.py` - Expanded terminal signal handling for queue release.
- `doc/conversation-pipeline-verification.md` - Executable verification matrix.

## Decisions Made

- Keep protocol compatibility by preserving message names and only hardening control flow.
- Prefer timeout fallback over indefinite waits for frontend playback completion.
- Preserve existing ASR interface while improving raw-audio correctness.

## Deviations from Plan

None - core reliability goals were implemented as planned.

## Issues Encountered

- None blocking for this plan.

## User Setup Required

None.

## Next Phase Readiness

- Conversation pipeline now has stronger runtime guardrails and explicit verification criteria.
- Ready for UX/release-focused phase work with reduced runtime risk.

---
*Phase: 03-conversation-and-voice-pipeline-hardening*
*Completed: 2026-03-25*

