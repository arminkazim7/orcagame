# JavaScript live-save import: conversion contract

Status: implementation in progress. This document records the source/target schema boundary so live imports do not silently discard simulation state.

## Scope

The importer must recognize all JavaScript active-run families:

- Campaign levels 1–21
- Echo stages 1–7
- The Convergence finale (JavaScript bonus stage 8 / final-stage marker)
- Solo and local co-op profiles

The source is SaveManager v1–v3. The target is the Pygame resume schema in `orca_game.resume_data` (currently version 1).

## Source snapshot

A JavaScript save contains top-level run data (difficulty, score, lives, death count, checkpoint, power-up state), `gameplayState.player`, and optionally `gameplayState.world`.

The world snapshot contains level identity, elapsed time, camera position, completion, optional puzzle/breath/pressure/shade snapshots, collectible flags, and an encounter snapshot. The encounter schema (version 3) contains enemies, projectiles, particles, bosses, and active boss identity.

## Target snapshot

Pygame resume snapshots require a complete dataclass-shaped player (and partner for co-op), counters, collected IDs, projectile list, puzzle runtime state, and stage-specific state:

- Campaign: WalkerSystem and BossSystem snapshots; optional specialized puzzle state and Norn shade traces.
- Echo/Convergence: EchoEncounter guardian, projectile, and RNG state.
- All runs: exact Pygame world/stage identity and validated puzzle object shape.

## Conversion rules

1. Validate the entire JavaScript document before writing either progress or resume storage.
2. Never reinterpret JavaScript enemy/boss/projectile objects as Pygame entities by copying dictionaries. Their identifiers, required fields, AI timers, colors, and encounter validators differ.
3. Preserve source difficulty, score, lives, deaths, checkpoint, player pose, and character selection only after validating their ranges and mapping them to target fields.
4. Map world level identity explicitly. JavaScript final-stage and Echo stage markers must not be inferred solely from the numeric level (Echo levels can overlap campaign level numbers).
5. Translate puzzle state by authored device/object IDs and target puzzle definitions. Reject unknown IDs, missing required devices, or unsupported dynamic fields; do not silently reset puzzle progress.
6. Translate campaign encounter state only through explicit per-entity adapters that produce a valid Pygame WalkerSystem/BossSystem snapshot. Particles may be safely omitted only if the Pygame runtime treats them as non-gameplay visual effects.
7. Echo and Convergence imports require a dedicated adapter for guardian AI and RNG state. A JavaScript boss snapshot is not an EchoEncounter snapshot.
8. Co-op must restore both player actors or fail with a clear message. Do not silently downgrade to solo.
9. A completed source world must map to a valid target victory state; otherwise reject it.
10. On any conversion/validation failure, retain the existing Pygame profile and resume stores unchanged. The profile-only import remains available as an explicit fallback.

## Current parity assessment

| Source data | Target mapping | Status |
| --- | --- | --- |
| Player pose and character | Pygame Player dataclass | Straightforward field adapter; still requires bounds and character validation |
| Score, lives, deaths, elapsed time | Pygame run counters | Straightforward after range validation |
| Checkpoint and collectibles | Pygame checkpoint / collected IDs | Requires coordinate and authored-ID mapping |
| Campaign puzzle devices and moving objects | Per-level Pygame puzzle classes | Not generic: device IDs and runtime state shapes differ by level |
| Breath / pressure systems | Pygame BreathSystem / PressureDepthSystem | Requires level-specific field mapping |
| Norn shade traces | Pygame NornsShadeSystem | Separate schema and validation |
| Campaign enemies and bosses | WalkerSystem / BossSystem | Separate entity schemas and AI state; explicit adapters required |
| Echo guardian and projectiles | EchoEncounter | Different guardian state and RNG representation |
| Convergence | Echo stage 8 runtime | Must be validated as final-stage identity, not campaign level 21 |
| Co-op partner | Pygame partner Player | Must be present and restored when source run is co-op |

## Acceptance criteria

- Fixtures from real JavaScript exports for every campaign level, each Echo stage, and Convergence.
- Solo and co-op fixtures.
- Round-trip tests asserting gameplay-relevant state, not just successful parsing.
- Negative fixtures for mismatched stage identity, missing puzzle devices, unknown enemy types, malformed RNG, and unsupported co-op state.
- Import failure must not mutate either existing persistent store.
- Desktop and browser import flows both tested.
