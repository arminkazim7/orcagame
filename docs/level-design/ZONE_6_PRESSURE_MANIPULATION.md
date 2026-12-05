# Zone 6 — Hadal Depths: Pressure Manipulation

**Campaign scope:** Levels 16–18 (Pressure Stations, Black Smoker Fields, Abyssal Engine).

**Player promise:** Valves and pressure coils release short, directional bursts. Players read the emitter's cone, move into a safe firing lane, and use the impulse to cross gaps or propel marked heavy mechanisms. The pressure system is deliberate and bounded: it is not a continuous fluid or buoyancy simulation.

## Core mechanic

- **Directed impulse:** an emitter has an authored world position, normalized direction, range, half-angle and impulse strength. It affects targets inside its forward cone, not targets behind or outside the range.
- **Warning telegraph:** activating a connected valve first displays a visible cone and PRESSURE WARNING for an authored short interval. The burst follows after the warning window, giving the player time to react.
- **Player response:** eligible players receive a bounded velocity impulse. Existing movement and platform collision remain responsible for resolving the resulting motion.
- **Object response:** only explicitly listed pushable devices marked `pressureReactive: true` receive the impulse. Their velocity is damped, positions remain inside authored bounds, and their linked plate state is recalculated by the normal puzzle update.
- **Cooldown and recovery:** each emitter has a bounded cooldown. Pressure object velocity is transient and is cleared on puzzle restore; saved object positions remain authoritative.
- **Combat event contract:** every completed burst emits `puzzle.pressureBurst` with its direction, strength, affected player/object counts and optional interrupt strength. This provides a stable hook for encounter integration. Actual enemy/boss interrupt reactions are not yet wired into the encounter runtime.
- **Limits:** at most 12 emitters per puzzle; emitter range, impulse strength, cone angle, warning time and cooldown are validated. Emitter object allowlists reject unmarked pushables.

## Level rollout

### Level 16 — Pressure Stations
Open the north station valve to trigger a forward pressure burst. It teaches the warning cone and directional movement before the player aligns the north deflector. The sponge-gallery receiver and lower transit lock continue the route through the three station chambers.

### Level 17 — Black Smoker Fields
After sonar reveals the smoker receiver and the western basalt baffle is aligned, fire the smoker burst. Its cone pushes the basalt core toward its linked cradle. The smoker's repeating SURGE/QUIET phase continues to govern the later current lane; it is not replaced by the one-shot burst.

### Level 18 — Abyssal Engine
The pressure coil releases an upward impulse in the engine chamber. Use it as a traversal assist after waking the hidden echo coil, then route the two reflected light paths and restart the engine heart. The existing Hadal Sovereign arena and sonar weak-point window remain unchanged.

## Runtime status and boundaries

The shared puzzle runtime validates pressure emitters, schedules a visible warning interval, applies directional impulses to players and whitelisted pressure-reactive pushables, damps object velocity, clamps objects to authored bounds, and emits a `puzzle.pressureBurst` event. Cooldown, pulse feedback and transient object velocity are reset safely on restore. Focused runtime tests cover cone targeting, player/object impulses, warning timing, cooldown, invalid definitions and transient restore behaviour; campaign graph tests validate the three Hadal emitter definitions.

Still pending: connect the pressure-burst event to actual enemy/boss interrupt states, add dedicated telegraph/recovery behaviour to encounter attacks, test full co-op and boss interactions, and run browser/full-suite verification. There is no general fluid pressure simulation, buoyancy, or arbitrary rigid-body response.

## Acceptance tests

- Targets in front of an emitter and within range are affected; targets behind or outside its cone are not.
- The warning event and visible cone precede the impulse by the configured warning interval.
- Player velocity is clamped; only allowlisted pressure-reactive objects receive force.
- Object motion damps over time and remains inside authored bounds.
- Re-triggering inside cooldown does not produce a second burst.
- Invalid directions, ranges, strengths, warning intervals, cooldowns and object references reject puzzle initialization.
- Restore clears transient warning, cooldown, pulse and object-velocity state without losing saved puzzle object positions.
- Levels 16–18 define valid emitters; Level 17 routes its basalt core through the pressure-reactive object path.
