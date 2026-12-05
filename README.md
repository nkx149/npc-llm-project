# LLM-Driven NPCs with a Deterministic Mood System

> 🚧 **Status: Work in progress.** This is a final year project under active development. The design is mostly settled, but the code is still being built (currently: **Tier 0 — MVP core loop**). Interfaces, file names and numbers below may change.

---

## Overview

Non-player characters (NPCs) in games are usually fully scripted. Large language models (LLMs) let NPCs respond naturally to anything a player types, but that raises a hard problem: **how do you keep an LLM-powered NPC in character, consistent, and within the game's design rules?**

This project builds and evaluates a system for guiding the behaviour of LLM-powered NPCs (Skyrim-inspired personas, e.g. *Eric the blacksmith*) running on a **local LLM via Ollama**. Its central feature is a **deterministic mood system**: each NPC's emotional state changes gradually and predictably, instead of flipping from line to line.

The project also looks at the wider questions: how reliable such a system would need to be for a commercial game, what its failure modes are, and whether the technology is ready for production use.

---

## Core principle

**The LLM classifies → the backend calculates → the game displays.**

- The LLM outputs only **labels** (enums) describing the player's message, plus the NPC's reply.
- The LLM **never sees or produces mood numbers**. It gets its current mood as **words** (e.g. *"You are irritated with this traveller"*).
- All mood maths is plain, deterministic, testable Python owned by the backend.
- The game receives only outcomes (reply text, mood band), not the internal labels.

### One turn

```
player text
   │
   ▼
build prompt  ── persona (system) + mood in words + player text
   │
   ▼
Ollama (structured JSON output)
   │   { "player_tone": "hostile", "say": "..." }   ← classification comes BEFORE the reply
   ▼
backend: mood += TONE_DELTA[tone]  → clamp −10..10 → band
   │
   ▼
TurnResponse { say, mood band }  → game / REPL
```

---

## Key design decisions

| Decision | Why |
|---|---|
| Enum labels from the LLM, not numbers | LLMs are inconsistent with numbers; enums are constrained and testable |
| Backend owns NPC state | The LLM is stateless between calls; deterministic code is predictable |
| Classification field before `say` in the schema | The reply is conditioned on the model's own reading of the player |
| Persona (static), NPC state (dynamic) and game snapshot (world) kept separate | One owner per value; the prompt builder combines them each turn |
| Backend is an in-process Python library, not an HTTP service | Simpler; a thin API wrapper can be added later |
| Save/load with Pydantic (`model_dump_json` / `model_validate_json`) | Stops the "insult, quit, reload → mood reset" exploit |

**Known trade-off — one-turn mood lag:** with a single LLM call per turn, the reply uses the mood band from *before* that turn's update. This fits the goal of gradual change; a **two-call mode** (classify → update → reply) is planned as an ablation.

---

## Tech stack

- **Python 3** with **Pydantic v2** (data models, validation, JSON schema)
- **Ollama** for local model inference with structured output (`format=<JSON schema>`)
- Candidate models (screened): `ministral-3:8b`, `qwen3.5:9b`, `gemma4:12b` — *final choice not yet confirmed*
- **YAML** for config and persona files
- **JSONL** turn logs; **pandas** for analysis
- *(Planned)* **SQLite** for long-term memory, **pygame** for a simple game front end

---

## Planned project structure

```
npc_project/
├── core/              # pure logic — no LLM, no UI
│   ├── enums.py           # Tone, Act, Mood, Trend ...
│   ├── mood.py            # deltas, clamp, bands, decay, hysteresis
│   ├── state.py           # NPCState, save/load
│   └── persona.py         # Persona + MoodConfig models, YAML loader
├── llm/
│   ├── prompts.py         # instruction text, persona prompt builder
│   └── client.py          # the ONLY module that imports ollama
├── engine.py          # take_turn(npc_id, text) -> TurnResponse
├── sim/
│   ├── repl.py            # chat with an NPC in the terminal
│   └── scripted.py        # repeated scripted conversations, logged
├── personas/*.yaml
├── saves/             # per-NPC state JSON
├── logs/              # JSONL turn logs
├── tests/
└── game/              # pygame (later)
```

The MVP starts smaller (a few files) and grows into this layout.

---

## Getting started

> Setup steps are provisional while the MVP is being built.

```bash
# 1. Install Ollama (https://ollama.com) and pull a model
ollama pull ministral-3:8b

# 2. Install Python dependencies
pip install ollama pydantic pyyaml pandas pytest

# 3. Chat with an NPC in the terminal
python main.py

# 4. Run the unit tests (no Ollama needed)
pytest tests/
```

---

## Roadmap

Full task list with "done when" checks: see `BACKLOG.md`.

**Tier 0 — MVP core loop** ⬅ *current*
- [ ] Tone classification before reply (structured output)
- [ ] Mood value, weights, clamp (−10..10)
- [ ] Mood bands given to the LLM in words (angry / neutral / friendly)
- [ ] `NPCState` + engine-owned registry (independent mood per NPC)
- [ ] Save/load
- [ ] Clean module structure (only `llm` imports Ollama)
- [ ] Terminal REPL with a debug line (tone | mood | band before → after)

**Tier 1 — Gradual and measurable**
- [ ] Decay toward baseline · JSONL turn logging · scripted conversation runner
- [ ] Persona YAML mood config with validation · parse-failure retry/fallback
- [ ] Hysteresis bands (if flicker appears) · mood before/after in responses

**Tier 2 — Game integration**
- [ ] `player_act` enum + game adapter · actions gated on mood · mood-based shop prices
- [ ] Emotes · game snapshot in the prompt · mood persisting across conversations

**Tier 3 — Optional / experiments**
- [ ] Dominance label · trend hint · reasoning field · two-call mode
- [ ] Long-term disposition (SQLite) · game-time decay · pygame interface

---

## Evaluation plan

- **Unit tests** — band logic, clamping, decay, save/load, config validation (no LLM needed)
- **Integration tests** — `take_turn()` with a fake model client returning canned (and broken) JSON
- **Scripted conversations** — repeated insults, recovery, alternating insult/apology vs a **stateless baseline**
- **Classification accuracy** — 60+ hand-labelled player lines, including sarcasm and mixed messages
- **Mood-congruent bias** — does the current mood skew how the model labels the player?
- **Tone consistency** — does the reply's tone match the mood band? (blind judge)
- **Robustness** — jailbreaks, meta questions ("are you an AI?"), anachronisms, over-acting, long-conversation drift
- **Ablations** — one-call vs two-call, with/without reasoning field, prompt input formats

Test definitions: see `test_suite_plan.md`.

---

## Background reading

The design draws on work including PANGeA, *Slice of Life*, Deflanderization, SIBP (bartering), TimeChara (knowledge boundaries), RoleBreak (role-breaking) and persona-consistency studies.

---

## Status and licence

🚧 **In progress** — final year project, not ready for use outside development.
Licence: *to be decided.*
