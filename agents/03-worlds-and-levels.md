# Agent 3 — Worlds, Campaign Levels, and Terrain

Own `src/worlds/`. The canonical configuration currently defines **21 regular levels in seven worlds**, with three levels per world, plus seven bonus stages and a final stage. The previous five-world/15-level brief is obsolete.

## Configured worlds and boss IDs
1. Coral Coast — levels 1–3 — `coral-warden`
2. Sunken Ruins — levels 4–6 — `ruin-colossus`
3. Deep Sea Trench — levels 7–9 — `abyss-emperor`
4. Kelp Forest — levels 10–12 — `kelp-guardian`
5. Arctic Ice Shelf — levels 13–15 — `ice-leviathan`
6. Hadal Depths — levels 16–18 — `hadal-sovereign`
7. Nordic Realms — levels 19–21 — `frost-jotunn`

Use `GAME_CONFIG.worlds`, `GAME_CONFIG.progression`, `BOSS_UNLOCKS`, and the authored level data as the source of truth for IDs and counts.

## Current module responsibilities
- `WorldSystem.js` owns active-level lifecycle, world updates, collectibles, checkpoint interactions, boss encounter integration, combat resolution, progression integration, and world state serialization/restoration.
- `levels.js` creates regular, bonus, and final-stage level data.
- `level-data.js` contains authored campaign data.
- `LevelRenderer.js` renders level terrain and scenery.
- `CombatResolver.js` bridges player damage and lives.

## Responsibilities
- Maintain distinct visual identity and meaningful traversal variation across all seven worlds.
- Keep level starts/exits, platforms, enemy spawn points, collectibles, checkpoints, hazards, and boss transitions consistent with the schemas consumed by `WorldSystem`.
- Preserve the seven-stage bonus campaign and final-stage unlock flow.
- Keep checkpoint and serialized world-state behavior compatible with save/load.
- Coordinate platform geometry and collision expectations with player/physics and enemy modules.

Do not document unimplemented APIs by analogy. Verify exports and call sites before changing the interface contract; deliver tests for level data, lifecycle, progression gates, and rendering behavior.
