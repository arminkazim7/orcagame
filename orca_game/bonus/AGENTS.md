# AGENTS.md — `orca_game.bonus` (Echo 1–7 and The Convergence)

Port of the archived JavaScript Echo-guardian rules and bonus levels. For direct source comparison, consult tag `javascript-final` (`src/enemies/bonusBosses.js` and `src/worlds/`); use `docs/PARITY_AND_ACCEPTANCE.md` and `docs/level-design/` for consolidated Pygame-facing requirements. Port-wide rules: repository `AGENTS.md`.

# Package overview

This internal `orca_game.bonus` subpackage contains the Python translation of the seven Echo bonus levels and the final Convergence arena.

## Contents

- `create_bonus_level(1..7)`: builds each authored Echo course from its corresponding campaign boss dive, preserving the bonus puzzle, altered hazards/platforms, pickups, backdrop, and Echo guardian ID.
- `create_final_level()`: builds the endgame Convergence course, puzzle, arena and Primordial Convergence encounter.
- `create_boss(...)`, `update_boss(...)`, `damage_boss(...)`: run the seven distinct Echo guardian rules and the seven-motif Convergence attack cycle.
- `bonus_hud(...)` and `validate_bonus_state(...)`: provide encounter captions and bounded JSON-compatible encounter-state validation.

The seven Echo rules are tide-cycle, echo-recall, void-veil, thorn-regrowth, mirror-ward, pressure-wake and rune-sequence. Boss state is kept in plain dictionaries so callers can serialize it.

## Quick start

```python
from orca_game.bonus import create_bonus_level, create_final_level, create_boss, BossApi, update_boss

echo = create_bonus_level(1)
arena = echo["boss"]["arena"]
boss = create_boss(echo["boss"]["id"], arena)
api = BossApi(
    fire_projectile=lambda x, y, vx, vy, options: None,
    player_bounds={"x": 360, "y": 400, "w": 24, "h": 24},
    arena=arena,
)
update_boss(boss, 1 / 60, api)

final = create_final_level()
convergence = create_boss(final["boss"]["id"], final["boss"]["arena"])
```

## Validation

From the repository root:

```bash
python -m pip install pytest
python -m compileall -q orca_game/bonus tests/test_bonus.py
python -m pytest -q tests/test_bonus.py
```

The automated suite checks all seven Echo level records, required-device references, boss-rule updates and phase behavior, difficulty scaling, and the final Convergence puzzle/guardian. It does not claim visual or gameplay acceptance in the Pygame app.


## Additional verified Echo runtime requirements (2027-01-01)

- Seven Echo stages and Convergence remain a separate bonus grouping; never assign regular campaign identity or campaign badge/progression side effects.
- Each Echo guardian retains its distinct rule engine, phase/window state, attack cadence and HUD caption. Convergence is a distinct finale identity combining the seven signature motifs.
- Bonus builders return fresh mutable level data; shared authored templates must not be mutated by construction or a prior run.
- Encounter state used for resume/import is JSON-compatible and validated against registered guardian/stage identity before restoration. Invalid phase cursors, timing ranges or cross-guardian state fail closed before live mutation.
- Runtime adapters preserve projectile ownership, collision routing to either diver, stage-specific puzzle requirements and deterministic update order. Echo sprite identity remains distinct from base combat-mechanics identity.
- Focused tests do not establish full browser playthrough, animation quality, visual parity or manual co-op acceptance; record these separately.


## Per-file bonus requirements (traceability)

| File | Requirement | Existing status note |
|---|---|---|
| `orca_game/bonus/__init__.py` | Export the stable public API for Echo level builders, guardian rules and authored bonus data without runtime side effects. | Requirement added here; bonus API tests. |
| `orca_game/bonus/bosses.py` | Implement seven Echo guardian rule engines and Convergence behavior with isolated JSON-able rule state, damage rules and HUD captions. | Requirement added here; bonus runtime tests. |
| `orca_game/bonus/data.py` | Preserve authored Echo/Convergence level, backdrop, puzzle and guardian constants as source-compatible static data; do not mutate shared templates. | Requirement added here; bonus data parity tests. |
| `orca_game/bonus/levels.py` | Build seven Echo levels and final Convergence arena from authored source data without leaking mutations between builds. | Requirement added here; bonus level tests. |
| `orca_game/bonus/AGENTS.md` | Define local source-of-truth, architecture, safety, testing, asset, workflow and handoff requirements for contributors to this scope. | File/path identified; payload-level or runtime verification remains pending. |
