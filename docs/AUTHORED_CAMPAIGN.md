# Authored campaign layouts

The integrated campaign has **21 independently authored regular levels** in `src/worlds/level-data.js`. Each numbered entry defines world-space platform segments, hazards, decorations, enemy spawn points and pickup coordinates. `src/worlds/levels.js` validates the requested level number and constructs the runtime level object; it does not generate regular layouts from route templates or apply level-number offsets.

Seven regular-world themes are defined alongside the authored data and consumed by `LevelRenderer`: 

- Coral Coast — coral and reef terrain
- Sunken Ruins — stone, columns and temple details
- Deep Sea Trench — basalt and luminous crystals
- Kelp Forest — roots, kelp and flowers
- Arctic Ice Shelf — ice formations and snow details
- Hadal Depths — dark hadal terrain and bioluminescent vents
- Nordic Realms — frozen fjords, runes and mythic architecture

Each regular world owns three consecutive campaign levels. The final level in each regular world is its guardian encounter. The separate seven-stage Echo campaign and The Convergence finale are grouped for players as **World 8 — Bonus stages** and are constructed by dedicated factories in `src/worlds/levels.js`; they are not numbered entries in the 21-level regular campaign layout array.

## Terrain and encounter authoring

Terrain uses separated solid floor sections and one-way platforms. Gaps between floor sections are intentional fall hazards: falling below the playable world costs a life and respawns at the active checkpoint or level start. Spikes and vents are authored per level and apply damage through the shared combat event bus.

Enemy spawn points refer to authored coordinates and platform indices. The encounter system retains difficulty-based enemy counts and type selection, while using authored spawn coordinates when they are available.

The encounter roster has 15 regular types, introduced progressively from level 2 through level 19. Fish-specific movement/attack state is validated and persisted in portable saves; see `docs/ENEMIES.md` for the type roster, introduction gates, behavior and the checklist for adding new enemy types.

## Adding or changing a level

When adding a regular level:

1. Add its next numbered entry to `AUTHORED_LEVELS` in `src/worlds/level-data.js`.
2. Assign it to the correct three-level world in `src/game-config.js`.
3. Give it its own platforms, hazards, decorations, enemy spawn points and pickups.
4. Keep stable IDs unique within the level.
5. Ensure each spawn point's platform index refers to a platform in that level's `platforms` array.
6. Ensure pickup/checkpoint/badge coordinates are reachable and supported by appropriate platforms.
7. Update tests and player-facing documentation whenever the campaign contract changes.

Do not edit historical agent briefs as substitutes for current source, tests or architecture status.
