# Agent 5 — Progression, Power-ups, Score, Lives, and Checkpoints

Own `src/progression/`. The current package is composed of separate managers: `ProgressionManager`, `PowerUpManager`, `LifeManager`, `ScoreManager`, and `CheckpointManager`.

## Power-up behavior (current contract)
- Sea Berry: size multiplier 1.4 and one-hit protection.
- Golden Krill: size multiplier 1.8, jump multiplier 1.35, and one-hit protection.
- Bubble Shell: normal size/jump and one-hit protection.
- Sea Berry and Golden Krill are mutually exclusive size-upgrade choices: collecting either replaces the previous size tier.
- Bubble Shell is an independent shield overlay. It can coexist with a size upgrade; collecting it does not remove that size upgrade.
- Every pickup refreshes the one-hit protection to one hit.
- Consuming protection removes the shield only. If a size upgrade is active, its size/jump effects remain.
- `clearPowerUp()` clears all effects. The active effect and protection count are serialized as `{ active, protectionHits }`.
- There are no power-up timers in the current manager.

## Other implemented progression behavior
- Campaign configuration is 21 regular levels, seven bonus stages, and a final stage.
- Progression tracks unlocked/completed levels, Easy/Hard records, permanent Hard Gold, unlocked/defeated bosses, bonus-campaign progress, final-stage completion, and orcalord unlock state.
- `LifeManager` starts with three lives, handles one-life Bonus Life pickups, death count, and recovery to three lives after all lives are lost.
- `ScoreManager` grants one extra life per crossed 10,000-point threshold and tracks awarded thresholds.
- `CheckpointManager` stores world-space respawn anchors.

## Responsibilities
- Keep manager state serializable and validated by save/load.
- Preserve manager ownership: score awards lives through `LifeManager`; power-ups apply effects to the player; world code coordinates checkpoints and level lifecycle.
- Maintain event names/payloads and ensure recovery clears power-ups while preserving score/progression.
- Do not reintroduce the obsolete “only one power-up active” rule; the size-upgrade slot and shield are separate concepts.

Document only real public methods and current behavior. Deliver unit and integration tests for pickups, stacking, shield consumption, score milestones, recovery, checkpoint respawn, progression records, bonus unlocks, and final-stage gates.
