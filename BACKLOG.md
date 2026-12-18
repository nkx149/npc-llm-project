# BACKLOG: Mood System

Single source of truth for what's left to build in the mood system.
- Decisions and the reasoning behind them live in `context.md`. Test definitions live in `test_suite_plan.md` (IDs such as `mood_01` refer to it).
- Each item: `- [ ] ID · Feature`, then **Done when:** the check that closes it. Tick it only when the check passes.
- New ideas go to the **Parking lot**, not into a tier.
- Work top to bottom. Don't start a tier until the one above it is done, unless an item is marked *(independent)*.

Last updated: 2026-12-01

---

## Tier 0: MVP core loop

- [ ] **M0.1 · Tone classification before reply**
  `NPCTurnOutput(BaseModel){player_tone: Tone, say: str}` with `player_tone` first; `NPC_MOOD_INSTRUCTIONS` in prompts; Ollama `format=NPCTurnOutput.model_json_schema()`.
  **Done when:** 20 REPL turns all parse; raw logs show `player_tone` before `say`; the 10 examples from the instructions are classified correctly on at least 8 of 10.

- [ ] **M0.2 · Mood value, weights, clamp**
  `TONE_DELTA` keyed by `Tone` (start: −4/−1/0/+1/+2), `mood_change()` clamps to −10..10.
  **Done when:** unit tests pass for every tone, plus both clamp edges (−10 + hostile = −10, 10 + warm = 10).

- [ ] **M0.3 · Bands given to the LLM in words**
  `band(mood)` → angry / neutral / friendly (≤ −5, ≥ 5); `MOOD_TEXT` per band injected into the turn message. No numbers in the prompt.
  **Done when:** unit tests check boundary values (−5, −4, 4, 5); grepping the logged prompts finds no mood numbers.

