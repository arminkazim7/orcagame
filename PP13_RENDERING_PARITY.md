# PP-13 — enemy and guardian rendering parity guards

## Scope

PP-13 hardens the Pygame rendering contract against the JavaScript reference
without changing authored artwork or gameplay. The reference state machines are
`src/enemies/EnemySprites.js`, `src/enemies/BossSprites.js`, and
`src/enemies/bossManifests.js`.

## Covered contracts

- All regular-enemy special attack state mappings: telegraph, attack, hurt,
  shooter wind-up and bubble-mine burst rows.
- World hue tint boundaries for all seven three-level campaign worlds and the
  hard-mode saturation/contrast composition.
- Guardian attack animation's state-local timer, phase-two interval, hurt
  priority and defeat animation timing.
- Stable sprite identities for all seven Echo guardians and the Convergence
  guardian.

The implementation already contains the corresponding sprite loaders and
state-selection logic; this change adds focused regression tests for the
source-equivalent rendering contracts rather than duplicating that logic.

## Acceptance

Run from the repository root:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_rendering_parity.py tests/test_enemy_sprites.py tests/test_boss_sprites.py
python -m compileall -q main.py orca_game tests
```

These checks have not yet been executed in the GitHub-only editing environment.
Desktop play and Pygbag/browser visual acceptance remain separate gates.
