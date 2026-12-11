# Feature Backlog

This is the canonical backlog for **cross-cutting product features**: things that change what the game *is* rather than what one level does. Per-level and per-world puzzle mechanics live in [`docs/level-design/MECHANIC_BACKLOG.md`](level-design/MECHANIC_BACKLOG.md); work on any item here follows [`AGENTS.md`](../AGENTS.md).

The active roadmap contains proposed work; implemented work is grouped separately below. Use **Implemented (verification pending)** when the planned runtime scope is present in code and regression coverage has been added, but automated suites and/or browser acceptance have not yet been completed. A level, doc or UI may depend on an item only after the feature has a tested runtime implementation and this file is updated to match shipped behaviour.

## Why these features

The game already has a strong base: a data-driven puzzle runtime, sonar as a core verb, runtime-synthesized audio, seven realms, a secret echo campaign, co-op and an Expedition Atlas. What it lacks is a signature that says "you are an orca". Most of its verbs (swim, shoot, interact) are generic; the ideas here make sound, the surface of the sea and curiosity part of how it plays.

## How to use this file (agents)

1. Pick an item whose status is **Ready** or **Proposed**. Check open pull requests first so work is not duplicated.
2. Open an issue or PR that names the item ID (for example `F-01`) and set its status to **In progress** in this file, with the PR link.
3. Build the **first slice** listed for the item before anything else. Ship slices, not whole features.
4. Meet the cross-cutting rules below and the item's acceptance criteria.
5. In the same PR, update this file, the owning API doc, `docs/level-design/PUZZLE_RUNTIME.md` if puzzles are involved, and `project/architecture/INTEGRATION_STATUS.md`.
6. Mark an item **Implemented (verification pending)** when the planned runtime scope is implemented and regression coverage is present, but tests/build/browser acceptance have not all been verified. Mark it **Done** only when code, tests, save/restore, feedback (visual **and** audio), and a recorded browser check are complete.

### Status and sizing

| Status | Meaning |
|---|---|
| Proposed | Idea written up; needs a design review before work starts |
| Ready | Design agreed; first slice can start |
| In progress | Work is underway; planned runtime scope is incomplete |
| Implemented (verification pending) | Planned runtime scope and regression coverage are present; automated and/or browser verification remains outstanding |
| Done | Merged and verified in a browser |
| Parked | Deliberately postponed (record why) |

Effort: **S** about 1 to 3 days, **M** about 1 to 2 weeks, **L** more than 2 weeks, split into slices.

## Cross-cutting rules for every feature

- **Data-driven first.** New behaviour belongs in a generic primitive configured from data (`puzzle-data.js`, manifests, registries), never in level-number checks.
- **Deterministic.** Use the injected seeded RNG and the fixed sub-step simulation; no wall-clock time in gameplay logic. Tests must be repeatable.
- **Save/restore.** Any runtime state that must persist is serialized, validated (types, finite numbers, bounded sizes, known IDs), restored with safe defaults for older saves, and covered by round-trip and invalid-snapshot tests.
- **Co-op.** State is per player unless explicitly shared. Solo play must always be able to finish the game.
- **Solvable and safe.** New mandatory mechanics are taught in a safe space before hazards or boss combat. No unwinnable states; recovery paths must exist.
- **Accessible.** Nothing relies on colour or sound alone. Every new audio cue needs a visual equivalent, and every new visual cue a non-colour cue (shape, motion or text).
- **Original and offline.** All audio is synthesized at runtime, all art and text is original, nothing is fetched at runtime.
- **Performance.** Bounded entity, voice, particle and array sizes; no per-frame allocations in hot paths where avoidable.
- **Docs.** Update the relevant `docs/*_API.md` and the player guide in the README when behaviour is player-visible.

## Active feature roadmap

Only unimplemented cross-cutting features belong in this table.

