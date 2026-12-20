# PP-12 — Deep Sea Trench darkness and lantern lighting: specification

Moved verbatim from `AGENTS.md` on 2026-12-19. The work was implemented in PR #459 (see `renderer.py` and `environment.py`);
the text below was the work order, so "Port changes" is written in the future tense. Status and open acceptance are tracked
in `AGENTS.md` (package PP-12).

Self-contained specification (derived from `BioluminescenceSystem.js`, `levels.js` and `LevelRenderer.js`; the JavaScript source is not needed). Visual only: no gameplay, save or scoring effect. Applies to levels 7, 8 and 9 (Deep Sea Trench); every other level has no darkness.

**Level configuration (per level 7–9):** `enabled` true, `ambient_alpha` 0.72, `player_radius` 184, `spore_radius` 96, plus these authored sources (world coordinates; `x`, `y` = light centre, kind is a label only):

| Level | id | x | y | radius | kind |
|---|---|---|---|---|---|
| 7 | trench-glowfish-west | 520 | 300 | 138 | glowfish |
| 7 | trench-glowfish-east | 2360 | 270 | 152 | glowfish |
| 7 | trench-glow-sponge | 4210 | 250 | 116 | sponge |
| 8 | abyss-glowfish-west | 960 | 315 | 142 | glowfish |
| 8 | abyss-glow-crystal | 2300 | 300 | 126 | crystal |
| 8 | abyss-glow-sponge | 4200 | 250 | 118 | sponge |
| 9 | rift-glowfish-west | 1250 | 315 | 144 | glowfish |
| 9 | rift-glow-crystal | 2460 | 280 | 132 | crystal |
| 9 | rift-glowfish-east | 3830 | 300 | 148 | glowfish |

**Per-frame light list (order matters, hard caps):** `MAX_LIGHTS` 12, `MAX_PLAYER_LIGHTS` 2, `MAX_AUTHORED_LIGHTS` 8, `MAX_RADIUS` 280.
1. Up to two player lanterns: for each living player in order, centre = player centre (`x + w/2`, `y + h/2`), radius = `clamp(player_radius, 1, 280)` (fallback 176 when not finite), id `player-lantern-{n}`. Dead players give no light.
2. Authored sources in order, only finite `x`, `y`, `radius > 0`, at most 8, radius capped at 280.
3. Then spores: each live player seedshot projectile (kind `seedshot`, not consumed, alive) while the list is under 12; centre = projectile position, radius = `clamp(spore_radius, 1, 112)` (fallback 92).
Ambient alpha = `clamp(ambient_alpha, 0, 0.82)` (fallback 0.66 when not finite); if it is 0 or there are no lights, draw nothing. Light obstacles are the level platforms, keeping only those with finite `x, y, w, h`, `w > 0`, `h > 0` and `blocksLight != false`.

**Visibility polygon per light (`traceLightVisibility`):** radius `r = min(280, radius)`. Start with 32 evenly spaced angles `i/32 × 2π`. For every obstacle corner add three angles: the corner angle from the light, −0.0001 and +0.0001. Sort angles ascending. For each angle cast a ray from the light centre; its distance is `r`, reduced to the nearest hit among all obstacles (slab ray-rectangle test, epsilon 1e-6; a ray starting inside a rectangle, or hitting only at distance ≤ epsilon, counts as no hit). The polygon vertex is `centre + direction × distance`. Fewer than three vertices means the light is skipped.

**Drawing (after the world and entities, before the HUD):** a viewport-sized layer filled with `rgba(1, 7, 24, ambient_alpha)`. For each light that overlaps the screen (centre ± radius intersecting the viewport): clip to its visibility polygon (camera-offset), then erase a circular radial gradient from the centre to `radius` with alpha stops 1.0 at 0, 0.88 at 0.72 and 0.0 at 1.0 (erase, i.e. destination-out). Blit the layer over the frame. Finally outline every level hazard rectangle in `rgba(235, 246, 255, 0.24)` with a 2 px line so hazards stay faintly visible in the dark (shape, not colour, carries the cue). In Pygame, build the darkness layer as an `SRCALPHA` surface and erase with a per-light alpha mask (precompute the radial alpha table per radius; apply the polygon clip as a polygon mask), and keep the per-frame cost bounded by the 12-light cap.

**Port changes:** add a `bioluminescence` block (with the sources above) to the level data for levels 7–9 and to the PP-5 fixture; add the light list, visibility polygon and darkness draw as a visual-only module with unit tests for the light caps and ordering, radius and ambient clamps, ray/rectangle visibility (a platform blocks light behind it; `blocksLight: false` does not) and an unchanged game state hash with darkness on or off. The existing decoration glows in `environment.py` remain for decoration kinds only and must not replace the darkness mask.
