# W-5: Breath / survival zones

## First playable slice

W-5 introduces an optional under-ice survival zone in the Arctic Ice Shelf realm (campaign Levels 13–15). Air is a per-player resource: it drains while swimming beneath the ice, warns at low air, and stops draining inside authored breathing holes. Reaching a hole refills air and cancels any depletion grace/damage timers.

### Runtime contract

- Air is independent for each co-op player.
- Initial air is 100; default drain is 4 units/second and breathing-hole refill is 40 units/second.
- A low-air warning begins at 30.
- At zero air, the player receives a 5-second grace period before periodic damage (one damage tick every 2.5 seconds).
- Breathing holes are authored safe pockets, not collectible items or checkpoints.
- Survival configuration is level data; the reusable `BreathSystem` owns air/timers only.
- Versioned snapshot data is validated before restore. Levels without survival configuration are unaffected.
- Respawn and level changes reset transient air state; a portable save preserves the current air budget and grace timers.

The rectangle intersection and safe-pocket lookup now use the shared `SurvivalZoneGeometry` primitive, also used by W-6. Breath drain/refill and pressure exposure remain separate resource rules.

### Acceptance still required

1. Author and visually mark several reachable breathing holes in each Arctic level, including a safe first hole near the start.
2. Render the air meter and clear warning/grace feedback without obscuring puzzle or boss HUD.
3. Exercise solo and co-op air independence, hole refill, low-air warning, depletion grace, damage cadence, respawn and save migration in browser.
4. Verify the air budget remains fair with all four playable characters and under the existing campaign movement/puzzle timings.
5. Coordinate the zone primitive with W-6 pressure domes without combining the two hazard rules.

W-5 remains **In progress** until level integration and browser acceptance are complete.
