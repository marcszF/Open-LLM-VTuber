---
phase: 03-conversation-and-voice-pipeline-hardening
plan: 01
subsystem: conversation-profile
tags: [pt-br, companion, prompts, ollama, basic-memory-agent, tts, contracts]
requires:
  - phase: 02-backend-runtime-reliability
    provides: "Runtime safety and service-context baselines used by the companion profile"
provides:
  - "PT-BR companion profile file with unique conf_uid"
  - "Speech-style and decision-contract prompt fragments for natural voice behavior"
  - "Non-destructive PT-BR companion config template"
  - "Conversation pipeline contract document with explicit boundary risk register"
affects: [phase-03-conversation-and-voice-pipeline-hardening, phase-04-ux-and-release-readiness]
tech-stack:
  added: []
  patterns:
    - "Prompt-fragment composition via system_config.tool_prompts for behavior constraints"
    - "Opt-in profile/config strategy without overwriting existing characters"
key-files:
  created:
    - doc/conversation-pipeline-contracts.md
    - characters/ptbr_companion_v1.yaml
    - prompts/utils/ptbr_companion_speech_style_prompt.txt
    - prompts/utils/ptbr_companion_decision_contract_prompt.txt
    - config_templates/conf.PTBR.companion.default.yaml
  modified: []
key-decisions:
  - "Keep companion behavior as opt-in artifacts (new character + new template) to avoid regressions in existing profiles."
  - "Enforce PT-BR natural speech and structured action decisions through dedicated tool prompts."
  - "Document explicit ASR/LLM/TTS/playback/proxy contracts with known risks and mitigations."
patterns-established:
  - "Companion behavior constraints live in reusable prompt utilities."
  - "Decision schema aligns directly with action_policy action names."
duration: 34min
completed: 2026-03-25
---

# Phase 3 Plan 01: Companion Profile and Contract Summary

**Shipped a new PT-BR companion profile stack with explicit pipeline contracts and structured decision behavior, without overriding existing profiles.**

## Performance

- **Duration:** 34 min
- **Started:** 2026-03-25T18:20:00Z
- **Completed:** 2026-03-25T18:54:00Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- Added `ptbr_companion_v1` character profile with `basic_memory_agent` + `ollama_llm` compatibility.
- Added dedicated prompt fragments for PT-BR speech naturalness and structured decision output.
- Added companion config template that wires new prompts through `system_config.tool_prompts`.
- Published conversation pipeline contracts and `Known Risks` mapping for ASR/LLM/TTS/playback/proxy boundaries.

## Task Commits

Tasks were executed, but git commit was not created by the helper command in this workspace state.

## Files Created/Modified

- `doc/conversation-pipeline-contracts.md` - Compatibility contract and risk register.
- `characters/ptbr_companion_v1.yaml` - New companion profile with unique ID.
- `prompts/utils/ptbr_companion_speech_style_prompt.txt` - PT-BR speech rhythm/quality constraints.
- `prompts/utils/ptbr_companion_decision_contract_prompt.txt` - Structured decision/output contract.
- `config_templates/conf.PTBR.companion.default.yaml` - Opt-in companion config template.

## Decisions Made

- Keep profile integration non-destructive: new files only, no overwrite of active defaults.
- Encode decision routing (`respond/search/screen/tool/act`) as explicit JSON contract prompt.
- Keep `edge_tts` baseline compatibility in template/contract expectations.

## Deviations from Plan

None - planned artifacts were delivered.

## Issues Encountered

- None blocking for this plan.

## User Setup Required

None.

## Next Phase Readiness

- Ready for runtime hardening execution and verification matrix tasks in plan 03-02.

---
*Phase: 03-conversation-and-voice-pipeline-hardening*
*Completed: 2026-03-25*

