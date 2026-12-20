# Enemy runtime and development reference

This is the developer-facing reference for enemy implementation, encounter eligibility, persistence and verification. Player-facing enemy descriptions and first-appearance levels live in the root [README](../README.md#enemies-and-guardians); keep that guide concise and avoid duplicating implementation details here.

## Player-facing roster and encounter eligibility

The canonical enemy names, player-facing descriptions and first-eligible campaign levels are maintained in the root [README enemy guide](../README.md#enemies-and-guardians). Keep that roster in one place; this document records the runtime contracts and developer verification that the player guide intentionally omits.

Enemy selection is probability-weighted and level-gated. A type's first-eligible level means it may enter the spawn pool from that level onward; it does not guarantee that every encounter will include it. Hard difficulty increases enemy count and speed and uses the configured faster attack-rate scale.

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
5. The player-facing roster and first-eligible-level table in the root `README.md`; update this developer reference only when runtime contracts or implementation guidance change.

## Verification

Run focused headless tests from the repository root:

```sh
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_enemies.py tests/test_enemy_encounters.py tests/test_enemy_sprites.py tests/test_enemy_sprite_loading.py
python -m compileall -q main.py orca_game tests
```

These tests verify Pygame enemy behavior and sprite contracts. Visual balancing and desktop/Pygbag browser playtesting remain separate checks.