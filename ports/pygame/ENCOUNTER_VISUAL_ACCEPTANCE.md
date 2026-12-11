# Enemy and guardian encounter acceptance

This checklist is the manual acceptance record for the Pygame port. Automated tests validate deterministic rules and sprite rasterization; they do not prove that the encounters are readable, fair or playable in the desktop and browser builds.

## Source-parity review

Reference implementation: `src/enemies/entities.js`, `src/enemies/index.js`, `src/enemies/difficulty.js`, `src/enemies/bosses.js`, `src/enemies/EnemySprites.js` and `src/enemies/BossSprites.js`.

| Regular enemy | Source-authored behaviour to verify | Visual state to observe |
|---|---|---|
| Walker | Platform patrol, gravity/landing, contact damage and optional stomp defeat | Move, hurt and disappear on defeat |
| Flyer | Hovering patrol without gravity | Move and hurt |
| Shooter | Horizontal-range check and aimed projectile | Idle, telegraph and projectile release |
| Angelfish | Slow hovering patrol | Move |
| Clownfish | Fast zig-zag patrol | Direction changes and move |
| Piranha | Short wind-up followed by a targeted bite | Telegraph then attack |
| Swordfish | Targeted wind-up and fast charge | Telegraph then attack |
| Barracuda | Longer wind-up and targeted dash | Telegraph then dash |
| Razorfin | Periodic reversal and burst-speed dash | Telegraph and attack |
| Lionfish | Three-way venom-spine fan | Telegraph and projectile fan |
| Lanternfish | Single glowing lure projectile | Telegraph and projectile |
| Electric ray | Aimed electric bolt within its range | Idle/telegraph and projectile |
| Undertow eel | Nearest-diver selection, wind-up and lunge | Telegraph then lunge |
| Bubble mine | Pulsing six-way burst when a diver enters range | Idle then attack |
| Frost wisp | Vanish, reposition beside a diver, then three aimed shards | Vanish/attack and shard fan |

Verify the source-defined level bands, spawn counts, easy/hard speeds, hard-mode contact damage, projectile speed and fire-rate scaling. In co-op, move the two divers to different distances and confirm that targeting chooses the nearest active diver while contact/projectile damage can affect either diver independently.

| Campaign guardian | Level / realm | Source attack family | Additional encounter checks |
|---|---:|---|---|
| Coral Warden | 3 / 1 | Fire lob | Two aimed arcing fireballs; three in phase two |
| Ruin Colossus | 6 / 2 | Ice spread | Five aimed shards; retain spread and readable telegraph |
| Abyss Emperor | 9 / 3 | Dash charge | Projectile, telegraph, bounded horizontal dash and recovery |
| Kelp Guardian | 12 / 4 | Radial summon | Jittered radial volley and periodic minion summon |
| Ice Leviathan | 15 / 5 | Teleport barrage | Reposition within arena and radial barrage; two hops in phase two |
| Hadal Sovereign | 18 / 6 | Dash charge | Pressure-interruptible wind-up, bounded recovery and correct pressure response |
| Frost Jötunn | 21 / 7 | Ice spread | Five aimed shards, correct damage and hard-mode health |

For every guardian, verify the level's authored puzzle prerequisite (and guardian station where present), shielded-shot rejection, exposed-core damage, phase transition, defeat animation, one-time defeat event, exit unlock and correct boss identity/name. Confirm hard-mode health is exactly twice easy-mode health and that phase two uses the source attack cadence.

## Desktop and browser visual comparison

Use the same viewport and game state in both builds. Capture at 960×540 and 1280×720 where supported.

- [ ] All 15 regular enemy sheets and all seven campaign guardian sheets load; no `SPRITES FAILED TO LOAD` warning appears.
- [ ] Sprite scale, facing direction, animation timing and state transitions are consistent with the source build.
- [ ] Transparent edges remain clean; no opaque SVG background, clipping or visible colour-fringe appears.
- [ ] Each world hue filter matches the source world index; hard mode adds saturation and contrast without changing alpha.
- [ ] Enemy and boss projectiles retain their source colour, direction, speed, damage and gravity.
- [ ] Guardian telegraphs remain visible against every realm background and are not obscured by the boss sprite or HUD.
- [ ] Boss health/name UI identifies the matching guardian and remains legible at both viewport sizes.
- [ ] Arena bounds contain boss movement, teleport positions and dash recovery.
- [ ] Co-op targeting and per-diver damage behave the same in desktop and browser builds.
- [ ] No sustained frame-time drop occurs during the busiest multi-enemy and guardian projectile patterns.

## Run commands

From `ports/pygame/`:

```powershell
py -m pytest tests/test_enemy_encounters.py tests/test_bosses.py tests/test_enemy_sprite_loading.py tests/test_boss_sprite_loading.py
py -m pytest
py -m compileall -q main.py orca_game tests
py main.py
py -m pygbag .
```

Record desktop and browser results separately. Mark a checklist item complete only after observing it in both builds; automated tests alone do not satisfy the visual/playthrough checks.
