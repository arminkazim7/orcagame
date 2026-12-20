# Backlogs (features, mechanics and remaining gameplay work)

> Consolidated on 2026-12-20 from 3 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

> **Verification snapshot (2026-12-20).** The latest recorded Pygame test report was generated from commit `336de65020254ccbe16f898f41d0cf7f50ca7a39`: 1,778 tests, 1,753 passed, 16 failed and 9 skipped (`Result: FAIL`). See [`test-reports/REPORT.md`](../test-reports/REPORT.md). The failures include campaign/editor layout regressions and native profile/copy-paste or keyboard traversal assertions. The exact GitHub Actions run and a real-browser/acceptance report have not been recorded, so no backlog item is promoted to **Done** from this snapshot.

## Contents

- [Feature Backlog](#feature-backlog) — `docs/FEATURE_BACKLOG.md`
- [New Mechanics Backlog](#new-mechanics-backlog) — `docs/level-design/MECHANIC_BACKLOG.md`
- [Remaining Gameplay Work](#remaining-gameplay-work) — `docs/project/REMAINING_GAMEPLAY_WORK.md`

---

## Feature Backlog

*Source: `docs/FEATURE_BACKLOG.md`*

This is the canonical backlog for **cross-cutting product features**: things that change what the game *is* rather than what one level does. Per-level and per-world puzzle mechanics live in [New Mechanics Backlog](#new-mechanics-backlog); work on any item here follows [`AGENTS.md`](legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md).

The active roadmap contains proposed work; implemented work is grouped separately below. Use **Implemented (verification pending)** when the planned runtime scope is present in code and regression coverage has been added, but automated suites and/or browser acceptance have not yet been completed. A level, doc or UI may depend on an item only after the feature has a tested runtime implementation and this file is updated to match shipped behaviour.

### Why these features

The game already has a strong base: a data-driven puzzle runtime, sonar as a core verb, runtime-synthesized audio, seven realms, a secret echo campaign, co-op and an Expedition Atlas. What it lacks is a signature that says "you are an orca". Most of its verbs (swim, shoot, interact) are generic; the ideas here make sound, the surface of the sea and curiosity part of how it plays.

### How to use this file (agents)

1. Pick an item whose status is **Ready** or **Proposed**. Check open pull requests first so work is not duplicated.
2. Open an issue or PR that names the item ID (for example `F-01`) and set its status to **In progress** in this file, with the PR link.
3. Build the **first slice** listed for the item before anything else. Ship slices, not whole features.
4. Meet the cross-cutting rules below and the item's acceptance criteria.
5. In the same PR, update this file, the owning API doc, `docs/level-design/PUZZLE_SYSTEMS.md` if puzzles are involved, and `docs/project/ARCHITECTURE.md`.
6. Mark an item **Implemented (verification pending)** when the planned runtime scope is implemented and regression coverage is present, but tests/build/browser acceptance have not all been verified. Mark it **Done** only when code, tests, save/restore, feedback (visual **and** audio), and a recorded browser check are complete.

#### Status and sizing

| Status | Meaning |
|---|---|
| Proposed | Idea written up; needs a design review before work starts |
| Ready | Design agreed; first slice can start |
| In progress | Work is underway; planned runtime scope is incomplete |
| Implemented (verification pending) | Planned runtime scope and regression coverage are present; automated and/or browser verification remains outstanding |
| Done | Merged and verified in a browser |
| Parked | Deliberately postponed (record why) |

Effort: **S** about 1 to 3 days, **M** about 1 to 2 weeks, **L** more than 2 weeks, split into slices.

### Cross-cutting rules for every feature

- **Data-driven first.** New behaviour belongs in a generic primitive configured from data (`puzzle-data.js`, manifests, registries), never in level-number checks.
- **Deterministic.** Use the injected seeded RNG and the fixed sub-step simulation; no wall-clock time in gameplay logic. Tests must be repeatable.
- **Save/restore.** Any runtime state that must persist is serialized, validated (types, finite numbers, bounded sizes, known IDs), restored with safe defaults for older saves, and covered by round-trip and invalid-snapshot tests.
- **Co-op.** State is per player unless explicitly shared. Solo play must always be able to finish the game.
- **Solvable and safe.** New mandatory mechanics are taught in a safe space before hazards or boss combat. No unwinnable states; recovery paths must exist.
- **Accessible.** Nothing relies on colour or sound alone. Every new audio cue needs a visual equivalent, and every new visual cue a non-colour cue (shape, motion or text).
- **Original and offline.** All audio is synthesized at runtime, all art and text is original, nothing is fetched at runtime.
- **Performance.** Bounded entity, voice, particle and array sizes; no per-frame allocations in hot paths where avoidable.
- **Docs.** Update the owning module's `AGENTS.md` API reference and the player guide in the README when behaviour is player-visible.

### Active feature roadmap

Only unimplemented cross-cutting features belong in this table.

| ID | Feature | Priority | Effort | Status | Depends on |
|---|---|---|---|---|---|
| F-05 | The Surface (breach, spyhop, breath) | P2 | L | Proposed | Dynamic water level, physics, camera |
| F-06 | Ecosystem puzzles | P2 | M–L | In progress ([PR #98](https://github.com/arminkazim7/orcagame/pull/98)) | Creature cooperation, schools, F-01 |


### Implemented features (verification pending)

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

### Implemented feature details

The detailed implementation notes below document the five entries in the implemented section above. Their status remains verification pending.

#### F-01 Orca Voice (call and response)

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

**Acceptance.** Three calls work and are audible and visible; one authored room demonstrates each response; solo and co-op are both solvable; Pygame implementation and puzzle documentation are updated; browser acceptance is recorded.

**Risks and questions.** Key layout on one keyboard for two players; avoid making calls a second sonar; tune cooldowns so calls cannot be spammed through a puzzle.

**Implementation.** All three calls are wired for solo and co-op keyboard/touch input with distinct shape-coded call rings and synthesized audio. Whistle activates validated resonant listeners and temporarily attracts the nearest authored glowfish school; low pulse now briefly nudges nearby small fish without damage; contact call rallies companions and produces a one-way partner response. Data-authored harmony gates require two distinct players to make two different calls within the configured window, with an optional authored solo fallback. Regression coverage exists for input mapping, listeners, school attraction, partner response, harmony timing/fallback and low-pulse enemy filtering. Remaining: run automated suites/check/build and complete browser acceptance for all call responses and co-op behavior.

---

#### F-02 Adaptive level song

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

#### F-03 Sound radar (spatial sonar and captions)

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

#### F-04 Expedition Journal (scan to log species)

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

### Proposed feature details

#### F-05 The Surface (breach, spyhop, breath)

**Summary.** Add a water surface with air above it. The orca can breach (leap out to cross gaps and smash ice from below), spyhop (lift the head to look ahead) and, under ice shelves, must reach air holes to breathe.

**Why it fits.** Real orcas breach, spyhop and breathe at the surface. It also gives the Arctic realm a defining rule and adds vertical variety to every world.

**Builds on.** The dynamic water-level work in `docs/BACKLOG.md` (water volumes, player buoyancy), `src/player/OrcaPhysics.js`, camera and `LevelRenderer.js`, the ice worlds. Needs a design pass with the water-level owner first to avoid two systems.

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

#### F-06 Ecosystem puzzles

**Status (2026-12-11).** In progress — [first gameplay slice PR #98](https://github.com/arminkazim7/orcagame/pull/98) adds an optional Anemone Gardens route where a nearby whistle attracts the glowfish school onto a creature-only latching pressure plate, opening a hidden grotto gate. The shared field semantics, predator/prey rules and Python integration boundaries are documented. The pure JavaScript and Python field evaluators are merged, and the current runtime slice integrates optional ecosystem-field acceleration into explicitly tagged `PuzzleSystem` schools while preserving route/whistle steering, speed caps, obstacle checks and recovery. Authored campaign field instances, playable flee-light behavior, predator/prey simulation and end-to-end cross-runtime parity remain outstanding.

**Summary.** Creatures follow simple rules (follow a song, flee light, eat smaller fish), and puzzles emerge from those behaviours.

**Builds on.** Schools and creature cooperation in `PuzzleSystem`, enemy AI, F-01 (songs as attractors), light sources.

**Design sketch.** A data-authored field set per creature kind (`attract`, `repel`, `lure`, `flee_light`) with explicit response tags, bounded world-space radii/falloff, source gating, optional solid-geometry occlusion and deterministic vector composition. Fields contribute acceleration only; species steering, speed limits and collision remain authoritative. Add explicit predator-to-prey relationships separately from environmental steering. Authored exclusion zones and recovery prevent creatures from becoming permanently stuck or scattered. See the shared field and predator/prey contracts linked above.

**Tests.** Attractor and repeller response; bounds; recovery; deterministic snapshots; no hard requirement in co-op.

**First slice.** One level where a school follows a call to open a gate.

---

#### F-07 Tide Trials (generated daily puzzles)

**Status (2026-12-07).** Implemented (verification pending) — the authored-puzzle solver and catalogue regression test are in [PR #95](https://github.com/arminkazim7/orcagame/pull/95). The daily feature now includes deterministic UTC seeding, three solver-proven difficulty tiers, seven realm themes, generated-layout validation, bounded solution-length rejection, seed+tier share codes, a playable Tide Trials menu/arena and completion/share-code feedback. The owning API and generation rules are documented in docs/level-design/PUZZLE_SYSTEMS.md and docs/level-design/PUZZLE_SYSTEMS.md. Automated suites, build and browser acceptance remain outstanding.

**Summary.** Tide Trials composes compact puzzles from existing PuzzleSystem primitives and proves each candidate solvable before presenting it as a daily challenge.

**Daily identity.** The UTC calendar date is hashed into a stable unsigned 32-bit seed. Each tier derives its own deterministic random stream from that seed. The generator does not depend on local timezone, a remote service or Math.random.

**Templates and difficulty.** Three data-authored templates are composed from existing devices: Easy uses a prerequisite switch and lantern; Medium uses two ordered resonators and a sequence gate; Hard pushes one core through two persistent cradles, then activates a separate echo switch before opening the gate. Realm and bounded placement variants are selected deterministically across the seven campaign realms.

**Solvability and layout safety.** Every candidate must pass validateTideTrialLayout and solvePuzzle. Easy accepts 2–5 solver actions, Medium 3–7 and Hard 3–9. Candidates outside the bounds, invalid layouts and unproven puzzles throw instead of being offered. The current generator uses a compact fixed arena with no hazards; validation rejects future hazard/device intersections and unsupported start/exit placements.

**Share codes.** Codes contain a format version, unsigned seed and tier. Re-entering a code reconstructs the same realm, template variant, puzzle, layout and solver plan offline. No server is required.

**Player access.** Tide Trials is available from the main menu. The screen offers all three daily tiers and a share-code entry field. Challenges launch in a separate arena and do not alter campaign progression or portable campaign saves. Completion displays the code for sharing.

**Tests added.** Reproducible UTC seed and daily set; UTC boundary handling; all-tier solver plans and action bounds; share-code round trips; explicit-seed stability; unsafe geometry rejection; invalid date/tier/seed/code handling. The authored-catalogue test continues to cover 21 campaign puzzles, seven Echo Trials and The Convergence.

**Verification still required.** Run the repository Node test suite, syntax checks and standalone build; inspect the exact GitHub Actions run; manually play all three tiers, including a shared code and co-op, and record browser acceptance. Do not mark F-07 Done until those checks pass.
 
---

### Per-world mechanic proposals

Per-world mechanic proposals are maintained in the canonical [mechanic backlog](#new-mechanics-backlog), including the outstanding Sentinel Beams, Bioluminescence, Anchor and Slingshot, Breath/Survival Zones, Crush Depth/Pressure Domes and Norn's Shade proposals. Seedshot (W-1) has moved into the implemented mechanics section there.

### Appendix B: dependency map

```
F-03 Sound radar ─┐
F-01 Orca Voice ──┼─> F-02 Adaptive song
                  └─> F-06 Ecosystem puzzles
F-04 Journal  (independent; uses sonar)
F-07 Tide Trials  (needs a puzzle solver; independent otherwise)
F-05 The Surface <─ dynamic water level (MECHANIC_BACKLOG)  ─> W-5, W-6 survival zones
```

### Governance

- Keep this file as the source of truth for cross-cutting feature implementation status.
- Do not mark an item implemented because a document or level references it; require the planned runtime scope and regression coverage.
- Use **Implemented (verification pending)** while automated suites/build and/or browser acceptance remain outstanding. Reserve **Done** for code, tests, save/restore, visible and audio feedback, and a recorded browser check that are all complete.
- Prefer small, generic, data-driven primitives with strict definition validation.
- Update this file, the owning API doc and `docs/project/ARCHITECTURE.md` in the same PR as the work.
- New mandatory mechanics must be taught in a safe space before they are combined with hazards or boss combat.

---

## New Mechanics Backlog

*Source: `docs/level-design/MECHANIC_BACKLOG.md`*

This is the canonical backlog for mechanics proposed by the remaining-world design pass and future campaign expansion. This file tracks both proposed mechanics and implementation status. **Implemented (verification pending)** means the runtime slice and focused regression coverage exist, but full-suite/build and browser acceptance are not yet recorded. Reserve **Done** for verified, accepted mechanics. A level may depend on an item only after the mechanic has a tested runtime implementation and its design brief is updated to match shipped behaviour.

### Implemented mechanics (verification pending)

Every row in this section has a runtime implementation and focused regression coverage. Full automated test/check/build execution and/or browser acceptance remain outstanding, so none is marked Done.

| Priority | Mechanic | Player-facing value | First candidate use | Dependencies and acceptance criteria |
|---|---|---|---|---|
| Implemented (verification pending) | Breath / survival zones | Gives each swimmer an independent air budget under the Arctic ice, with visible breathing shafts and a generous warning/grace period | Arctic Ice Shelf — Levels 13–15 | Completed runtime slice: reusable `BreathSystem`, 100 air, 4/sec drain, 40/sec refill in safe pockets, low-air warning at 30, five-second depletion grace, 2.5-second damage cadence, five authored breathing shafts per level, separate solo/co-op meters, respawn reset and versioned save/restore with legacy full-air fallback. Focused unit and live integration tests cover level scoping, independent co-op air, refill, recovery and invalid saves. Follow-up hardening validates every shaft stays inside zone bounds and rejects inconsistent warning/grace/damage snapshots. Still pending: focused/full test, check and build execution, same-SHA Actions, browser timing/accessibility and portable-save/co-op acceptance. |
| Implemented (verification pending) | Seedshot | Fires a living seed at marked coral to awaken it remotely and grow a temporary one-way reef shelf, changing the safe route instead of simply boosting movement | Optional shortcut in Level 1 — Living Reef | Implemented first slice: swept projectile-to-device hits, authored shootable devices, prerequisite hints, timed growth platforms, visible target/shelf feedback, synthesized growth/retraction cues and timer save/restore with legacy-save fallback. Focused runtime and Level 1 integration tests added. Still pending focused/full test, check and build execution, browser solo/co-op acceptance, collision/readability tuning and audio mix/feel tuning |
| Implemented (verification pending) | Current surfing | Turns existing gentle current nudges into a controllable ride-aligned speed mechanic | Levels 1–3 — Coral Coast | Implemented in this branch: opt-in surf fields, player flow vector, direction-aligned speed bonus, counter-steering, reset handling, animated wake feedback, contextual HUD coaching, and a one-shot synthesized audio cue on surf entry. Added focused co-op regression coverage for independent player flow vectors, clearing on current exit, transient state reset on level transition/save restore, and HUD coaching. Still pending: execute focused/full test, check and build commands, tune the feel and audio in-browser, and verify level transitions |
| Implemented (verification pending) | Magnetic field control | Adds polarity-based attraction/repulsion for marked metal relics | Levels 4–6 — Sunken Ruins | Implemented in this branch: off/attract/repel polarity controls, data-authored conditional fields, whitelisted magnetic pushables, bounded attraction/repulsion, field/coil/relic visuals, linked cradles and optional-device save migration. Focused mechanic and three-level integration tests added; execute full test/check/build suite and browser/co-op verification before marking done |
| Implemented (verification pending) | Advanced echo navigation | Gives sonar distinct surface signatures and relay-based route inference | Levels 7–9 — Deep Sea Trench | Implemented acoustic surface profiles, absorbing-rock occlusion, bounded resonant relay routing, temporary echo traces, hidden receiver reveals and data validation. Added focused tests for material signatures, relay occlusion/repositioning, authored Levels 7–9, legacy save compatibility, trace-buffer bounds, simultaneous co-op sonar pulses, independent same-frame co-op pulses in each authored Trench level, and per-player release/re-press edge tracking when actor order changes. Still pending: execute focused/full test/check/build suites, verify visual/audio/accessibility feedback in-browser and tune co-op/performance before marking done |
| Implemented (verification pending) | Creature cooperation | Lets befriended wildlife follow, wait and assist with authored world mechanisms | Levels 10–12 — Kelp Forest | Implemented bounded follow/wait/assist companions, authored activate-task allowlists, command ownership, safe-distance recovery, state persistence, solo-solvable objectives and opt-in authored obstacle detours with deterministic waypoint routing and definition validation. Focused obstacle-navigation regression coverage added. Still pending: execute focused/full test/check/build suites, full co-op/browser play and species-specific tuning |
| Implemented (verification pending) | Light refraction | Extends reflected beams with prism splitting/refraction and colour-specific receivers | Levels 13–15 — Arctic Ice Shelf | Shared tracer supports deterministic two-to-four-way prism branches, per-branch colour/intensity, colour-specific receivers, occlusion and a hard segment budget. Level 14 has an optional mirror-to-prism route with cyan/amber receivers, focused integration coverage, and redundant shape cues (cyan bars, amber diamond) that do not rely on hue alone. Pending test/check/build execution and browser verification of receiver readability and interaction range |
| Implemented (verification pending) | Pressure manipulation | Adds short directed pressure bursts that propel players, move eligible objects and interrupt enemy attacks | Levels 16–18 — Hadal Depths | Implemented bounded directional emitters, visible warning windows, one-hop pressure relays, cooldowns, whitelisted pressure-reactive pushables with damping/bounds, co-op player impulses and ordinary-enemy stagger/knockback, with focused tests. Added an opt-in Hadal Sovereign charge-telegraph interrupt: pressure must intersect the boss cone and cancels only the wind-up, with a bounded 0.9–1.8s recovery before another attack; regression tests cover successful and rejected interrupts. Pending: execute focused/full test/check/build suites, pressure-object collision tuning and browser playthrough |
| Implemented (verification pending) | Gravity wells | Adds bounded pull/repel fields controlled by rune anchors | Levels 19–21 — Nordic Realms; all seven Echo Trials and The Convergence | Implemented and merged in [PR #63](https://github.com/testuserforme123777-byte/orcagame/pull/63): gated player fields with per-player radial acceleration; deterministic overlapping-field aggregation with shared player-acceleration and object-displacement caps; allowlisted magnetic pushables move in bounded substeps with solid/one-way platform collision and authored bounds. Level 20 requires distinct attract/repel anchors for its two root weights; Level 21 uses an attract well to seat the final root anchor. Polarity/object positions use puzzle snapshots; transient force state resets on restore. Focused gating, co-op independence, stacking, collision, authored-route and save/restore regression tests are included. Verification is still outstanding: focused and full test suites, `npm run check`, `npm run build`, and solo/co-op browser acceptance. No Actions run is reported for the merged head. Boss interruption is explicitly out of scope; the recovery-gated guardian station remains separate. |
| Implemented (verification pending) | Boss station and phase controller | Makes each guardian culminate in its world's puzzle vocabulary rather than a generic timed shield | Levels 12, 15, 18, 21 | Added data-authored guardian stations bound to each target boss, post-puzzle interaction/range gating, live `recovery` / `windup` / `telegraph` / `dashing` / `defeated` combat-state hooks, recovery-only station activation, exposure capped to remaining recovery time and immediately closed when the boss leaves recovery, shared co-op cooldowns, state-specific visual feedback, transient station state reset on restore, `boss.stationActivated` / `boss.weakpointExposed` / `boss.weakpointClosed` / `boss.combatStateChanged` hooks, and persisted boss health/phase with `boss.phaseChanged`. Focused station safe-window, co-op/save-policy and combat-state/phase tests added. Still pending: execute focused/full test/check/build suites, browser/co-op playtesting, placement/readability and boss tuning |
| Implemented (verification pending) | Dynamic light tracing and occlusion | Turns beams into actual spatial routes that can be blocked, reflected and received | Levels 4, 6, 13, 15, 18, 19, 20, 21 | Deterministic source rays, state-driven mirror reflection, platform-rectangle occlusion, external receiver state, save compatibility and geometric tests are implemented across all current beam puzzles; complete CI, visual and performance verification before marking done |
| Implemented (verification pending) | Dynamic water level / pressure fields | Changes traversable routes and machinery state through water level and pressure | Levels 14, 16, 18 | Implemented bounded, valve-gated water volumes with eased surface transitions, player buoyancy/drag, allowlisted pushable buoyancy, persisted/validated waterlines and readable surface cues. Levels 16 and 18 add bounded sustained pressure fields with player acceleration, allowlisted pressure-reactive object forces, immediate controller shutoff and directional/status cues. Still pending: execute focused/full test, check and build suites; browser/co-op playtesting of buoyancy, waterline visibility, route safety and force tuning; confirm no interaction with unrelated objects. |
| Implemented (P2; verification pending) | Steerable creature guidance AI | Makes glowfish schools respond to lures, obstacles and current routes | Optional expansion of Levels 11–12 | Added one-shot activated lure attraction, obstacle-aware waypoint routing, bounded current steering, safe-basin recovery, velocity caps and saved school position/lure progress. Level 11 authors an optional glowfish lure and obstacle/current route. Regression coverage added for lure/rejoin, obstacle clearance, current steering, bounds/recovery, save compatibility and definition validation. Still pending: execute focused/full test/check/build suites and browser/co-op tuning of lure readability, school movement and route fairness |
| Implemented (P2; verification pending) | Currents that affect creatures and authored entity groups | Lets water routing guide living schools and selected non-puzzle entities in addition to players and configured pushable puzzle objects | Optional Arctic/Hadal expansion | Implemented opt-in entity groups for glowfish schools, companions and bounded pushables; per-member mass/drag, speed caps, exclusion zones, bounds/recovery and Level 11 authored current participation. Regression tests added; still pending focused/full test/check/build execution and browser/co-op tuning for drift, refuge safety and interaction fairness |
| Implemented (P2; verification pending) | Thermal / temperature fields | Makes heat, frost and vent systems affect devices and routes, not only act as hazards | Levels 15 and 17 | Implemented bounded signed-temperature volumes, conditional additive fields, hysteretic external-device thresholds, hot/cold visual cues and co-op-slot exposure warnings with recovery. Levels 15 and 17 author frost, smoker plume and cooling-flow examples. Threshold device states use existing snapshots; exposure timers intentionally reset on load and clear when a field is disabled. Level 17's relay threshold is aligned with the hot plume at its authored position. Regression tests added; still pending focused/full test/check/build execution and browser/co-op tuning of zone readability and safe-exposure timing |
| Implemented (verification pending) | Advanced pressure sensor semantics | Extends pressure plates with stable transitions and additional actor types | Optional co-op rooms and creature-weight secrets | Added configurable release hysteresis, opt-in live enemy and authored creature sensing, transition events, validation and focused regression tests. Pending focused/full test, check and build execution plus browser/co-op acceptance |
| Implemented (verification pending) | Kelp growth and entanglement simulation | Lets plants grow, retract, form gates and respond to water flow | Optional advanced Kelp Forest remix | Implemented bounded condition-driven growth/retraction, a collision-safe dynamic root gate, soft player entanglement with enter/leave events, current/pressure-responsive frond sway and growth-rate response, save validation/restore compatibility, visible growth stages, and Level 10 authoring. Regression coverage added for growth, flow, contact transitions, invalid definitions, save compatibility and occupied-gate safety. Pending focused/full test, check and build execution plus browser/co-op acceptance and tuning |
| Implemented (verification pending) | Ice floe rigid-body / buoyancy model | Lets floating ice drift, collide, rotate and settle naturally | Optional advanced Level 14 | Implemented three opt-in floes with bounded linear/angular motion, player/current impulses, water-volume buoyancy and drag, solid-platform and floe-to-floe collision, authored recovery bounds, orientation snapshots and transient velocity reset. Pending focused/full test, check and build execution plus browser/co-op tuning; rotated artwork currently uses axis-aligned collision bounds |
| Implemented (verification pending) | Sonar material / echo signatures | Gives different materials and spaces distinct sonar responses for richer navigation puzzles | Optional Trench/Nordic secrets | Implemented five bounded material profiles (stone, hollow, absorbing, crystal, soft), cumulative path attenuation, absorption/occlusion, strength-scaled hidden-device and relay reveals, and non-colour line/endpoint cues. Level 19 authors an optional Nordic material study route. Regression coverage added for profile identity, attenuation, occlusion, validation and authored data. Pending focused/full test, check and build execution plus browser/co-op readability and reveal-timing acceptance |
| Implemented (verification pending) | Cooperative puzzle roles | Makes two-player play meaningfully collaborative without making solo progression impossible | Optional Level 21 sanctum duet cache | Implemented distinct player-slot role plates, shared output state/events, solo fallback when fewer active slots are available, persistent fallback switch state and transient occupancy reset/recalculation on restore or partner removal/rejoin. Level 21 authors an optional dawn/dusk duet cache outside required completion. Dedicated regression and level-authoring tests added. Pending focused/full test, check and build execution plus browser/co-op reconnect/revive acceptance |

| Implemented (verification pending) | Sentinel beams | Statue eyes cast harmful beams; pushable relics block light and mirrors redirect beams onto sentry sensors | Optional Sunken Ruins route — Level 4 | Runtime slice: harmful traced statue-eye beams use ordinary player damage/invulnerability, pushable relics cast dynamic shadows, and a mirror routes the second beam onto a sentry sensor. Focused geometry/authoring tests and runtime damage/co-op regression tests are included. Keep pending until focused/full test, check and build gates plus browser telegraph, recovery, blocker and solo/co-op acceptance pass. |
| Implemented (verification pending) | Bioluminescence | Lantern-radius light, glowfish and glow-spore shots reveal dark routes while unlit hazards remain faintly legible | Deep Sea Trench — Levels 7–9 | Runtime slice: bounded player lanterns, authored glowfish/crystal/sponge lights, moving seedshot glow-spores, solid-platform occlusion and faint hazard silhouettes. Focused geometry/rendering tests and live solo/co-op world integration tests are included. Keep pending until focused/full test, check and build gates, same-SHA Actions, browser overlap/performance/accessibility checks and solo/co-op readability acceptance pass. |
| Implemented (verification pending) | Anchor and slingshot | Hold a kelp stalk to resist a surge, then release to be flung with the flow | Optional Kelp Forest route — Levels 10–12 | Runtime slice: bounded, validated data-authored anchors; per-player grip/release; current suppression while held; condition-gated flow-vector launch with a 320-unit/s cap; visible hold/release cues; and transient reset handling. Focused mechanic tests plus live Level 10 solo/co-op integration tests are included. Keep pending until focused/full test, check and build gates, same-SHA Actions, browser collision/feel, save/restore, recovery and accessibility acceptance pass. |
| Implemented (verification pending) | Norn's Shade | Records and replays one player's movement so a shade can hold authored plates while the live player solves a second step | Optional Nordic Realms secret — Level 19 Rune Fjords | Completed runtime slice: solo and co-op record/play controls, one recorder per player slot, bounded 8-second / 50ms / 160-sample traces, 24-interaction allowlist, interpolated translucent shade actors, shade-only pressure-plate occupancy, contextual solo/co-op HUD controls, and replayed allowlisted activations with range, sequence and prerequisite checks. Shades do not count as live players for co-op role gates. Versioned traces are validated and saved per slot; playback restarts from the beginning on restore. Level 19 has an optional sigil / shade plate / cache switch route outside required completion. Focused unit, puzzle integration, input mapping and real-runtime co-op/save integration tests added, including independent player traces, playback restore, legacy-save compatibility, invalid allowlist snapshot rejection, automatic duration stop, sample/interaction caps, replacement recording, real Level 19 sigil replay and level/menu cleanup. Still pending: execute focused/full test, check and build suites, same-SHA Actions, solo/co-op browser acceptance, save/restore and accessibility checks. |
| Implemented (verification pending) | Crush depth and pressure domes | Deep bands build crushing pressure unless the player reaches a powered protective dome | Hadal Depths (Levels 16–18) | Completed the runtime slice: per-player `PressureDomeSystem`, shared rectangle/safe-pocket geometry with W-5, four authored domes per level (one safe entry dome plus three puzzle-powered domes), exposure warning/grace/damage/recovery, separate HUD and dome visuals, respawn/level reset and validated versioned save state. Focused unit and integration tests cover co-op independence, grace/damage cadence, recovery, save migration, strict snapshot invariants, safe-pocket bounds, and every linked dome's real puzzle-device activation across Levels 16–18. Pressure bursts and sustained crush-depth exposure remain separate systems. Still pending: execute focused/full test/check/build, same-SHA Actions and browser acceptance of dome reachability, traversal windows, solo/co-op recovery, HUD/accessibility and portable-save migration. |

### Proposed mechanic roadmap

Only mechanics that have not yet been implemented remain in this roadmap. All implemented mechanics awaiting verification—including the per-world W-2, W-3 and W-4 slices—are consolidated in the section above. Seedshot (W-1) is already included there.

| ID | Mechanic | Status | Player-facing value | First candidate use | Dependencies and acceptance criteria |
|---|---|---|---|---|


### Additional expansion concepts

These are candidates for future worlds, bonus stages or optional challenge rooms. They are intentionally not required by the 21-level main campaign.

#### Acoustic memory chambers
A chamber records the last few sonar pulses and replays their echoes as visible wavefronts. The player pulses from different positions to map a hidden route. The first optional Level 7 Echo Caverns slice is implemented in [draft PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86) and tracked in [Acoustic Memory Chambers](level-design/MECHANICS.md#acoustic-memory-chambers): bounded shared recording, ordered visual playback with synthesized echo pings, multi-origin material-signature check and an optional hidden cache. It reuses the existing echo signatures; recording/playback are transient. Implementation and verification remain in progress and this is not a required campaign mechanic.

#### Symbiotic switch networks
Two or more organisms respond to one another: opening one closes another, while a third blooms only when both are in a compatible state. Could begin with device dependencies and later become a general state-machine authoring tool.

#### Tidal clockwork
A large mechanism has a repeating cycle of intake, release and rest. The player changes its phase by redirecting a current rather than waiting for a narrow timing window. Requires periodic phase control and readable state transitions.

#### Thermal migration
Warm vents create temporary safe corridors through icy rooms, while cold flow stabilises fragile mechanisms. The player routes heat rather than simply avoiding it. Requires thermal fields and dynamic state transitions.

#### Living map / environmental memory
Previously activated mechanisms leave luminous traces in the environment. The world itself becomes a persistent map of discoveries, useful for large interconnected spaces and optional secrets.

#### Boss arena remix
After a guardian's first defeat, replayable challenge versions remix its arena using the world's puzzle vocabulary: route a current during a telegraph, expose a weak point with a reflector, or use a pressure pulse to interrupt a charge. Requires the boss station/phase controller and fair co-op rules.

#### Optional ecosystem restoration
Side branches let the player restore a habitat by reconnecting water, light and shelter. Rewards are visual changes, new ambient life and collectibles rather than mandatory currency gates. Requires creature AI and persistent world-state presentation.

### Backlog governance

- Keep this file as the source of truth for unimplemented mechanics.
- When work starts, move the item into an implementation issue/PR with an owner and acceptance tests; do not mark it implemented because a level brief references it.
- Promote a mechanic only after code, tests, save/restore behaviour and visible/audio feedback are complete.
- Prefer generic, data-driven primitives over level-number checks in WorldSystem.
- Update docs/level-design/PUZZLE_SYSTEMS.md, the level brief and this backlog together when a mechanic ships.
- New mandatory mechanics must be taught in a safe space before they are combined with hazards or boss combat.

---

## Remaining Gameplay Work

*Source: `docs/project/REMAINING_GAMEPLAY_WORK.md`*

This plan turns the canonical mechanic backlog and release checklist into actionable follow-up work. It does not claim that any item is implemented or accepted. Keep `docs/BACKLOG.md` as the source of truth for mechanic status.

### Track 1 — Close implemented mechanics

These mechanics have substantial runtime and focused test coverage, but remain in progress until the outstanding verification is complete.

#### 1. Current surfing (Levels 1–3)
- Run the focused current-surf and co-op tests, then the full `npm test`, `npm run check`, and `npm run build` commands from `src/`.
- Play all three levels in a real browser, including two-player co-op.
- Tune speed bonus, counter-steering, wake readability and synthesized cue volume.
- Verify surf state clears correctly on current exit, level transition, pause/recovery and save restore.
- Update the mechanic backlog only after recording the actual results.

#### Seedshot prototype (Level 1 — optional route)
- Run the focused Seedshot runtime and Living Reef integration tests, followed by the full test/check/build sequence.
- Verify hit radius and swept collision with ordinary and double-shot projectiles; confirm prerequisite feedback is clear.
- Play solo and co-op in a browser. Check the target ring, shelf readability, one-way collision and the 14-second retraction window.
- Verify that active timers survive save/restore, old saves cannot preserve a permanent temporary shelf, and the optional shelf never blocks the required objective.

#### 2. Magnetic field control (Levels 4–6)
- Run focused magnetic-field tests and the full test/check/build sequence.
- Verify off/attract/repel controls, prerequisite shutdown, linked cradles and recovery in browser.
- Exercise solo and co-op play, including save migration and restore.
- Confirm objects remain bounded and only authored/allowlisted targets are affected.

#### 3. Advanced echo navigation (Levels 7–9)
- Run `node --experimental-default-type=module --test tests/worlds/EchoNavigation.test.mjs`, then the full test/check/build sequence.
- Verify simultaneous co-op sonar pulses, independent origins and release/re-press edge tracking.
- Check material feedback, absorbing-rock occlusion, relay routing, hidden receiver reveals, accessibility and performance in browser.
- Record actual CI and browser results before marking the mechanic done.

#### 4. Creature cooperation (Levels 10–12)
- Improve companion navigation around obstacles without compromising safe-distance recovery.
- Verify follow, wait and assist commands in solo and co-op play.
- Run focused and full tests/build, then tune species-specific movement and feedback in browser.

### Track 2 — Complete authored campaign extensions

#### 5. Light refraction side challenge (Level 14)
- Add an optional, solo-solvable prism/refraction challenge to Drifting Ice Fields.
- Reuse the bounded shared light tracer; author distinct branch colours/intensities and receiver goals.
- Include clear non-colour-only feedback, a recoverable puzzle route and focused integration tests.
- Verify the challenge does not block the main level objective and behaves consistently in co-op.

#### 6. Pressure boss interaction (Levels 16–18)
- Define fair, readable pressure interruption windows for boss telegraphs and recovery.
- Keep pressure effects bounded and deterministic; do not allow permanent boss stun-locks.
- Add tests for interruption timing, cooldowns, recovery and co-op ownership.
- Tune object collision and boss feedback in browser.

#### 7. Zone 7 gravity completion (Levels 19–21)
- Finish the remaining player-directed gravity behaviour only where it is required by the authored designs.
- Verify all three Nordic levels' puzzle composition, object collision, prerequisites and recovery.
- Preserve solo solvability and save/restore compatibility.
- Run focused and full verification plus a browser playthrough.

### Track 3 — Shared boss systems

#### 8. Reusable boss station and phase controller (P1)
- Specify a data-driven contract for stations, boss phases, telegraph/recovery windows and safe interaction windows.
- Integrate with existing boss health, attack-state hooks, puzzle completion and co-op actor rules.
- Define save/restore policy for active encounters and phase transitions.
- Add unit/integration coverage for all supported transitions and failure/recovery paths.
- Pilot the system in one guardian encounter before migrating additional bosses.

### Verification and release gates

For every implementation task:
1. Add focused regression tests alongside the change.
2. Run `npm test`, `npm run check` and `npm run build` from `src/`.
3. Confirm GitHub Actions for the exact branch head; absence of a run is not a pass.
4. Perform browser acceptance for gameplay, co-op, audio, accessibility and save/restore where relevant.
5. Update the mechanic backlog and `docs/project/ARCHITECTURE.md` with verified results only.

Browser-only acceptance must remain explicitly outstanding until a real browser playthrough has been performed. Automated tests alone do not establish release readiness.
