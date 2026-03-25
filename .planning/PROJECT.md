# Open-LLM-VTuber Delivery Baseline

## What This Is

This workspace captures execution-ready planning artifacts for stabilizing and iterating on Open-LLM-VTuber v1 while the broader v2 rewrite direction is being shaped. The focus is reliable delivery: clear phase goals, executable plans, and verifiable outcomes tied to the current codebase. The product remains a cross-platform voice-interactive AI companion with Live2D presence and modular model providers.

## Core Value

Users can hold low-friction, real-time voice conversations with a configurable AI companion that feels responsive and stable on their own hardware.

## Requirements

### Validated

- [x] Cross-platform runtime support on Windows, macOS, and Linux
- [x] End-to-end voice interaction loop (ASR -> LLM -> TTS)
- [x] Live2D avatar rendering and interaction in client surfaces
- [x] Config-driven provider integration for multiple LLM/ASR/TTS backends

### Active

- [ ] Deliver a maintainable planning baseline for structured phase execution
- [ ] Document current architecture and risk hotspots before deeper changes
- [ ] Execute phase work with explicit verification gates and traceability

### Out of Scope

- New major product features unrelated to delivery reliability -- keep scope on stabilization and execution quality
- Full long-term memory system redesign in this cycle -- defer until core reliability phases are complete

## Context

Open-LLM-VTuber already has meaningful feature breadth and active usage, with support for offline/local usage and multiple provider backends. The repository also contains ongoing in-flight work and upgrade paths, so phase execution needs to be explicit and low-risk. Documentation in the repository highlights that v2 is under discussion while v1 continues to receive fixes and improvements.

## Constraints

- **Platform**: Must preserve cross-platform behavior (Windows/macOS/Linux) -- existing users depend on it
- **Compatibility**: Python runtime remains within supported versions in `pyproject.toml` -- avoids dependency breakage
- **Architecture**: Maintain modular provider abstractions for LLM/ASR/TTS -- custom deployments rely on configurability
- **Reliability**: Prefer incremental, verifiable changes over broad rewrites in active areas -- repository is currently in use

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Start with a planning baseline phase before deeper implementation phases | Reduces execution risk in a large active codebase | -- Pending |
| Keep verification enabled in workflow by default | Catch gaps before and after implementation | -- Pending |
| Treat roadmap phases as delivery buckets, not organizational overhead | Maximize momentum and keep artifacts execution-focused | -- Pending |

---
*Last updated: 2026-03-25 after initialization*