| ID | Feature | Priority | Effort | Status | Depends on |
|---|---|---|---|---|---|
| F-05 | The Surface (breach, spyhop, breath) | P2 | L | Proposed | Dynamic water level, physics, camera |
| F-06 | Ecosystem puzzles | P2 | M–L | In progress ([PR #98](https://github.com/arminkazim7/orcagame/pull/98)) | Creature cooperation, schools, F-01 |


## Implemented features (verification pending)

These features have runtime implementations and regression coverage. They remain here until the automated suites, build and browser/save-load acceptance gates are recorded; none is marked Done yet.

| ID | Feature | Priority | Effort | Implementation record | Remaining verification |
|---|---|---|---|---|---|
| F-01 | Orca Voice (call and response) | P1 | M | [whistle #47](https://github.com/testuserforme123777-byte/orcagame/pull/47), [low-pulse #48](https://github.com/testuserforme123777-byte/orcagame/pull/48), [contact-call #49](https://github.com/testuserforme123777-byte/orcagame/pull/49), [small-fish response #66](https://github.com/testuserforme123777-byte/orcagame/pull/66) | Full automated verification and browser/co-op acceptance |
| F-02 | Adaptive level song | P1 | S–M | [all 21 campaign levels and seven Echo Trials #92](https://github.com/arminkazim7/orcagame/pull/92) | Automated verification and browser audio acceptance |
| F-03 | Sound radar (spatial sonar and captions) | P1 | S–M | [implementation #51–#53](https://github.com/testuserforme123777-byte/orcagame/pull/53) | Automated verification and Levels 7–9 browser/accessibility/co-op acceptance |
| F-04 | Expedition Journal (scan to log species) | P1 | S–M | [first slice #57](https://github.com/testuserforme123777-byte/orcagame/pull/57), [22-entry catalogue #58](https://github.com/testuserforme123777-byte/orcagame/pull/58), [realm progress and crests #59](https://github.com/testuserforme123777-byte/orcagame/pull/59) | Automated verification and browser/save-load/content acceptance |
| F-07 | Tide Trials (generated daily puzzles) | P3 | L | Authored solver [#95](https://github.com/arminkazim7/orcagame/pull/95); deterministic UTC daily templates, three tiers, layout/solution validation, share codes and playable menu/runtime integration in this implementation | Automated test/check/build, authored-catalogue solver run and browser/co-op acceptance |

---
---

## Implemented feature details

The detailed implementation notes below document the five entries in the implemented section above. Their status remains verification pending.

### F-01 Orca Voice (call and response)

**Status (2026-12-07).** Implemented (verification pending) — [PR #47](https://github.com/testuserforme123777-byte/orcagame/pull/47) added whistle and resonant listeners; [PR #48](https://github.com/testuserforme123777-byte/orcagame/pull/48) added low-pulse input; [PR #49](https://github.com/testuserforme123777-byte/orcagame/pull/49) added contact-call partner response and companion rallying; [PR #61](https://github.com/testuserforme123777-byte/orcagame/pull/61) added transient whistle attraction for the Anemone Gardens glowfish school. The integrated runtime also has timed two-player harmony gates with authored solo fallbacks. [PR #66](https://github.com/testuserforme123777-byte/orcagame/pull/66) adds the missing non-damaging low-pulse response for nearby small fish. Automated verification and browser acceptance remain outstanding.

**Summary.** The player can sing short calls. Devices, creatures and some enemies respond to them, and in co-op two players can harmonize.

**Player experience.** Press a call input and the orca emits a visible ring plus a synthesized sound. A resonant crystal rings back, a glowfish school gathers, a heavy stone door shudders. Two players singing two different calls within a short window open a harmony gate.

**Why it fits.** Real orcas communicate with pod-specific calls. Sonar already proves that sound is a core verb here; this makes sound an *input*, not just a scan.

**v1 scope.** Three calls only: **low pulse** (wakes heavy devices, nudges small enemies), **whistle** (resonates crystals, calls friendly schools), **contact call** (rallies companions and the partner). Sonar stays as it is. One new device capability and one demo room.

**Out of scope for v1.** Free-form melody input, microphone input, procedural call variation, per-species voices.

**Builds on.** `src/audio/AudioManager.js`; the sonar reveal pattern in `src/worlds/PuzzleSystem.js` (range check, then response); schools in `PuzzleSystem`; the shared event bus.

**Design sketch.**
- New input actions `callPulse`, `callWhistle`, `callContact` per player (check `src/main.js` key tables so the keys do not clash; add a touch button; P2 needs its own keys).
- Event `player.call { playerIndex, call, x, y }` on the bus.
- Device and school fields, validated at `start()` like the other device options: devices use `listensTo`, `callRadius` and `cooldownMs`; schools use `listensTo: ['whistle']`, `callRadius` and a bounded temporary-follow duration. Data-authored `harmonyGates` require two distinct players to make two distinct calls within `windowMs`; an authored solo fallback device opens the same optional output when only one player is active.
- `AudioManager.playCall(callId, { pan, pitch })` synthesized from the existing oscillator helpers; a short response chime on a hit.
- Visual: an expanding ring per call with a different shape per call (circle, double ring, dotted ring) and a short caption.

**Save, co-op, accessibility.** No new persistent state in v1 (all calls unlocked; device states already save). Calls are per player; harmony uses the two players' calls inside the window. Every response has a visual and audio cue; solo can open harmony gates only if an authored solo alternative exists.

**Tests.** Call range and cooldown; listener filtering; harmony window success and timeout; co-op independence; invalid `listensTo` / `callRadius` definitions throw with the device ID; audio call does not throw when audio is locked or disabled.

**Acceptance.** Three calls work and are audible and visible; one authored room demonstrates each response; solo and co-op both solvable; docs (`AUDIO_API.md`, `PUZZLE_RUNTIME.md`) updated; browser check recorded.

**Risks and questions.** Key layout on one keyboard for two players; avoid making calls a second sonar; tune cooldowns so calls cannot be spammed through a puzzle.

**Implementation.** All three calls are wired for solo and co-op keyboard/touch input with distinct shape-coded call rings and synthesized audio. Whistle activates validated resonant listeners and temporarily attracts the nearest authored glowfish school; low pulse now briefly nudges nearby small fish without damage; contact call rallies companions and produces a one-way partner response. Data-authored harmony gates require two distinct players to make two different calls within the configured window, with an optional authored solo fallback. Regression coverage exists for input mapping, listeners, school attraction, partner response, harmony timing/fallback and low-pulse enemy filtering. Remaining: run automated suites/check/build and complete browser acceptance for all call responses and co-op behavior.

---

### F-02 Adaptive level song

**Status (2026-12-07).** Implemented (verification pending) — authored adaptive motifs now cover all 21 campaign levels and all seven Echo Trials. Coral Coast levels 1–3 retain hand-authored phrases; Levels 4–21 derive bounded note sequences from each puzzle's required-device order and realm scale; each Echo has its own realm-scale remix mapped to its bonus puzzle's required devices. Solved required devices add notes over the existing gameplay or Echo track; puzzle completion schedules a short cadence. Motif progress and completion are reconstructed from restored puzzle states (no new save field), without replaying an earned cadence, and displayed as non-colour HUD pips. Regression coverage validates all 28 motif definitions, Echo-track scheduling, movable-device target entry/exit, completion cadence, Convergence isolation and restore reconstruction. Automated suites/check/build and browser audio acceptance remain outstanding.

**Summary.** Each level has a short motif. Every solved device adds a note or stem, and finishing the puzzle completes the motif. Echo stages get remixes.

**Builds on.** The music scheduler in `AudioManager`; `puzzle.deviceChanged` and `puzzle.completed` events. Pairs naturally with F-01 (calls can echo the motif).

**Design sketch.**
- Data file `src/audio/level-motifs.js`: per level, a tempo and an ordered list of authored notes keyed by required device ID. The initial slice covered Coral Coast levels 1–3; the current implementation extends to the full campaign and seven Echo Trials.
- `AudioManager.setLevelMotif(level, solvedDeviceIds)` rebuilds bounded note layers; `completeLevelMotif()` schedules the completion cadence.
- On load or restore, layers are rebuilt from the saved puzzle states (no extra save field).

**Accessibility.** Optional visual progress cue (HUD pips) so progress is not audio-only; music toggle still silences everything.

**Tests.** Layers follow device states; restore rebuilds layers; no duplicate schedulers after repeated events; bounded voice count; pause and resume keep layers consistent.

**Acceptance.** All 21 levels and the seven echo remixes have authored motifs; completing a puzzle sounds finished; no audio glitches after pause, restore or level change. All 21 campaign motifs and seven Echo remixes are now authored; automated verification and browser acceptance remain.

**Risks.** Voice budget on low-end devices; keep motifs short and the stem count small.

**First slice.** Motif support for one world (Coral Coast), driven only by device states.

---

### F-03 Sound radar (spatial sonar and captions)

**Summary.** Sonar pings and key cues are positional: stereo-panned toward their source, with matching visual markers and optional captions, so puzzles can be solved by ear, by eye, or both.

**Builds on.** `AudioManager` (add a stereo panner per cue), `puzzle.sonar` events, `UIManager` HUD and settings.

**Design sketch.**
- `playSound(id, { pan, gain })` with pan computed from the cue's horizontal position relative to the player (clamped, smoothed).
- On a sonar pulse, one panned tick per revealed device, spaced slightly so several are distinguishable; a visual edge indicator toward off-screen devices.
- Settings: **Captions** (short text such as "Echo: right, close"), **Sound radar** on/off, both stored with the other settings.

**Accessibility.** This is an accessibility feature in itself. Check against the "no cue by sound or colour alone" rule; test with sound off and with a colour-blind simulation.

**Tests.** Pan maths (left, right, centre, clamp); one cue per revealed device; settings persist; nothing plays when sound is disabled.

**Acceptance.** All sonar-revealed devices are locatable by sound alone and by sight alone; settings are in the UI; docs updated.

**Implementation merged.** [PR #51](https://github.com/testuserforme123777-byte/orcagame/pull/51) added panned sonar ticks; [PR #52](https://github.com/testuserforme123777-byte/orcagame/pull/52) added edge-clamped indicators; [PR #53](https://github.com/testuserforme123777-byte/orcagame/pull/53) added optional direction/distance captions, independent Sound Radar and Sonar captions settings, and portable-save persistence (older saves default both on).

**Integration coverage added.** `tests/integration/sound-radar.test.mjs` exercises the real `createGameRuntime()` event path with a deterministic Web Audio stub: left/right pan, one return per event, Sound Radar off while captions stay on, captions off while radar stays on, and captions while effects are muted. Existing tests cover panner clamping, edge-marker geometry, caption wording, settings UI and portable-save migration.

**Remaining acceptance.** Record real-browser checks in Levels 7–9, including headphones/stereo direction, sound-effects-off, Sound Radar-off, captions-only, co-op sonar from both player positions, and a colour-independent visual check. Run the focused and full automated suites, `npm run check` and `npm run build` on the merged implementation. Keep F-03 Implemented (verification pending) until these checks pass; merged code alone is not the Done criterion.

---

### F-04 Expedition Journal (scan to log species)

**Status (2026-12-07).** Implemented (verification pending) — the 22-entry catalogue covers all 15 regular enemy types and seven campaign guardians. The Atlas now shows per-realm discovery progress and awards a visual pod-marking crest when every entry in a realm is logged. Rewards are derived from the existing saved discovery IDs, so no save migration is needed. A source/content audit has corrected several species-specific references and made fantasy realm grouping explicit; browser acceptance remains outstanding.

**Summary.** Sonar-scanning a creature logs it in the Expedition Atlas with a short, accurate fact. Completed pages unlock cosmetic rewards such as pod markings.

**Player experience.** Pulse sonar near a fish and a "Species logged" card appears. The journal shows each realm's creatures, seen or still unknown, with short facts about real orca pods, dialects and deep-sea life.

**Builds on.** The Expedition Atlas in `src/ui/UIManager.js`, badges and profile in the save, sonar events, the enemy and boss tables in `src/enemies/`.

**Design sketch.**
- Data file `src/progression/species.js` (or similar): `id`, `name`, `realm`, `source` (enemy type, boss ID or authored ambient creature), `fact` (original wording), `scanRange`.
- A scan resolver listens for sonar pulses and logs the nearest unlogged creature in range; emits `journal.speciesLogged { id }`.
- Save: `profile.journal.species` as a bounded array of known IDs, validated on load and defaulting to empty for older saves.
- UI: a Journal tab in the Atlas with locked silhouettes, logged entries and per-realm completion.
- Co-op: the journal is shared.

**Content rule.** Every fact must be **accurate and original**; record a source in the PR description. Keep each to one or two sentences.

**Tests.** Scan range and nearest selection; no duplicate logs; save round trip and old-save default; invalid IDs rejected; every species maps to a real enemy or boss; UI renders locked and unlocked states.

**Acceptance.** All 15 enemy types and 7 guardians have entries; scanning works in solo and co-op; the Journal appears in the Atlas; facts reviewed.

**First slice (PR #57).** Three Coral Coast entries, rising-edge sonar, nearest-target resolution, shared co-op discoveries, portable-save validation and the first Journal screen.

**Catalogue expansion (this PR).** All 15 regular enemy types now map to one Journal entry; all seven campaign guardians can be scanned during their active encounter. The Journal groups all 22 entries across the seven realms and exposes source links for zoological notes. Content audit slice: verified and corrected species-specific notes and references for reef butterflyfish, gray snapper, clownfish, moray eel, swordfish, great barracuda and crab locomotion; dead NOAA crab URL replaced with a peer-reviewed eLife reference. The Journal now clarifies that fantasy realm labels are adventure groupings rather than natural-habitat claims. Remaining: review the other notes and complete solo/co-op/save-load browser acceptance, then run the automated test/check/build suites. Per-realm progress and visual pod-marking crests are implemented.

---

## Proposed feature details

### F-05 The Surface (breach, spyhop, breath)

**Summary.** Add a water surface with air above it. The orca can breach (leap out to cross gaps and smash ice from below), spyhop (lift the head to look ahead) and, under ice shelves, must reach air holes to breathe.

**Why it fits.** Real orcas breach, spyhop and breathe at the surface. It also gives the Arctic realm a defining rule and adds vertical variety to every world.

**Builds on.** The dynamic water-level work in `MECHANIC_BACKLOG.md` (water volumes, player buoyancy), `src/player/OrcaPhysics.js`, camera and `LevelRenderer.js`, the ice worlds. Needs a design pass with the water-level owner first to avoid two systems.

**Design sketch.**
- Per-level `surface: { y, airZone }` plus optional `iceCover: [{ x, w }]` and `airHoles`.
- Physics: above the surface, a brief ballistic arc using speed carried out of the water; breach needs a minimum upward speed.
- Spyhop: hold near the surface to raise the camera look-ahead for a short time.
- Breath: a per-player meter only under ice cover, refilled at air holes. It warns early, drains slowly and gives a grace period; no instant failure.
- Share a generic "survival zone" primitive with the Hadal crush-depth proposal (see Appendix A).

**Save, co-op.** Breath is per player and part of the player save fields (add to the `SaveManager` allow-list with validation and a default for old saves).

**Tests.** Surface crossing and ballistic arc; breach threshold; breath drain, refill and grace; no stuck-in-air states; save round trip; co-op independence.

**Acceptance.** Breach and spyhop work in at least one level of each of two worlds; breath works under ice; all recoverable; browser check including camera.

**Risks.** Large cross-cutting change to physics and camera; plan slices carefully and keep it behind per-level data so unchanged levels are unaffected.

**First slice.** A surface line, breach and spyhop in one Coral Coast level, no breath yet.

---

### F-06 Ecosystem puzzles

**Status (2026-12-11).** In progress — [first gameplay slice PR #98](https://github.com/arminkazim7/orcagame/pull/98) adds an optional Anemone Gardens route where a nearby whistle attracts the glowfish school onto a creature-only latching pressure plate, opening a hidden grotto gate. [Shared field semantics](../project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md), [predator/prey rules](../project/architecture/handoffs/F06_PREDATOR_PREY_SPEC.md) and [Python integration boundaries](../project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md) are specified. The pure Python The JavaScript and Python pure evaluators are merged. The current runtime slice integrates optional ecosystem-field acceleration into tagged PuzzleSystem schools while preserving route/whistle steering, speed caps, obstacle checks and recovery. Authored campaign field instances, playable flee-light behavior, predator/prey simulation and end-to-end cross-runtime parity remain outstanding.

**Summary.** Creatures follow simple rules (follow a song, flee light, eat smaller fish), and puzzles emerge from those behaviours.

**Builds on.** Schools and creature cooperation in `PuzzleSystem`, enemy AI, F-01 (songs as attractors), light sources.

**Design sketch.** A data-authored field set per creature kind (`attract`, `repel`, `lure`, `flee_light`) with explicit response tags, bounded world-space radii/falloff, source gating, optional solid-geometry occlusion and deterministic vector composition. Fields contribute acceleration only; species steering, speed limits and collision remain authoritative. Add explicit predator-to-prey relationships separately from environmental steering. Authored exclusion zones and recovery prevent creatures from becoming permanently stuck or scattered. See the shared field and predator/prey contracts linked above.

**Tests.** Attractor and repeller response; bounds; recovery; deterministic snapshots; no hard requirement in co-op.

**First slice.** One level where a school follows a call to open a gate.

---

### F-07 Tide Trials (generated daily puzzles)

**Status (2026-12-07).** Implemented (verification pending) — the authored-puzzle solver and catalogue regression test are in [PR #95](https://github.com/arminkazim7/orcagame/pull/95). The daily feature now includes deterministic UTC seeding, three solver-proven difficulty tiers, seven realm themes, generated-layout validation, bounded solution-length rejection, seed+tier share codes, a playable Tide Trials menu/arena and completion/share-code feedback. The owning API and generation rules are documented in docs/level-design/TIDE_TRIALS_API.md and docs/level-design/PUZZLE_SOLVER.md. Automated suites, build and browser acceptance remain outstanding.

**Summary.** Tide Trials composes compact puzzles from existing PuzzleSystem primitives and proves each candidate solvable before presenting it as a daily challenge.

**Daily identity.** The UTC calendar date is hashed into a stable unsigned 32-bit seed. Each tier derives its own deterministic random stream from that seed. The generator does not depend on local timezone, a remote service or Math.random.

**Templates and difficulty.** Three data-authored templates are composed from existing devices: Easy uses a prerequisite switch and lantern; Medium uses two ordered resonators and a sequence gate; Hard pushes one core through two persistent cradles, then activates a separate echo switch before opening the gate. Realm and bounded placement variants are selected deterministically across the seven campaign realms.

**Solvability and layout safety.** Every candidate must pass validateTideTrialLayout and solvePuzzle. Easy accepts 2–5 solver actions, Medium 3–7 and Hard 3–9. Candidates outside the bounds, invalid layouts and unproven puzzles throw instead of being offered. The current generator uses a compact fixed arena with no hazards; validation rejects future hazard/device intersections and unsupported start/exit placements.

**Share codes.** Codes contain a format version, unsigned seed and tier. Re-entering a code reconstructs the same realm, template variant, puzzle, layout and solver plan offline. No server is required.

**Player access.** Tide Trials is available from the main menu. The screen offers all three daily tiers and a share-code entry field. Challenges launch in a separate arena and do not alter campaign progression or portable campaign saves. Completion displays the code for sharing.

**Tests added.** Reproducible UTC seed and daily set; UTC boundary handling; all-tier solver plans and action bounds; share-code round trips; explicit-seed stability; unsafe geometry rejection; invalid date/tier/seed/code handling. The authored-catalogue test continues to cover 21 campaign puzzles, seven Echo Trials and The Convergence.

**Verification still required.** Run the repository Node test suite, syntax checks and standalone build; inspect the exact GitHub Actions run; manually play all three tiers, including a shared code and co-op, and record browser acceptance. Do not mark F-07 Done until those checks pass.
 
---

## Per-world mechanic proposals

Per-world mechanic proposals are maintained in the canonical [mechanic backlog](level-design/MECHANIC_BACKLOG.md), including the outstanding Sentinel Beams, Bioluminescence, Anchor and Slingshot, Breath/Survival Zones, Crush Depth/Pressure Domes and Norn's Shade proposals. Seedshot (W-1) has moved into the implemented mechanics section there.

## Appendix B: dependency map

```
F-03 Sound radar ─┐
F-01 Orca Voice ──┼─> F-02 Adaptive song
                  └─> F-06 Ecosystem puzzles
F-04 Journal  (independent; uses sonar)
F-07 Tide Trials  (needs a puzzle solver; independent otherwise)
F-05 The Surface <─ dynamic water level (MECHANIC_BACKLOG)  ─> W-5, W-6 survival zones
```

## Governance

- Keep this file as the source of truth for cross-cutting feature implementation status.
- Do not mark an item implemented because a document or level references it; require the planned runtime scope and regression coverage.
- Use **Implemented (verification pending)** while automated suites/build and/or browser acceptance remain outstanding. Reserve **Done** for code, tests, save/restore, visible and audio feedback, and a recorded browser check that are all complete.
- Prefer small, generic, data-driven primitives with strict definition validation.
- Update this file, the owning API doc and `project/architecture/INTEGRATION_STATUS.md` in the same PR as the work.
- New mandatory mechanics must be taught in a safe space before they are combined with hazards or boss combat.