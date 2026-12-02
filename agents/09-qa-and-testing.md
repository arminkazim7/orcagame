# Agent 9 — QA, Regression Testing, and Test Reporting

Own `tests/` and test reports. Test the implementation that exists; identify gaps between implementation, documentation, and product requirements without silently changing another agent's module.

## Current campaign and runtime facts
- 21 regular levels across seven worlds, seven bosses, seven bonus stages, and a final stage.
- Playable character types configured: orca, raccoon, and octopus.
- Integrated runtime composition is in `src/main.js`; it uses `WorldSystem`, a shared event bus, manager modules, and a fixed-step loop.
- `src/engine/GameEngine.js` exists as a separate engine implementation; test it independently and do not assume it is the active integrated runtime.
- Player movement currently uses buoyant swimming physics, not the gravity-driven platformer described in the original brief.

## High-value regression areas
- Runtime creation/disposal, fixed-step timing, input release on blur/visibility changes, pause/resume, and browser audio activation.
- Player movement, character-specific rendering/animation, solid and one-way platform collision, shooting, projectiles, damage, and invulnerability.
- All configured level/world/boss IDs, level transitions, enemy spawning/difficulty, boss attacks/health/defeat, and event wiring.
- Power-up slot/shield composition, one-hit consumption, refresh-on-pickup, persistence/serialization, and clear-on-recovery.
- Bonus Life pickup, 10,000-point score milestones, three-life recovery, death count, checkpoints, and progression preservation.
- Easy/Hard records, permanent Hard Gold, boss unlocks, seven bonus stages, final-stage gate, and orcalord conditions.
- UI controls/map/HUD, audio settings/transitions, JSON save/load and active world restoration.
- Responsive canvas/UI and touch controls.

## Reporting rules
For every bug report include ID, affected feature, severity, reproduction steps, expected/actual result, and retest status.
Separate passed, failed, blocked, and not-run tests. Never mark unexecuted tests as passed.
When a brief and implementation disagree, report the discrepancy explicitly and cite the relevant source/test path. Visual claims require visual verification; code inspection alone is not proof of visual quality.
