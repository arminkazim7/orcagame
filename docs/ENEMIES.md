# Enemy runtime and development reference

This is the developer-facing reference for enemy implementation, encounter eligibility, persistence and verification. Player-facing enemy descriptions and first-appearance levels live in the root [README](../README.md#enemies-and-guardians); keep that guide concise and avoid duplicating implementation details here.

## Regular enemy encounter eligibility

Orca Adventure has **15 regular enemy types** and 15 registered boss encounters (seven campaign guardians, seven Echo variants and the finale). Regular enemies share contact damage, stomp defeat, projectile-hit handling and difficulty scaling; fish add species-specific movement or attacks.

## Regular enemy roster

| Type | Introduced | Behavior |
|---|---:|---|
| Walker | Level 1 | Platform patrol; turns at platform boundaries |
| Flyer | Level 1 | Hover patrol |
| Shooter | Level 4 | Ground patrol and aimed projectile shots |
| Razorfin | Level 6 | Fast aerial patrol with burst dash |
| Electric Ray | Level 7 | Hovering patrol and aimed electric bolts |
| Undertow Eel | Level 8 | Telegraphs and lunges toward the player |
| Bubble Mine | Level 10 | Stationary bob and radial bubble burst |
| Frost Wisp | Level 16 | Blink/reposition and three-shard attack |
| Clownfish | Level 2 | Erratic zigzag swimmer |
| Piranha | Level 4 | Close-range bite dash |
| Angelfish | Level 6 | Slow hovering patrol |
| Swordfish | Level 9 | Telegraphs a targeted charge |
| Lionfish | Level 12 | Fires a three-spine spread |
| Lanternfish | Level 14 | Fires a luminous single bolt |
| Barracuda | Level 19 | Hunts and performs a targeted dash |

Enemy selection is probability-weighted and level-gated. The introduction level means the type becomes eligible in the spawn pool; it does not guarantee every encounter will include it. Hard difficulty increases enemy count and speed, and uses the configured faster attack-rate scale.

## Runtime and implementation contracts

### Pygame encounter contract

Pygame enemies and guardians use `orca_game/enemies.py`, `orca_game/bosses.py`, `orca_game/bonus/` and the shared sprite manifests/loaders. Regular encounters must support nearest-diver targeting in co-op, stomp/contact/projectile damage, easy/hard tuning and validated resume snapshots. Campaign guardian implementations must preserve source IDs, health scaling, phase timing, weakness windows and defeat lifecycle. Echo and Convergence encounters use their dedicated bonus rule engines and must keep rule-specific timers, markers and private state separate from source campaign boss state.

### Save/load contract

Enemy snapshots are plain data and must retain the type-specific AI state needed to resume behavior:

- Clownfish: zigzag timer
- Piranha: bite cooldown/state/timer and bite velocity
- Swordfish: charge cooldown/state/timer, velocity, range and target coordinates
- Lionfish: spine cooldown/timer/range
- Lanternfish: lure cooldown/timer/range
- Barracuda: chase cooldown/state/timer, velocity, range and target coordinates

When adding an enemy type, update all of the following together, including the player-facing roster and introduction-level table in the root README:

1. `orca_game/enemies.py` — entity factory, dimensions, health, movement, attack state and palette.
2. `orca_game/enemy_sprites.py` — state-to-row mapping and sprite loading.
3. `orca_game/save_data.py` and `orca_game/resume_data.py` — migration and resume validation for any new runtime state.
4. `tests/test_enemies.py`, `tests/test_enemy_encounters.py` and the relevant sprite tests — spawn eligibility, behavior, save/restore validation and rendering coverage.
5. `docs/ENEMIES.md` and the player-facing enemy roster.

## Verification

Run focused headless tests from the repository root:

```sh
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_enemies.py tests/test_enemy_encounters.py tests/test_enemy_sprites.py tests/test_enemy_sprite_loading.py
python -m compileall -q main.py orca_game tests
```

These tests verify Pygame enemy behavior and sprite contracts. Visual balancing and desktop/Pygbag browser playtesting remain separate checks.