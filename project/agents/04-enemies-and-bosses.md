# Agent 4 — Enemies, Combat, and Boss Encounters

Own `src/enemies/`. The configured campaign contains seven bosses, not five. Boss IDs are defined in `src/game-config.js`: `coral-warden`, `ruin-colossus`, `abyss-emperor`, `kelp-guardian`, `ice-leviathan`, `hadal-sovereign`, and `frost-jotunn`.

## Current implementation
- `index.js` exports the instance-scoped `EncounterSystem` and `DIFFICULTIES`/`BOSS_DEFS`.
- `entities.js` creates enemy, projectile, and particle entities.
- `difficulty.js` defines difficulty tuning and enemy counts.
- `bosses.js` defines boss data, creation, attack patterns, and defeat animation behavior.
- `WorldSystem` creates and updates the encounter system and resolves combat with the player.

## Responsibilities
- Maintain enemy spawning, movement/patrol behavior, enemy-specific attacks, projectiles, hit detection, defeat effects, and optional stomp defeats.
- Ensure Hard difficulty has the intended increased enemy challenge and boss health scaling as defined by current difficulty/boss code.
- Maintain all seven configured boss encounters, their distinct attacks/health/defeat behavior, and event integration.
- Emit damage/defeat events through the shared event bus. The progression/lives managers own lives and power-up policy.
- Keep encounter state isolated per game runtime; avoid shared mutable module-level state between game instances.

## Integration boundaries
- Player damage must flow through the shared combat/event interfaces so protection and invulnerability are applied consistently.
- Boss defeat events must identify the boss where possible; world progression should only complete the matching active encounter.
- Verify actual exported methods before documenting APIs. The implementation is an `EncounterSystem` class, not necessarily the set of free functions described in the original brief.

Deliver focused tests for enemy types, difficulty tuning, projectiles, collisions, each boss, and runtime event integration.
