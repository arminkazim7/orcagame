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

### Implemented runtime

- Levels 13–15 each author five surface breathing shafts, including a safe early route.
- The renderer draws the shafts and a separate AIR meter for each active player. Low-air and depleted/grace states include text cues as well as meter changes.
- The shared `SurvivalZoneGeometry` validates the survival bounds; every breathing shaft must fit fully inside those bounds.
- Snapshot validation enforces air bounds, warning consistency and mutually exclusive grace/damage timer states before restore.
- Focused unit and live-runtime integration tests cover level scoping, independent co-op air, refill, depletion/grace/damage, recovery, save restore and invalid state rejection.

### Verification still required

1. Run the focused BreathSystem and breath-survival integration tests, then the full test/check/build gate and same-SHA GitHub Actions.
2. Browser-test Levels 13–15 in solo and co-op: shaft visibility/reachability, drain/refill timing, low-air warning, five-second grace, 2.5-second damage cadence and recovery when entering a shaft.
3. Verify checkpoint/respawn reset, portable-save round trip and legacy snapshots without breath data.
4. Check all four playable characters, HUD contrast/readability and overlap at supported viewport sizes.
5. Confirm levels outside the Arctic campaign and Echo Trial bonus stages do not activate W-5.

W-5 is **Implemented (verification pending)**. Do not mark Done until the automated gate and browser acceptance pass.
