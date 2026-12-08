# W-6: Crush depth and pressure domes

## First playable slice

W-6 adds a sustained environmental pressure hazard to the Hadal Depths campaign (Levels 16–18). Players can cross deep-water bands by moving between powered protective domes. One entry dome is powered from level start; later domes are tied to the level's authored puzzle devices. An offline dome is not safe.

### Runtime contract

- Pressure exposure is tracked independently for each co-op player.
- Exposure rises at 16 units/second in the deep band outside a powered dome.
- The warning begins at 60 exposure. At 100 exposure, a five-second grace period starts; damage then ticks every 2.5 seconds.
- Powered domes reduce exposure at 32 units/second. Grace and damage timers clear when exposure drops below maximum.
- Leaving the deep band is safe and also reduces exposure.
- Dome power is data-authored and can depend on a puzzle device's current state.
- Versioned pressure state is validated before restore. Legacy snapshots without pressure state start at zero exposure.
- Respawn and level changes reset transient pressure state.
- The shared `SurvivalZoneGeometry` helper provides rectangle intersection and safe-pocket lookup for W-5 and W-6. Air and crush-depth rules remain separate systems.
- Existing pressure bursts, pressure fields, buoyancy and boss interrupt logic are unchanged.

### Authored domes

Each of Levels 16–18 has four domes: a powered entry refuge and three puzzle-linked domes. Their activation conditions are tied to nearby progression devices so that a newly powered dome is close to the route it unlocks.

### Implementation status

The runtime slice now includes strict safe-pocket containment checks, snapshot consistency validation, and an integration regression that checks every puzzle-linked dome in Levels 16–18 against its real authored device. Each linked dome is tested both offline and powered, including exposure recovery. These checks are authored but have not yet been executed in this environment.

**Status: Implemented (verification pending).** The remaining work is automated execution and browser acceptance, not additional feature wiring.

### Acceptance still required

1. Verify every dome is reachable and visible from the preceding safe area in all three Hadal levels.
2. Confirm offline domes do not protect; powered domes reduce exposure and clear damage timers after exposure falls below maximum.
3. Exercise warning, grace, periodic damage, co-op independence, respawn and save migration in browser.
4. Verify pressure-burst puzzle forces still work independently and do not modify exposure.
5. Check HUD legibility and ensure other worlds and bonus stages remain unaffected.

W-6 remains **Implemented (verification pending)** until the automated gates and browser acceptance are recorded.
