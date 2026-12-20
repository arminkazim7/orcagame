# Acceptance checklist and verification plan

> Consolidated on 2026-12-20 from 2 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [Final Acceptance Checklist](#final-acceptance-checklist) — `docs/project/ACCEPTANCE_CHECKLIST.md`
- [Verification Plan: backlog items awaiting verification](#verification-plan-backlog-items-awaiting-verification) — `docs/project/VERIFICATION_PLAN.md`

---

## Final Acceptance Checklist

*Source: `docs/project/ACCEPTANCE_CHECKLIST.md`*

Use this checklist against the integrated game in `src/`. Keep browser-only items unchecked until they have been exercised in a real browser. Automated test success alone does not establish release acceptance.

### Campaign structure
- [ ] Exactly 21 regular campaign levels across seven worlds (three levels per world)
- [ ] Seven distinct campaign guardians, one per world
- [ ] Every regular level has one unique, reachable campaign badge
- [ ] Every regular course uses the intended five-section, 24,000-world-unit layout
- [ ] Expedition Atlas shows all 21 levels, world boundaries, unlock states and guardian locations
- [ ] Level completion unlocks the next regular level without duplicating completion rewards
- [ ] All seven worlds are visually distinct and authored as intended
- [ ] Seven guardian-echo stages unlock only after all 21 campaign badges are collected
- [ ] Echo stages are replayable and do not award duplicate campaign badges
- [ ] The Convergence unlocks only after all seven echo stages are completed
- [ ] The Primordial Convergence has a complete multi-phase finale and records final completion

### Difficulty and progression
- [ ] Easy and Hard modes work throughout regular and bonus encounters
- [ ] Hard mode applies the intended enemy difficulty/count changes
- [ ] Hard guardian health and attack tuning match the documented design
- [ ] Hard completion awards permanent Gold for that level
- [ ] Easy completion never removes an earned Gold result
- [ ] Difficulty changes are limited to setup and the permitted completion/recovery screens
- [ ] Boss unlocks and defeated-boss records remain consistent with level completion
- [ ] Orcalord unlock follows the configured all-Hard campaign requirement

### Movement, collision and controls
- [ ] Keyboard movement, jump, drop-through and shooting work
- [ ] Touch controls support simultaneous inputs and release safely on cancellation/blur
- [ ] Solid platforms block traversal; one-way platforms allow upward passage and downward landing
- [ ] Down+Jump drops through one-way platforms without dropping through solid terrain
- [ ] Long frames are sub-stepped without tunnelling through platforms or hazards
- [ ] Falling through a world gap costs a life and respawns safely
- [ ] Pause, visibility changes and focus loss cannot leave controls stuck
- [ ] All three playable characters move and animate correctly

### Puzzle mechanics
- [ ] Gravity anchors clearly show dormant, attract and repel states without relying on colour alone
- [ ] Levels 19–21 teach and use gated player gravity fields with bounded acceleration and safe solo traversal
- [ ] Level 20's separate attract/repel anchors route each magnetic root weight into only its linked cradle
- [ ] Level 21's gravity anchor seats the final root weight before the sanctum wheel can be aligned
- [ ] Gravity-driven objects stop at solid platforms and land on one-way platforms; they remain within authored bounds
- [ ] Overlapping player and object fields remain bounded and deterministic
- [ ] Gravity fields work independently for both co-op players and recover cleanly after respawn, level transition and save/load
- [ ] All seven Echo Trials and The Convergence retain their intended polarity/object-routing challenges
- [ ] Gravity does not bypass the Frost Jötunn's recovery-gated guardian station or affect unrelated enemies/scenery

### Combat and encounters
- [ ] All 15 regular enemy types spawn, move and attack as authored
- [ ] Enemy contact damages the player; stomp/shoot defeat rules work
- [ ] All seven campaign guardians have distinct, readable attack patterns
- [ ] All seven empowered echoes use their intended enhanced patterns
- [ ] The Primordial Convergence cycles through its intended multi-phase attack patterns
- [ ] Boss health, damage feedback, defeat events and victory transitions work
- [ ] Enemy, boss and player collision remain correct across all 21 regular levels and bonus/final stages

### Collectibles, lives and checkpoints
- [ ] Sea Berry, Golden Krill, Bubble Shell and Double Shot apply their intended effects
- [ ] Double Shot fires two normal-damage projectiles with a slight vertical spread for Orca, Raccoon and Octopus
- [ ] Double Shot collectible appears in the campaign and its active state is shown while shooting
- [ ] Sea Berry and Golden Krill are mutually exclusive size/jump upgrades; collecting either replaces the other
- [ ] Bubble Shell protection can coexist with either size upgrade or Double Shot, regardless of pickup order
- [ ] Consuming one protection hit removes only the shield and preserves any active size/jump upgrade or Double Shot effect
- [ ] Collecting any power-up refreshes protection to one hit; explicit clear/recovery removes all effects
- [ ] Power-up state persists across level transitions and clears on all-lives-lost recovery
- [ ] Bonus Life grants exactly one life and cannot be collected twice
- [ ] Every crossed 10,000-point threshold grants exactly one extra life
- [ ] Score milestones cannot be awarded twice after save/load
- [ ] Every checkpoint is reachable and restores the correct position
- [ ] Recovery restores three lives, preserves score/progression and returns the player to a safe floor

### UI, profile and audio
- [ ] Orca Voice: whistle, low pulse and contact call each produce distinct audible calls and shape-coded visual rings
- [ ] Low pulse briefly nudges nearby flyer, clownfish, angelfish and lanternfish without damage; larger enemies and bosses remain unaffected
- [ ] Whistle activates only in-range, prerequisite-satisfied resonant devices and temporarily attracts the authored glowfish school before it resumes its route
- [ ] Contact call rallies nearby companions and produces one partner response in co-op without recursively echoing
- [ ] Harmony gates open only when two distinct players make the two authored different calls inside the configured timing window
- [ ] Harmony gates use the authored solo fallback when only one player is active
- [ ] All three calls work on the separate Player 1 / Player 2 keyboard mappings and touch controls
- [ ] Sound Radar pans each revealed sonar target toward its world-space direction in stereo; verify left, centre and right targets in Levels 7–9
- [ ] Off-screen ECHO indicators point toward revealed hidden devices, remain inside the safe viewport and disappear when the target is visible or Sound Radar is disabled
- [ ] Sonar captions announce direction and relative distance in the live region; captions work with Sound Radar off and sound effects muted
- [ ] Disabling captions does not disable positional audio; disabling Sound Radar does not disable captions
- [ ] Co-op sonar from either player uses that player's scan origin for audio and caption direction
- [ ] Sound Radar remains understandable with colour-independent markers and in a captions-only configuration

- [ ] Setup validates and applies player name, colour, character and difficulty
- [ ] HUD shows the correct world, level, mode, lives, score, next-life progress and boss health
- [ ] Profile shows all 21 badges and pauses/resumes gameplay safely
- [ ] Expedition Atlas, pause, recovery, victory, bonus and final-stage screens navigate correctly
- [ ] Mobile layout and touch controls are usable at supported viewport sizes
- [ ] Gameplay, seven guardian themes, seven echo remixes and Convergence music select correctly
- [ ] Music/effect toggles and browser user-gesture audio activation work
- [ ] Victory animations match the selected character and encounter

### Save/load, build and release
- [ ] Portable save uses the current schema version and preserves profile, progression, score, lives, power-ups, checkpoints and active-world state
- [ ] Valid saves round-trip without changing gameplay state unexpectedly
- [ ] Invalid, oversized, malformed and unsupported-version saves are rejected without partial mutation
- [ ] Save download and file-picker load work in a real browser
- [ ] `npm test`, `npm run check` and `npm run build` pass from `src/`
- [ ] GitHub Actions passes for the exact release commit and publishes the standalone HTML artifact
- [ ] Standalone HTML launches and plays without runtime network dependencies
- [ ] No critical JavaScript errors or unhandled promise rejections occur during a complete playthrough
- [ ] Browser acceptance has been recorded for all worlds, guardians, echoes, finale, input modes, audio, save/load and responsive layout

---

## Verification Plan: backlog items awaiting verification

*Source: `docs/project/VERIFICATION_PLAN.md`*

This plan covers every item currently marked **Implemented (verification pending)** in [Feature Backlog](../BACKLOG.md#feature-backlog) (F-01 to F-04) and [`docs/BACKLOG.md`](../BACKLOG.md#new-mechanics-backlog) (23 mechanics). An item moves to **Done** only when its section below passes completely, the automated gate (Part 0) is green on the same commit, and the results are recorded (Part 4).

Passing automated tests alone is not acceptance (see `AGENTS.md` and `docs/project/ACCEPTANCE_AND_VERIFICATION.md`). Code that is merged but unverified stays at "Implemented (verification pending)".

### How to use this plan

1. Do **Part 0** once per commit you are verifying. Record the commit SHA.
2. Do **Part 1** (browser setup) once per browser session.
3. Verify items in any order. For each, run its *Automated* step, then every *Browser* step, then the *Edge cases*.
4. A step passes only if the **Expected** result is observed. If anything differs, stop that item, file an issue with the reproduction (level, keys, what you saw, SHA), and leave the status unchanged.
5. Record results in Part 4 and update both backlogs and `docs/project/ARCHITECTURE.md` in the same PR.

Keys used below: Player 1 = A/D move, W or Space up, S down, **F** shoot, **Q** sonar, **E** interact, **C** whistle, **V** low pulse, **B** contact call. Player 2 = arrows, **Enter** shoot, **Numpad .** sonar, **Numpad 0** interact, **Numpad \*** whistle, **Numpad +** low pulse, **Numpad −** contact call.

### Part 0. Automated gate (once per commit)

From the repository root. Node 20 or newer.

| Step | Command | Expected |
|---|---|---|
| 0.1 | `git log -1 --format=%H` | Record the SHA you are verifying |
| 0.2 | `cd src && npm test` | All tests pass, exit code 0 |
| 0.3 | `npm run check` | Syntax check passes |
| 0.4 | `npm install --no-audit --no-fund && npm run build` | `dist/orca-adventure.html` is written |
| 0.5 | Open the GitHub Actions run for the same SHA | **Node tests** workflow is green. If no run exists for the merged head (the Gravity wells entry says none was reported), push an empty commit or re-run the workflow, and wait for green |

To run one test file: `node --experimental-default-type=module --test tests/worlds/CurrentSurfing.test.mjs` (from the repo root). To find tests for a feature: `grep -rln "<keyword>" tests/`.

If 0.2 to 0.5 fail, **stop**: nothing below can be signed off until the gate is green.

### Part 1. Browser setup (once per session)

1. From the repo root: `python3 -m http.server 8000` (Windows: `py -m http.server 8000`). Open `http://localhost:8000/index.html`.
2. Use a current desktop Chrome or Firefox. Open DevTools, Console tab. **Expected:** no red errors on load. Keep the console open throughout; any uncaught error during a step is a failure.
3. Note the OS, browser and version, and whether you used headphones or speakers.
4. Reaching late levels: unlock them by normal progression through the Expedition Atlas world map, or with a portable save file. I did not verify whether a debug level-select exists; check with `grep -rniE "debug|levelSelect|warp" src/main.js src/ui` before building your own saves.
5. For two-player steps choose **Players: 2 (co-op)** on the main menu.
6. For colour-independence checks use Chrome DevTools, Rendering tab, **Emulate vision deficiencies**, and test *Achromatopsia* and *Deuteranopia*.

---


#### W-2 Sentinel beams (Level 4 — optional Sunken Ruins route)

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/SentinelBeamSystem.test.mjs tests/worlds/LightBeamSystem.test.mjs tests/integration/sentinel-beams.test.mjs` from the repository root. Then run the full Part 0 gate locally (test, check and build). Do not use GitHub Actions for this feature. **Expected:** harmful beam contacts use the ordinary damage path; invulnerability prevents repeated hits; moving a pushable relic updates the shadow; the deflector activates the sentry sensor only when correctly aligned; the optional route does not gate Level 4 completion.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Level 4 and approach the statue-eye beam without crossing it | The red beam is visible before contact, with a distinct eye marker; its path ends at solid geometry or a relic blocker |
| 2 | Cross an exposed beam | One normal damage event occurs and the player receives the standard brief invulnerability window; standing in the beam does not drain all lives at once |
| 3 | Move the sentinel relic into the beam path | The beam visibly stops at the relic and the space behind it becomes safe |
| 4 | Move the relic away | The beam extends again and the exposed path is hazardous |
| 5 | Rotate the sentinel deflector to its target state | The redirected ray reaches and activates the sentry sensor; turning it away deactivates the sensor |
| 6 | Repeat the blocker and beam-contact checks in two-player co-op | Each player is checked independently; one player's invulnerability does not protect the other; shared lives decrement once per actual hit |
| 7 | Complete the required Level 4 puzzle without solving the Sentinel route | The level remains completable; the Sentinel sensor and shield are optional |
| 8 | Pause/resume and recover after taking a beam hit | No stale beam contact or stuck invulnerability; normal recovery/checkpoint behaviour remains intact |

**Edge cases.** Verify a relic moved while the ray is active updates the shadow on the next simulation frame; a blocked ray cannot damage a player behind the blocker; solid platforms occlude rays; a mirror misalignment never leaves the sensor latched active. Check Achromatopsia emulation: the harmful ray and eye marker remain distinguishable without relying on colour alone.

**Evidence.** Capture a short recording of steps 1–6, a screenshot showing the optional route, and the console log. Record browser/OS and the exact commit SHA. Browser acceptance is not established by automated tests.

**Pass →** Change W-2 to **Done** only after every browser step and the same-SHA automated/Actions gate pass; otherwise retain **In progress** and record the failing reproduction.

---
#### W-3 Bioluminescence (Deep Sea Trench — Levels 7–9)

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/BioluminescenceSystem.test.mjs tests/integration/bioluminescence.test.mjs` from the repository root. Then run the full Part 0 gate (test, check, build and same-SHA Actions). **Expected:** bounded visibility polygons respect solid platforms; non-blocking geometry casts no shadow; overlapping player lights are composited independently; hazard silhouettes are redrawn above the darkness layer; live solo/co-op levels supply one lantern per living player; non-Trench levels clear the effect.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Level 7 with one player and pause near the starting platforms | The Trench is dim, but the player has a soft local light radius; no darkness effect appears outside Levels 7–9 |
| 2 | Swim past a solid platform edge or behind a tall platform | Light is occluded by the platform; geometry beyond it remains dark |
| 3 | Move near an authored glowfish, crystal or glow sponge | Its local light overlaps the player lantern smoothly, without hard seams or flicker |
| 4 | Fire a Seedshot into a dark passage | The live seed projectile carries a moving glow-spore; after it is consumed or expires, its light disappears |
| 5 | Approach an unlit hazard in the dark | Its outline remains visible as a shape cue, without requiring the player to distinguish a particular colour |
| 6 | Enable local co-op and separate the players | Each living player carries an independent lantern; the two illuminated areas remain visible and overlap smoothly |
| 7 | Defeat/recover one player while the partner remains active | The inactive player contributes no lantern; the surviving player's light remains stable |
| 8 | Leave Level 9 and start Level 10 | Darkness mask, local lights and hazard outlines are fully disabled; ordinary world brightness returns |

**Edge cases.** Check two lanterns at maximum authored radius with eight scenery lights and multiple active Seedshots; verify the total source cap remains twelve and both player slots retain priority. Inspect narrow gaps, corners and a player adjacent to a platform so the visibility polygon does not leak through solid geometry. Repeat at browser zoom/DPR 100%, 150% and 200%; confirm the mask stays aligned with the logical canvas. Check reduced brightness and colour-vision simulation: hazard shape must remain legible. Profile a full Level 7–9 playthrough on a target desktop browser and note average frame rate and any visible mask stutter.

**Evidence.** Record a short Level 7–9 solo/co-op capture, one occlusion screenshot and one hazard-outline screenshot. Record browser/OS, display scale/DPR, average frame rate and exact commit SHA. Browser acceptance is not established by automated tests.

**Pass →** Change W-3 to **Done** only after every browser step, performance/accessibility checks and the same-SHA automated/Actions gate pass; otherwise retain **In progress** and record the failing reproduction.

---

#### W-4 Anchor and slingshot (Kelp Forest — Levels 10–12)

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/KelpAnchorSystem.test.mjs tests/integration/kelp-anchors.test.mjs` from the repository root. Then run the full Part 0 gate (test, check, build and same-SHA Actions). **Expected:** authored anchors exist only in Levels 10–12; holding Interact pins the player and suppresses current force; release follows the active, condition-gated current vector within the authored speed cap; co-op players can hold and release different anchors independently; reset/recovery clears a hold without emitting a launch.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Level 10 and activate the Kelp Fan before approaching the western root anchor | The fan opens the authored current route; the anchor shows a clear “HOLD INTERACT” cue |
| 2 | Hold E at the anchor | The orca snaps to the grip point, stops moving and remains fixed while the current flows |
| 3 | Release E | The grip releases and the orca launches along the current vector, not against it; the launch remains controllable after release |
| 4 | Repeat at the eastern Level 10 anchor after opening its route | The launch follows that anchor’s local flow direction and remains within the configured speed cap |
| 5 | In Level 11, activate the Crosswind Fan and use the crosswind anchor | The anchor is usable only in range; the launch follows the enabled crosswind |
| 6 | In Level 12, open the Tide Valve and test both root anchors | Each grip uses its own authored location and current; the anchors do not interfere with the root-pillar puzzle |
| 7 | In co-op, have each player hold a different anchor, then release only Player 1 | Player 1 launches; Player 2 stays attached until Player 2 releases |
| 8 | Recover, restart the level, and load a save made before gripping | No stale attachment remains; the player is not frozen and no launch is emitted by reset/restore |
| 9 | Complete the required Kelp Forest objectives without using an anchor | Anchors remain optional traversal aids and do not gate campaign completion |

**Edge cases.** Test an anchor with no active current (the authored fallback direction must be used), overlapping current fields (their vectors are combined deterministically), current gates switching while a player is attached, a player dying or being removed from co-op, and an anchor near a solid/one-way platform. Verify no launch exceeds 320 world units/s, no player clips through solid geometry, and a reset clears transient grip state. Check the interaction label at normal zoom and colour-vision emulation; the hold/release instruction must remain legible without relying on colour.

**Evidence.** Capture Level 10 solo and co-op holds/releases, plus one Level 11 or 12 route. Record browser/OS, input scheme and exact commit SHA. Browser acceptance is not established by automated tests.

**Pass →** Change W-4 to **Done** only after every browser step, edge case and the same-SHA automated/Actions gate pass; otherwise retain **In progress** and record the failing reproduction.

---

### Part 2. Feature backlog items

#### F-01 Orca Voice (whistle, low pulse, contact call, harmony gates)

**Where:** Level 2 (whistle, glowfish, optional garden crystal); any level with small fish (clownfish, angelfish, flyer or lanternfish; fish are introduced progressively from Level 2); Levels 10 to 12 (companions); co-op for partner response and harmony gates.

**Automated.** Run `tests/input/controls.test.mjs`, `tests/input/PuzzleControls.test.mjs`, `tests/worlds/PuzzleSystem.test.mjs`, `tests/audio/AudioManager.test.mjs`, `tests/integration/coop.test.mjs`. Then `grep -rln "whistle\|harmony\|lowPulse" tests/` and run every file it lists. **Expected:** all pass.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Solo, any level, press **C** | An expanding **double dashed ring** appears at the orca, with a synthesized whistle sound |
| 2 | Press **V** | A single **solid heavier ring**, distinct low sound |
| 3 | Press **B** | A **dotted ring**, distinct contact sound |
| 4 | Hold each key down | Each call fires once per key press (key-down edge), not repeatedly while held; spamming is limited by a cooldown |
| 5 | Level 2: wake the blue anemone, then whistle near the optional garden crystal | The crystal resonates (visual and audio response) |
| 6 | Level 2: stand in range of the glowfish school and whistle | The school swims toward you for a short time, then **resumes its authored route** |
| 7 | Whistle out of range of the school | Nothing moves |
| 8 | Near clownfish, angelfish, flyers or lanternfish, press **V** | They are pushed away without taking damage; a larger enemy or a boss in range is **not** affected |
| 9 | Levels 10 to 12: near a companion, press **B** | The companion rallies to follow you |
| 10 | Co-op: Player 1 presses **B** near Player 2 | Player 2 shows a partner response cue |
| 11 | Find harmony gates: `grep -n harmonyGates src/worlds/puzzle-data.js`. Co-op: Player 1 whistles and Player 2 low-pulses within the gate's window | The gate opens |
| 12 | Same gate: both players make the **same** call, or the second call arrives after the window | The gate does **not** open |
| 13 | Solo on a level with a harmony gate | The authored solo fallback device opens the same optional output |
| 14 | Touch controls (browser device emulation): tap **WHISTLE**, **LOW PULSE**, **CONTACT CALL** | Same rings and sounds as the keys |

**Edge cases.** Mute sound effects: rings still appear (visual equivalent present). Pause during a call ring, resume: no stuck ring. Save and reload mid-level: the call cooldowns and the temporary school attraction are reset (they are transient); the crystal's activated state persists.

**Accessibility.** Under Achromatopsia emulation, the three rings are still distinguishable by shape (double dashed, single solid, dotted).

**Evidence.** A short screen recording of steps 1 to 3, 6, 8, 11 and 12; console log clean.

**Pass → ** set F-01 to **Done** in the Summary and update its **Status** paragraph.

---

#### F-02 Adaptive level song (campaign motifs and Echo remixes)

**Where:** all 21 levels and the seven Echo Trials. Minimum sample: Levels 1, 7, 12, 19, 21 and all seven Echoes.

**Automated.** Run `tests/integration/adaptive-level-song.test.mjs` and `tests/audio/AudioManager.test.mjs`. **Expected:** pass (the PR describes validation of all 28 motif definitions, Echo scheduling, completion cadence, Convergence isolation and restore).

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Level 1 with music on. Solve one required device | One synthesized note is added over the gameplay track; the HUD shows a progress **pip** for it |
| 2 | Solve each remaining required device | One more note and pip each time; notes stay in tune and audible (not a very low or very high register) |
| 3 | Complete the puzzle | A short **cadence** resolves the phrase; all pips shown as complete |
| 4 | Mute music, solve a device in another level | No sound, but the pips still advance |
| 5 | Mid-puzzle, save and reload | Notes and pips are rebuilt to match solved devices; no cadence plays |
| 6 | Reload a save where the puzzle was already complete | Pips show complete; the cadence is **not** replayed |
| 7 | Levels with movable devices (weights, crystals): move the object into its target stop, then out, then in | Notes and pips follow the device's target state each time |
| 8 | Pause for 10 seconds, resume | Music continues without a stuck note, doubled scheduler or glitch |
| 9 | Change levels (via the exit and the map) | No notes from the previous level carry over |
| 10 | Play Levels 7, 12, 19 and 21 | Each has an audibly **different** phrase, in a scale suited to its realm |
| 11 | Enter each of the seven Echo Trials | Each has its own **remixed** motif, mapped to its bonus puzzle's devices |
| 12 | Reach The Convergence | It keeps its **separate finale music** with no motif pips |

**Edge cases.** Rapidly toggling a toggle device 20 times: no audio crackle, no runaway voices. Two players solving devices in the same moment (co-op): no doubled or missing note.

**Accessibility.** Pips use shape or number, not colour alone (check under Achromatopsia).

**Evidence.** Recording of steps 1 to 3 and 5 to 6; notes on audio quality.

**Pass →** F-02 **Done**.

---

#### F-03 Sound radar (spatial sonar, edge indicators, captions)

**Where:** Levels 7 to 9 (hidden devices and relays). Headphones for the stereo checks.

**Automated.** Run `tests/integration/sound-radar.test.mjs`, `tests/worlds/SonarEdgeIndicator.test.mjs`, `tests/audio/AudioManager.test.mjs`, `tests/ui/ui.test.mjs`, then `grep -rln "soundRadar\|sonarCaptions" tests/` and run those. **Expected:** pass.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Level 7, stand left of a hidden device, press **Q** | A short tick plays in the **left ear** for that device; a visual marker appears at the device |
| 2 | Stand right of it and press **Q** | The tick is in the **right ear** |
| 3 | Press **Q** with several hidden devices in range | One distinguishable tick per device, slightly spaced, not one merged sound |
| 4 | Press **Q** with a device off-screen | An **edge indicator** appears at the screen border pointing toward it, clamped inside the screen |
| 5 | Open Settings. Find **Sound Radar** and **Sonar captions** | Both toggles exist and are on by default |
| 6 | Captions on: press **Q** | A short caption gives **direction and distance** of the return |
| 7 | **Sound Radar off**, captions on | No panned ticks; captions still appear; visuals unchanged |
| 8 | Sound Radar on, **captions off** | Ticks play; no captions |
| 9 | **Sound effects muted**, captions on | No audio; captions still appear |
| 10 | Close the page and reopen, or save and reload | Both settings persist |
| 11 | Load a save made **before** this feature (an older save file, or the migration case in the `tests/save/` tests) | Both settings default to **on**, game loads normally |
| 12 | Co-op: Player 1 on the left and Player 2 on the right of the same hidden device, each press sonar | Each pulse produces its own return from that player's position, once per event, with no duplicates |
| 13 | Repeat steps 1 to 4 on Levels 8 and 9 | Same behaviour, including relayed receiver returns |

**Accessibility.** Achromatopsia and Deuteranopia emulation: markers and edge indicators are still identifiable by shape or text. Sound off: puzzles can still be solved from visuals and captions alone.

**Doc inconsistency to resolve before sign-off.** The F-03 section says "Keep F-03 In progress until these checks pass" while the Summary table says "Implemented (verification pending)". Make them agree.

**Evidence.** Recording with headphones audio for steps 1 to 4 and 7 to 9; screenshot of the settings screen.

**Pass →** F-03 **Done**.

---

#### F-04 Expedition Journal (scan to log species)

**Where:** Expedition Atlas, Journal tab; scanning in any level; guardian scans during active boss encounters.

**Automated.** Run `tests/progression/species.test.mjs`, `tests/ui/ui.test.mjs`, then `grep -rln "journal\|species" tests/save tests/integration` and run those. **Expected:** pass.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Open Atlas, then Journal on a new profile | 22 entries grouped across 7 realms; all unknown ones shown as **silhouettes** with no facts |
| 2 | In Level 1 or 2, press **Q** near a regular enemy | That creature is logged with a discovery notice; it is the **nearest** one in range if several are close |
| 3 | Pulse near the same creature again | It is **not** logged twice and no duplicate notice appears |
| 4 | Pulse with no creature in range | Nothing is logged |
| 5 | Reopen the Journal | The entry is unlocked: name, short fact, and a source link |
| 6 | Click or open the source link of a real-creature entry | It opens a real reference matching the fact |
| 7 | Open a fictional guardian's entry | It is labelled as an **in-game record**, not a real species |
| 8 | During a guardian encounter, pulse sonar near the boss | The guardian entry is logged. Before the encounter is active, it is not |
| 9 | Scan all entries of one realm | That realm shows full completion and a **pod-marking crest** is awarded visually |
| 10 | Save, reload (or export and import the portable save) | Discoveries and crests persist |
| 11 | Load a save that predates the Journal | Journal starts empty; no error |
| 12 | Co-op: Player 2 scans a creature | The discovery is shared with Player 1's Journal |
| 13 | Find all 15 enemy types and 7 guardians over a playthrough | Every one of the 22 entries can be unlocked |

**Content audit (required).** For each of the 22 entries, compare the fact text with its source and record **accurate / needs change**. The PR says species notes for butterflyfish, gray snapper, clownfish, moray eel, swordfish, great barracuda and crab locomotion were audited; the **remaining entries** must be audited. Reject any claim the source does not support. Realm labels should read as adventure groupings, not natural-habitat claims.

**Evidence.** Screenshots of the locked and unlocked Journal, the crest, and the filled audit table.

**Pass →** F-04 **Done**.

---

### Part 3. Mechanic backlog items

Template for each: **Automated** → **Browser** → **Edge cases**. Expected outcomes are in the table cells. Where a step says "authored", the exact device is described in `docs/level-design/PUZZLE_SYSTEMS.md` and the README level table.

#### M-01 Seedshot (Level 1 optional shortcut)

**Automated:** `tests/worlds/PuzzleSystem.test.mjs`, `tests/worlds/PuzzleLevels.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Level 1: find the marked living bud near the thorn gap. Shoot it (**F**) from a distance | A visible target ring is on the bud; a hit wakes it and a **temporary one-way reef shelf** grows over the gap, with growth audio |
| 2 | Swim onto the shelf and over the gap | The shelf is climbable from below and supports you from above (one-way) |
| 3 | Wait until the timer expires | The shelf **retracts** with its retraction cue; the shortcut closes |
| 4 | Stand on the shelf when it retracts | You fall safely; no trap, no damage, no stuck state |
| 5 | Shoot at the bud from a very close distance and at maximum range, and while moving fast | The hit registers every time (swept hit, no pass-through) |
| 6 | Shoot a non-marked object | No response |
| 7 | If the bud has a prerequisite, shoot before meeting it | A contextual hint appears and nothing grows |
| 8 | Co-op: Player 2 shoots with **Enter** | Works the same |

**Edge cases.** Save while the shelf is active, reload: the shelf's timer persists (or, for a legacy save, the bud restores dormant; **no permanent shelf**). Shot cannot be required to complete Level 1.

#### M-02 Current surfing (Levels 1 to 3)

**Automated:** `tests/worlds/CurrentSurfing.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Enter a marked surf current swimming **with** the flow | A speed bonus is felt; animated wake feedback appears; a one-shot synthesized cue plays on entry |
| 2 | Swim **against** the flow | You slow down (counter-steering works) |
| 3 | First time on a surf field | Contextual HUD coaching text appears, and does not keep repeating |
| 4 | Leave the current | Speed returns to normal; no lingering boost |
| 5 | Co-op: both players in the same current going different directions | Each player's flow is independent |
| 6 | Change level, or save and reload while surfing | No stuck boost or stale flow vector |

#### M-03 Magnetic field control (Levels 4 to 6)

**Automated:** `tests/worlds/MagneticFields.test.mjs`, `tests/worlds/PuzzleLevels.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Interact (**E**) with a coil repeatedly | It cycles **off, attract, repel**, with clear visuals for each |
| 2 | Level 4: set attract with the marked iron relic in range | The relic moves toward the coil and seats in its linked cradle; the first mirror unlocks |
| 3 | Level 5: set repel after opening the west valve | The relic is pushed into its cradle; the sluice unlocks |
| 4 | Level 6: attract the core into the west cradle, then use the repeller to carry it east | The east cradle unlocks the observatory mirror |
| 5 | Stand near other pushable objects while the field is on | Only objects marked magnetic move |
| 6 | Move the relic near its bounds | It stays inside its authored area |
| 7 | Load a save made before magnetic fields existed | Loads without error; completed saves stay completed, unfinished stay unfinished |

#### M-04 Advanced echo navigation and M-18 Sonar material signatures (Levels 7 to 9, optional Level 19 route)

**Automated:** `tests/worlds/EchoNavigation.test.mjs`, `tests/worlds/SonarEdgeIndicator.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Level 7: press **Q** facing stone, hollow, absorbing, crystal and soft surfaces | Each returns a distinct trace with a different **line pattern and endpoint glyph** (not colour alone) |
| 2 | Pulse across an absorbing wall | The pulse is damped and normally blocked |
| 3 | Move the resonant crystal into the relay socket and pulse | The relay carries the echo around the dead zone and reveals the linked receivers |
| 4 | Reposition the crystal | The relayed reveals change accordingly |
| 5 | Pulse 30 times quickly | No frame drop and no unbounded trace growth (traces expire) |
| 6 | Co-op: both players pulse in the same frame, each on a different side | Each pulse reveals from that player's position |
| 7 | Level 19: follow the optional material-study route | Material cues work and the route is optional |
| 8 | Load a pre-feature save for Levels 7 to 9 | Loads without error |

#### M-05 Creature cooperation (Levels 10 to 12)

**Automated:** `tests/worlds/CreatureCooperation.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Interact with the companion | Mode cycles **follow, wait, assist**, each with a visible cue |
| 2 | Follow: swim around | It follows its owner within authored bounds |
| 3 | Put an obstacle between you and it | It routes around authored obstacles without clipping through |
| 4 | Assist mode with prerequisites met | It performs the next authored activate task |
| 5 | Assist mode with prerequisites **not** met | It does not activate the device |
| 6 | Separate from it beyond its limit | It returns safely to its recovery point |
| 7 | Complete the level **without ever using the companion** | Possible (solo-solvable) |
| 8 | Co-op: the other player commands it | Ownership rules are respected (command owner) |
| 9 | Save and reload | Mode, position and task index persist; old saves start in follow mode |

#### M-06 Light refraction (Levels 13 to 15, optional Level 14 route)

**Automated:** `tests/worlds/LightBeamSystem.test.mjs`, `tests/worlds/PuzzleLevels.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Level 13: light the prism from the shore mirror | The beam splits into cyan and amber branches |
| 2 | Aim each branch at the wrong colour receiver | It does **not** activate |
| 3 | Aim each at its matching receiver | It activates; the cyan receiver shows three parallel bars, amber shows a diamond and dot (readable without colour) |
| 4 | Level 14 optional route: align the authored mirror | A cyan/amber split reaches its two receivers |
| 5 | Place a platform or object in a beam path | The beam is **occluded** |
| 6 | Check receivers can be activated from the intended interaction range | No awkward or unreachable positions |

#### M-07 Pressure manipulation (Levels 16 to 18)

**Automated:** `tests/worlds/PressureManipulation.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Activate an emitter controller | A **PRESSURE WARNING** cone appears first, then the burst fires |
| 2 | Stand inside the cone | You receive a bounded impulse; outside the cone, nothing |
| 3 | Fire into an authored relay | The relay redirects a scaled impulse along its own direction |
| 4 | Fire again immediately | The cooldown prevents a retrigger |
| 5 | Objects in the cone | Only `pressureReactive` objects move, damped and inside their bounds |
| 6 | Ordinary enemy in the cone | Briefly stunned and knocked back |
| 7 | Level 18 Hadal Sovereign: burst from inside the cone **during its charge telegraph** | The charge is cancelled; a recovery of about 1 to 2 seconds follows |
| 8 | Burst outside the cone, or after the dash has launched | The charge is **not** cancelled |
| 9 | Save and reload mid-warning | Warning, cooldown and object velocity are cleared; controller state persists |

#### M-08 Gravity wells (Levels 19 to 21, seven Echo Trials, The Convergence)

**Automated:** `tests/worlds/MagneticFields.test.mjs`, `tests/worlds/PuzzleLevels.test.mjs`, and `grep -rln "gravity\|affectsPlayers" tests/`.

| # | Action | Expected |
|---|---|---|
| 1 | Level 19 to 21: interact with a rune anchor | It cycles **○ dormant, + attract, − repel** |
| 2 | Levels 19 to 21: set attract or repel | The orca is pulled or pushed with distance falloff; acceleration is capped and never throws you out of bounds |
| 3 | Level 20: set the west rune to attract and the east to repel | The two root weights each move into **their own** cradle |
| 4 | Level 21: set the anchor to attract | The World Root is drawn into its cradle |
| 5 | Before the field's prerequisite is met | The field does **not** move anything |
| 6 | Push a weight against a solid platform and a one-way platform | Solid blocks it in every direction; one-way blocks only downward crossing |
| 7 | Echo Trials (all seven, use the README polarity table) | Each moves **only** its assigned object, with the stated polarity; the player and enemies are unaffected |
| 8 | Convergence: restore the third fragment, then attract | The final realm shard is drawn into the balance cradle |
| 9 | Co-op in Level 19 to 21 | Each player is affected independently |
| 10 | Save and reload | Polarity and object positions persist; force and velocity are not restored |

#### M-09 Boss station and phase controller (Levels 12, 15, 18, 21)

**Automated:** `tests/enemies/enemies.test.js`, `tests/enemies/BonusBossIntegration.test.mjs`, and `grep -rln "bossStation\|stationActivated" tests/`.

| # | Action | Expected |
|---|---|---|
| 1 | Before solving the room puzzle | The station is not available |
| 2 | Solve the puzzle, boss not yet spawned | Still unavailable |
| 3 | After the boss spawns, during a boss **attack or telegraph** | The station refuses activation |
| 4 | During the boss's **recovery** state | Activation works; the weak-point window opens (a short, visible vulnerability) |
| 5 | Let the boss leave recovery while the window is open | The window **closes at once** (no hits during a telegraph or dash) |
| 6 | Activate again immediately | The shared cooldown blocks it; the station shows a recharging state |
| 7 | Co-op: either player activates | One activation, shared window and cooldown |
| 8 | Reduce the boss to half health | A phase change occurs; its second phase begins |
| 9 | Save and reload during the window | The window and cooldown are **closed**; no free damage window |

#### M-10 Dynamic light tracing and occlusion (Levels 4, 6, 13, 15, 18, 19, 20, 21)

**Automated:** `tests/worlds/LightBeamSystem.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | In each listed level, rotate the mirrors | The drawn beam actually follows the reflected path |
| 2 | Aim so a platform lies in the path | The beam stops at the platform |
| 3 | Set the mirror to the wrong angle | The receiver does **not** activate |
| 4 | Set it correctly | The receiver activates and the objective progresses |
| 5 | Open a saved level in progress | The beam and receivers are recomputed correctly after load |
| 6 | Watch the frame rate in the busiest beam level | No visible slowdown |

#### M-11 Dynamic water level and sustained pressure fields (Levels 14, 16, 18)

**Automated:** `tests/worlds/PressureManipulation.test.mjs`, `tests/worlds/PuzzleSystem.test.mjs` (`grep -rln "waterVolume\|pressureField" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | Level 14: open a crossing valve | The basin waterline rises smoothly; labels such as WATER RISING and HIGH WATER appear |
| 2 | Close it | The waterline falls (WATER FALLING, LOW WATER) |
| 3 | Swim inside the water volume | Buoyancy and drag are felt; outside, normal movement |
| 4 | Level 16: the pressure core floats in its basin; other objects do not | Only allowlisted objects are buoyant |
| 5 | Level 16 and 18: open the controlling valve | A sustained directional pressure field accelerates you inside its rectangle, with arrows and PRESSURE FLOW text |
| 6 | Close the valve | Acceleration **stops immediately**; PRESSURE SEALED shows |
| 7 | Save and reload with the waterline raised | The waterline persists; buoyancy and velocity start fresh |
| 8 | Look for unrelated objects reacting | None |

#### M-12 Steerable creature guidance (Level 11 optional lure)

**Automated:** `tests/worlds/CreatureCooperation.test.mjs`, `tests/worlds/PuzzleSystem.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Activate the optional glowfish lure | The school is attracted once (one-shot) |
| 2 | Place an obstacle on the straight path | The school routes around it |
| 3 | Put the school in a current | It is bounded-steered, never swept away permanently |
| 4 | Scatter it beyond its limits | It returns to its safe basin |
| 5 | Save and reload | School positions and lure progress persist |
| 6 | Finish Level 11 without the lure | Possible |

#### M-13 Currents that affect creatures and authored entity groups

**Automated:** `tests/worlds/PuzzleSystem.test.mjs` (`grep -rln "entityGroup" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | Level 11: stand a grouped school or companion in the authored current | It drifts with the flow, capped by speed and per-member mass or drag |
| 2 | Move it into an exclusion zone | It receives no drift there |
| 3 | Put a grouped member outside its bounds | It returns to its recovery point first |
| 4 | Use a current without group selectors | Behaves exactly as before; only pushables selected by a group are affected when groups are listed |

#### M-14 Thermal and temperature fields (Levels 15 and 17)

**Automated:** `tests/worlds/PuzzleSystem.test.mjs` (`grep -rln "thermal" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | Level 15: enter the cold pocket | A labelled cold volume with a signed temperature; the aurora frost relay responds |
| 2 | Level 17: with the hot plume active (SURGE) | The smoker relay activates; in the cooling flow there is an alternate safe route |
| 3 | Move a relay's temperature across its thresholds back and forth | It switches at the activate threshold and releases at the lower release threshold (no flicker) |
| 4 | Stay in a field beyond its safe window | A warning appears for that co-op slot only; no damage |
| 5 | Leave the field | Exposure recovers and a recovery event fires |
| 6 | Turn a field off, then save and reload | Exposure resets; relay state persists |

#### M-15 Advanced pressure sensor semantics

**Automated:** `tests/worlds/PuzzleSystem.test.mjs` (`grep -rln "releaseCount\|acceptEnemies\|acceptCreatures" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | On a plate with `acceptPlayer`, step on and off | Activates and releases; events fire once per transition |
| 2 | Plate with `requiredCount` 2 and `releaseCount` 1 | Activates at 2, stays latched at 1, releases at 0 |
| 3 | Plate with `holdMs` | Activates only after continuous dwell; leaving resets it |
| 4 | Plate with `acceptEnemies`: let a live enemy stand on it, then defeat it | Counts while alive; ignored when defeated |
| 5 | Plate with `acceptCreatures`: glowfish or companion | Counts as an occupant |
| 6 | Plate with `acceptPushable` object filters | Only the linked or tagged objects count |
| 7 | Save and reload | Plate state (including hold) persists |

#### M-16 Kelp growth and entanglement (Level 10)

**Automated:** `tests/worlds/PuzzleSystem.test.mjs`, `tests/worlds/PuzzleLevels.test.mjs`.

| # | Action | Expected |
|---|---|---|
| 1 | Satisfy the root-bud sequence and kelp fan | The grown root gate **retracts**; reverse the condition and it **grows back** |
| 2 | Stand where a gate would grow | It does not become solid on top of you; it waits until you leave |
| 3 | Swim into the second kelp tangle | You slow smoothly (no hard snare); one enter and one leave event |
| 4 | Change the current | Frond sway and growth rate respond to it |
| 5 | Save and reload mid-growth | Growth stage persists; contact and flow state reset |

#### M-17 Ice floe rigid-body model (Level 14)

**Automated:** `tests/worlds/PuzzleSystem.test.mjs` (`grep -rln "floe" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | Push a floe, or let a current carry it | It moves and rotates, with damped velocity |
| 2 | Open its basin valve | Buoyancy and drag affect it |
| 3 | Drive floes into platforms and into each other | They collide and settle; none pass through |
| 4 | Try to lose a floe off the map | Bounds and recovery stops bring it back |
| 5 | Save and reload | Position and orientation persist; velocity resets to zero |
| 6 | Finish the crossing | Each floe reaches its own mooring |

#### M-19 Cooperative puzzle roles (Level 21 optional duet cache)

**Automated:** `tests/worlds/PuzzleSystem.test.mjs`, `tests/integration/coop.test.mjs` (`grep -rln "cooperativeGroup" tests/`).

| # | Action | Expected |
|---|---|---|
| 1 | Co-op: Player 1 on the dawn plate, Player 2 on the dusk plate | The group output activates |
| 2 | Both players on the **same** plate | It does **not** activate |
| 3 | One player leaves | It releases, with the release event |
| 4 | Solo play: use the shared release switch | It opens the same cache; the switch state saves |
| 5 | Remove or disconnect Player 2, then rejoin | Occupancy is recalculated; no stuck state |
| 6 | Save and reload | Role occupancy is cleared; the fallback switch persists |
| 7 | Complete Level 21 without the cache | Possible (optional) |

---

### Part 4. Recording results

Copy one block per verification session. Keep the evidence (video, screenshots, logs) in the PR or an issue and link it.

```
Verification session
Commit SHA:        <sha>
Date / tester:     <date> / <name>
OS / browser:      <os> / <browser version>
Audio:             headphones | speakers
Part 0 gate:       npm test [pass|fail]  check [pass|fail]  build [pass|fail]  Actions run: <link>

Item   Automated   Browser   Edge   Evidence link   Result (pass | fail | blocked)   Notes
F-01   ...
F-02   ...
```

#### Promotion rules

- **All steps pass** and the gate is green for the same SHA: change the item's status to **Done** in its backlog, update the Status paragraph with the date and the evidence link, and tick the matching lines in `docs/project/ACCEPTANCE_AND_VERIFICATION.md` and `docs/project/ARCHITECTURE.md`.
- **Any step fails:** keep **Implemented (verification pending)**, open an issue with the exact reproduction, and link it from the backlog entry.
- **Blocked** (for example a level is unreachable): record why. A blocked step is not a pass.

#### Known documentation issues to fix alongside verification

1. `docs/BACKLOG.md` links F-01, F-03 and F-04 to pull requests under `github.com/testuserforme123777-byte/orcagame`, while F-02 links to `github.com/arminkazim7/orcagame`. Confirm the numbered PRs exist in the intended repository and make the links consistent.
2. The F-03 section text and the Summary table disagree on status (see F-03 above).
3. The Gravity wells entry says no Actions run was reported for the merged head. Step 0.5 must produce a green run for the verified SHA.

### W-5 — Breath / survival zones

**Scope:** Main Arctic Ice Shelf campaign Levels 13–15. Echo Trial bonus stages are intentionally excluded from this first slice.

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/BreathSystem.test.mjs tests/integration/breath-survival.test.mjs` from the repository root. Then run the full Part 0 gate (test, check, build and same-SHA Actions). **Expected:** five breathing shafts exist and are contained by each Arctic level's survival bounds; other campaign/bonus levels remain unaffected; air drains/refills at authored rates; warning, grace and damage cadence are consistent; co-op players remain independent; recovery resets transient state; valid portable saves restore; legacy saves default to full air; invalid geometry and inconsistent snapshots are rejected before world mutation.

**Browser steps**

1. Start Levels 13, 14 and 15 in solo mode. Confirm the AIR meter begins full and the five surface breathing shafts are visible and reachable.
2. Swim below the ice away from a shaft. Confirm air drains at the authored rate and the low-air warning appears at 30%.
3. Enter a breathing shaft near the surface. Confirm air refills, the warning clears and no depletion damage can occur while inside the safe pocket.
4. Remain outside a shaft until air reaches zero. Confirm the five-second grace period is visible, then damage occurs at the configured 2.5-second interval.
5. Enter a shaft during the grace period. Confirm air begins refilling and both grace and damage timers clear.
6. Repeat in local co-op. Confirm each player has an independent air meter, can refill independently, and one player's depleted air does not change the other's supply.
7. Trigger a respawn/checkpoint recovery. Confirm that player's air resets to full and no stale depletion timer remains.
8. Export/save and restore a mid-level state. Confirm each saved air value and grace timer is restored; legacy W-5 snapshots without a breath payload initialize to full air.
9. Verify levels outside the Arctic campaign and all bonus stages do not activate the W-5 system. Check meter contrast, warning readability, and HUD overlap at supported viewport sizes.

**Edge cases.** Test each playable character against the same route timing; pause/resume during low-air and grace states; enter a shaft on the exact frame air reaches zero; leave and re-enter a shaft repeatedly; remove/rejoin a co-op player; load a legacy save without breath data; reject snapshots with warning/timer contradictions. Check the AIR HUD at supported viewport sizes and under Achromatopsia/Deuteranopia emulation.

**Evidence.** Capture one solo Level 13 sequence from full air through refill and one co-op sequence showing independent meters. Record browser/OS, viewport/DPR, character choices, console output and exact commit SHA.

**Pass criteria:** All five breathing holes are reachable from the authored route; no player is damaged before the grace period expires; a breathing hole reliably cancels depletion; solo/co-op behavior and portable-save restoration are deterministic. Mark W-5 **Done** only after every browser step, edge case and the same-SHA automated/Actions gate pass.

### W-6 — Crush depth and pressure domes

**Scope:** Hadal Depths campaign Levels 16–18 only. The entry dome is powered from level start; later domes are activated by the linked puzzle devices. Pressure bursts remain independent puzzle forces.

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/PressureDomeSystem.test.mjs tests/integration/pressure-domes.test.mjs` from the repository root. Then run the full Part 0 gate (test, check, build and same-SHA Actions). **Expected:** pressure exposure increases only inside the authored deep band and outside powered domes; all nine puzzle-linked domes across Levels 16–18 reference real puzzle devices and protect only when their exact authored condition is met; entering an active dome reduces exposure; co-op slots remain independent; dome geometry stays inside zone bounds; inconsistent versioned pressure snapshots are rejected before restore; legacy snapshots without pressure state start at zero exposure.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Levels 16, 17 and 18 in solo mode; swim into the deep band near the start | A clearly marked entry dome is powered; exposure is stable inside it and begins rising outside it |
| 2 | Leave a powered dome and remain in the deep band | Exposure rises, the warning appears at 60%, and the player receives a visible five-second grace period at maximum exposure before periodic damage |
| 3 | Return to a powered dome before or during grace | Exposure falls; once it drops below maximum, grace and damage timers clear and no pressure damage is applied inside the dome |
| 4 | Reach the first puzzle-linked dome while its linked device is inactive | The dome is visibly offline and does not protect the player |
| 5 | Complete the linked puzzle prerequisite | The dome powers on with a distinct visual state; entering it reduces exposure |
| 6 | Repeat the route through all authored domes in each Hadal level | Every dome is reachable from the preceding safe area within the exposure/grace budget; required puzzle interactions remain possible |
| 7 | Repeat in local co-op with players separated | Each player has an independent exposure meter and recovery state; one player's dome entry does not clear the other's exposure |
| 8 | Trigger respawn/checkpoint recovery and restore a mid-level save | The respawning player resets to zero exposure; a saved exposure/grace state restores correctly; legacy snapshots without pressure data start safe |
| 9 | Start Levels 15 and 19 and an Echo Trial | No crush-depth meter, dome visuals or pressure damage appear outside Levels 16–18 |

**Edge cases.** Test entering a dome at maximum exposure, leaving before exposure has fully recovered, a linked device changing state while a player is inside the dome, co-op partner removal/rejoin, a large frame step, and an invalid saved exposure value. Confirm pressure burst emitters still propel players/objects and interrupt only their authored targets; they must not alter crush-depth exposure.

**Pass criteria:** Every mandatory route between domes is traversable without unavoidable damage; offline domes never provide protection; powered domes visibly and mechanically reduce exposure; no pressure exposure leaks into other realms or bonus stages; solo/co-op and save/restore behaviour are deterministic. Keep W-6 **In progress** until all browser steps and the same-SHA automated gate pass.


### W-7 — Norn's Shade

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/NornsShadeSystem.test.mjs tests/integration/norns-shade.test.mjs`. Then run the full Part 0 gate (test, check, build and same-SHA Actions).

| # | Action | Expected |
|---|---|---|
| 1 | Solo Level 19: press R, move to the memory plate, remain there briefly, then press R again | A bounded trace is recorded; recording does not interrupt normal movement |
| 2 | Press T and let playback finish | A translucent shade follows the recorded path and remains at its final position |
| 3 | Leave the shade on the memory plate and swim to the cache switch | The shade holds the plate; the optional cache switch becomes usable |
| 4 | Complete the three-rune main objective without using the cache | Campaign completion remains possible; the shade route is optional |
| 5 | Record and play an interaction with the authored memory sigil | The replayed activation is accepted only for the allowlisted device and visibly pulses |
| 6 | Attempt replay on an unlisted device, outside interaction range, before its prerequisite, or out of sequence | No state change or side effect occurs |
| 7 | Record beyond the maximum duration and attempt excess interactions | Trace remains within 8 seconds, 160 samples and 24 interactions |
| 8 | Co-op: both players record and play separate traces | Each shade follows its owner's trace; one player's recording does not overwrite the other's |
| 9 | Co-op: place a shade on a role plate that requires a live player | Shade occupancy does not satisfy the cooperative role |
| 10 | Save and restore with a completed trace and during playback | Trace validates and persists; playback restarts from its beginning; invalid snapshots are rejected before restore |
| 11 | Load a legacy Level 19 save without shade data; change level and return to menu | Legacy save loads; no stale shade remains |
| 12 | Check the HUD and shade silhouette at supported viewport sizes | Controls and shade remain readable and distinct from live players |

**Pass criteria:** All local automated checks and browser steps pass on the same commit; no shade can bypass authored interaction prerequisites or count as a second live player; the Level 19 cache remains optional. Keep W-7 **Implemented (verification pending)** until the evidence is recorded.

### Acoustic Memory Chambers — Optional Level 7 Echo Caverns secret

**Automated.** Run `node --experimental-default-type=module --test tests/worlds/AcousticMemoryChambers.test.mjs tests/integration/acoustic-memory-audio.test.mjs tests/worlds/PuzzleSystem.test.mjs tests/worlds/PuzzleLevels.test.mjs` from the repository root. Then run the full Part 0 gate (test, check, build and same-SHA Actions). **Expected:** sonar records only from inside the authored chamber; pulse and per-pulse echo buffers stay within authored caps; co-op slots share the memory without losing original origins; playback is ordered, bounded, cancellable and uses synthesized panned sonar pings; required stone/hollow returns from separated origins reveal the optional memory cache; normal sonar cannot reveal the locked cache; restore clears temporary recordings and playback; the cache remains outside the required Level 7 objective.

**Browser steps**

| # | Action | Expected |
|---|---|---|
| 1 | Start Level 7 and explore to the Echo Memory Chamber near the crystal arch | The outlined chamber, memory console and Q/E prompt are visible; the main three-beacon objective is unchanged |
| 2 | Press Q from a position inside the chamber | The console count increments; the sonar response still reveals normal eligible devices and uses the existing material signatures |
| 3 | Swim to a second position separated from the first and press Q again | The second origin is recorded; the count reflects two distinct pulse positions |
| 4 | Return to the console and press E | Captured pulse wavefronts replay in their original order, followed by dashed material-return traces; the player sees the original pulse positions and hears synthesized replay pings |
| 4a | Repeat with Sound Radar muted | Visual replay still works and replay pings are suppressed, without muting unrelated sound effects |
| 5 | Wait for playback to finish | If both required material signatures and separated origins were captured, the hidden cache becomes visible for its authored window; it is not activated automatically |
| 6 | Repeat with two pulses from nearly the same position, or omit one required surface return | Playback completes but the cache remains hidden |
| 7 | Press E during playback at the console | Playback stops, recorded pulses remain available and no cache reveal is granted by the interrupted replay |
| 8 | Repeat in co-op with each player pulsing from a different position | The buffer is shared; replay shows both origins, retains each player's slot identity and pans replay pings from each original slot |
| 8a | Mute Sound Radar while keeping sound effects enabled | No replay sonar pings play; the call-response start and cache success cues remain governed by sound-effects mute |
| 9 | Save/restore or leave and re-enter Level 7 during recording/playback | Temporary recording and playback clear safely; solved/activated cache state uses ordinary puzzle save/restore |
| 10 | Complete the three-beacon objective without using the memory chamber | Level 7 remains completable; the memory cache is optional |
| 11 | Complete the three-beacon objective first, then return to replay the memory and interact with the revealed cache | The optional cache remains available after main puzzle completion and activates only on player interaction |

**Edge cases.** Test empty and one-pulse buffers; rapid Q press/release; buffer rollover beyond four pulses; maximum echoes per pulse; a large update step during replay; cancel on the same frame as the next replay; co-op pulses in the same frame; restore while playback is active; a legacy save missing the optional cache device; and invalid authored bounds, console position, surface IDs, reveal target and limits. Confirm a replay never emits player.sonarPulse, changes device state or creates duplicate reveal events.

**Evidence.** Capture a Level 7 solo/co-op recording and replay, one failed same-origin replay, the optional cache reveal and the untouched main objective. Record browser/OS, console output and exact commit SHA. Browser acceptance is not established by automated tests.

**Pass →** Keep Acoustic Memory Chambers at **Implemented (verification pending)** until the focused/full automated gate, local test/check/build gates and every browser step pass. Do not make it mandatory for the campaign.