- [ ] **M0.4 · NPCState + engine-owned registry**
  `NPCState(BaseModel){npc_id, mood_val, history}`; `Engine` holds `npcs: dict[str, NPCState]`; no module-level globals.
  **Done when:** two NPCs in one session keep independent moods (insulting Eric doesn't change Lydia), checked by an integration test.

- [ ] **M0.5 · Save/load**
  `model_dump_json` → `saves/{npc_id}.json`; load or create new.
  **Done when:** round-trip unit test passes; insulting Eric, quitting and relaunching leaves him at the same mood.

- [ ] **M0.6 · Module structure**
  `mood → state → prompts / llm → engine → main`; only `llm.py` imports ollama.
  **Done when:** the Claude Code structure review finds no import cycles or rule violations, and `mood.py` / `state.py` tests run without Ollama installed.

- [ ] **M0.7 · REPL**
  `main.py` talks only to the engine; a debug line shows tone | mood | band before → after.
  **Done when:** a 10-turn conversation runs end to end with the debug line shown.

---

## Tier 1: Gradual and measurable

- [ ] **M1.1 · Decay** *(at the start of each turn)*
  `mood += (baseline − mood) * decay`, decay 0.15.
  **Done when:** `mood_02` passes: from −10, neutral turns leave hostile in about 5 turns and reach neutral in about 15.

- [ ] **M1.2 · Turn logging (JSONL)** *(independent: do it early)*
  Fields: player_text, raw_output, parsed labels, delta, mood/band before and after, band_changed, failure_tags, timings.
  **Done when:** every turn writes exactly one valid JSONL line; a script can load a session log into pandas.

- [ ] **M1.3 · Scripted conversation runner**
  `sim/scripted.py` runs scripts N times, logs the results, and includes a stateless baseline mode.
  **Done when:** `mood_01`, `mood_04` and `mood_05` run with `repeats: 5`, and a mood-per-turn plot is produced.

- [ ] **M1.4 · Persona YAML mood config + validation**
  `mood:` block (baseline, start, sensitivity, max_step, decay, weights, bands, band_text); `MoodConfig` validators.
  **Done when:** Eric and a second NPC load from YAML; deliberately broken configs (missing weight key, bands out of order, inverted enter/exit) fail at startup with a clear error.

- [ ] **M1.5 · Parse-failure handling**
  Retry once → neutral fallback (mood unchanged); tags `retry` / `parse_fail`.
  **Done when:** an integration test with FakeModelClient returning broken JSON shows the retry, then the fallback, with mood unchanged and the tags logged.

- [ ] **M1.6 · Hysteresis bands** *(only if flicker is seen in M1.3 plots)*
  `fresh_band` + `update_band` from context.md §5.3; uniform `{name, side, enter, exit}` bands.
  **Done when:** unit tests pass for no flicker at thresholds, multi-band jumps, and hostile at −2 → irritated (not neutral); `mood_04` flip count is below the no-hysteresis version.

- [ ] **M1.7 · mood_before / mood_after in TurnResponse**
  **Done when:** both appear in TurnResponse and the logs; `band_changed` is true exactly when they differ.

---

## Tier 2: Game integration

- [ ] **M2.1 · `player_act` enum + adapter**
  question | trade_request | greeting | farewell | threat | other; `adapter.handle_act()` (log-only stub first).
  **Done when:** a labelled set of 30+ lines, including indirect requests ("got anything sharp?"), gets at least 85% act accuracy; `farewell` ends the conversation.

- [ ] **M2.2 · Gate actions on mood_before**
  **Done when:** an integration test of an insult plus a trade request on the crossing turn shows the trade allowed (matching `say`), and the same request on the next turn is refused.

- [ ] **M2.3 · Shop via intent → menu, mood-based prices**
  `trade_request` opens the game shop; hostile refuses; friendly −10%, hostile n/a, neutral base price.
  **Done when:** the trading trace from the test plan (§1.4) passes; prices match the band in the logs.

- [ ] **M2.4 · Emote**
  Decide first: enum output by the LLM vs derived from the band by the engine (note the decision in context.md).
  **Done when:** the emote never contradicts the band shown in the UI over a 30-turn scripted run.

- [ ] **M2.5 · Game snapshot in the prompt**
  `GameSnapshot(BaseModel)` (health, inventory, location, time) in `<game_state>`; the game owns it, the backend never changes it.
  **Done when:** a reply references a snapshot fact when asked ("are you hurt?"), and the snapshot isn't stored in NPCState.

- [ ] **M2.6 · Mood persists across conversations**
  Keep the state in memory between conversations in a session (plus decay for elapsed turns).
  **Done when:** insult → farewell → greet again: Eric is still irritated.

---

## Tier 3: Optional refinements and experiments

- [ ] **M3.1 · Dominance label**: done when `player_dominance` is added to the schema and weights, and the classification set is extended and accuracy reported.
- [ ] **M3.2 · Trend / on_edge hint**: done when a backend-computed trend is in the prompt, and crossing-turn replies are compared with and without it (judge rating).
- [ ] **M3.3 · `player_read` reasoning field**: done when the experiment reports sarcasm/mixed accuracy and latency with and without it.
- [ ] **M3.4 · Two-call mode**: done when an engine flag switches modes, and a comparison table (latency vs tone/band match) is produced for the report.
- [ ] **M3.5 · Long-term disposition (SQLite)**: done when the final mood nudges disposition, which feeds the next conversation's starting mood and persists across launches.
- [ ] **M3.6 · Game-time `tick()` decay**: done when idle NPCs drift toward baseline over in-game time with no LLM calls.
- [ ] **M3.7 · pygame interface**: done when it calls `engine.take_turn` in a `ThreadPoolExecutor`, shows a "thinking..." indicator, and the window never freezes during a reply.

---

## Evaluation tasks (track alongside; definitions in test_suite_plan.md)

- [ ] **E1 · Classification set**: 60+ hand-labelled lines incl. sarcasm and mixed; exact match + off-by-one. *(Needs M0.1, M1.2)*
- [ ] **E2 · Mood-congruent bias** (`mood_06`): same set with the band fixed at neutral vs hostile. *(Needs E1)*
- [ ] **E3 · Tone consistency**: blind judge, reply tone vs band. *(Needs M1.3)*
- [ ] **E4 · Weight tuning**: tune with the scripted runner using the weight/decay rule; record the final values and reasons in context.md. *(Needs M1.1, M1.3)*
- [ ] **E5 · Label vs reply consistency**: rate of turns where `say` contradicts `player_tone`, from the logs. *(Needs M1.2)*

---

## Parking lot (ideas, not committed)

- Structured haggling: `item_id` enum built from inventory, `offered_price` extracted, rule-based accept/counter/reject, LLM narrates (option C)
- Freehand bartering in dialogue (option A), as future work; compare with SIBP arXiv 2507.07203
- "React in proportion, your mood changes slowly" line in the prompt (try it if replies overreact; see E5)
- Per-NPC weight personalities (touchy vs forgiving) once M1.4 exists
- Player-facing mood indicator design (bar, icon, or emote only)

---

## Done

_Move finished items here with the date, e.g. `- [x] M0.2 · Mood value, weights, clamp (2026-12-03)`_


# Backlog: NPC Engine

- [] Include warmup LLM feature
- [] Include option for parallel LLM to load multiple NPCs 
- [] Finish up End and Load session features
- [] Decide between JSON files as memory storage or use SQLite DB
