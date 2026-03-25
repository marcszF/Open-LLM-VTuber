# Phase 3: Conversation and Voice Pipeline Hardening - Context

**Gathered:** 2026-03-25
**Status:** Ready for planning

<domain>
## Phase Boundary

This phase hardens the conversation and voice pipeline for an AI companion profile in Open-LLM-VTuber.
Scope includes ASR/LLM/TTS behavior quality, companion profile integration, and agent-level reliability for natural Brazilian Portuguese interactions.

</domain>

<decisions>
## Implementation Decisions

### Language and communication (locked)
- The companion must always respond in Brazilian Portuguese.
- Responses must sound natural and conversational, not robotic or overly formal.
- Do not emit roleplay tags such as `[smirk]`, `[neutral]`, or similar bracketed style tags.
- System prompt must enforce casual and fluid phrasing for speech output.

### Personality and behavior (locked)
- Create a strong companion profile (not only a character skin).
- Personality traits must include: observant, proactive, clear, practical, and slightly informal.
- Tone must adapt to context (gameplay support, casual chat, explanation mode) while staying coherent.
- Avoid generic assistant tone.

### Voice output constraints (locked)
- Must integrate with existing TTS (edge_tts or better path already in project).
- Output should be optimized for speech rhythm:
  - short sentences
  - natural pauses
  - clear spoken cadence

### Capability integration (locked)
- Companion profile must integrate with:
  - vision/screen context ingestion (structured context, not raw image forwarding by default)
  - web research (auto search + read + summarize)
  - memory (store/retrieve relevant user context)
  - actions (structured decision outputs for computer interaction policies)
- Decision layer must use structured outputs, e.g.:
  - `{"action":"search","query":"..."}`
  - `{"action":"respond","message":"..."}`

### Runtime and architecture constraints (locked)
- Must integrate with existing Open-LLM-VTuber architecture.
- Must run with Ollama (`qwen2.5`) as backend target for this companion flow.
- Must stay compatible with existing agent system (`basic_memory_agent` baseline compatibility).
- Keep modular design and avoid breaking existing websocket/agent pipeline.

### Profile management constraint (locked)
- Create a new companion profile/configuration.
- Do not overwrite existing profiles.

### Claude's Discretion
- Exact file/module split for prompt/profile wiring.
- Selection of safe defaults for optional capability toggles.
- Exact naming for new profile id/path and prompt file organization.
- Additional guardrails that improve stability without violating locked behavior.

</decisions>

<specifics>
## Specific Ideas

- Treat this as a behavior profile + pipeline contract update, not only prompt text.
- Ensure profile defaults are production-safe and can be enabled without manual patching in multiple places.
- Preserve compatibility with existing routes/services while adding profile-level behavior clarity.

</specifics>

<deferred>
## Deferred Ideas

- Building a fully autonomous, always-on desktop action executor beyond current policy controls.
- Large frontend visual redesign work unrelated to companion behavior reliability.

</deferred>

---

*Phase: 03-conversation-and-voice-pipeline-hardening*
*Context gathered: 2026-03-25*
