# W-3: Bioluminescence

W-3 introduces local illumination in the Deep Sea Trench (campaign levels 7–9). It is deliberately separate from sonar: sonar communicates echo information, while bioluminescence reveals nearby geometry continuously.

## First implementation slice

- A soft ambient darkness mask is applied only in Deep Sea Trench levels 7–9.
- Every living player receives a bounded lantern radius, independently in solo and local co-op.
- Authored glowfish, crystals and glow sponges provide stable world-space light sources.
- Live seedshot projectiles act as short-lived moving glow-spores; consumed and non-seedshot projectiles do not emit light.
- Solid platform rectangles occlude local light. Geometry explicitly authored with `blocksLight: false` does not.
- Unlit hazards retain a faint outline so their shape remains legible without depending on hue.
- Light count, radius and ambient darkness are clamped to keep the effect bounded; two source slots are reserved for living co-op players before authored scenery lights, with up to eight authored lights and the remaining slots available to glow-spores.
- The reusable darkness mask is rendered at the game's logical canvas dimensions (not the high-DPI backing-store dimensions) and resets its compositing mode every frame.

## Runtime contract

`BioluminescenceSystem.update(config, players, projectiles, obstacles)` rebuilds a bounded source list from authored lights, living players and active seedshots. `traceLightVisibility` returns a deterministic visibility polygon by casting toward a fixed angular sample and obstacle corners. Rendering cuts local visibility windows from a reusable offscreen darkness layer, then redraws faint hazard silhouettes.

The effect is visual only: it does not change collision, hazard activation, sonar, puzzle state or save data. Levels outside the Deep Sea Trench have no darkness overlay.

## Acceptance still required

- Verify overlapping player and authored lights do not create visible seams or flicker.
- Profile the maximum source/obstacle budget on target browsers.
- Check that faint hazard silhouettes remain readable for colour-blind players and at low brightness.
- Test solo and local co-op, including two players illuminating separate areas and removal of a defeated player's lantern.
- Automated coverage: `tests/worlds/BioluminescenceSystem.test.mjs` verifies deterministic bounded visibility, solid/non-blocking occlusion, source caps, co-op light priority, overlapping lantern rendering, logical-resolution mask sizing and hazard silhouette outlines. `tests/integration/bioluminescence.test.mjs` verifies live Level 7 integration, Trench-only activation/cleanup and independent co-op lantern ownership.
- Run focused tests, full `npm test`, `npm run check`, `npm run build`, same-SHA Actions and the browser acceptance steps in `docs/project/VERIFICATION_PLAN.md` before changing the backlog status to Done.
