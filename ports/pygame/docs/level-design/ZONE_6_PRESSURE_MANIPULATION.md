# Zone 6 — Hadal Depths: Pressure Manipulation

**Campaign scope:** Levels 16–18 (Pressure Stations, Black Smoker Fields, Abyssal Engine).

**Player promise:** Valves and pressure coils release short, directional bursts. Players read the emitter's cone, move into a safe firing lane, and use the impulse to cross gaps or propel marked heavy mechanisms. The pressure system is deliberate and bounded: it is not a continuous fluid or buoyancy simulation.

## Core mechanic

- **Directed impulse:** an emitter has an authored world position, normalized direction, range, half-angle and impulse strength. It affects targets inside its forward cone, not targets behind or outside the range.
- **Warning telegraph:** activating a connected valve first displays a visible cone and PRESSURE WARNING for an authored short interval. The burst follows after the warning window, giving the player time to react.
- **Player response:** eligible players receive a bounded velocity impulse. Existing movement and platform collision remain responsible for resolving the resulting motion.
- **Object response:** only explicitly listed pushable devices marked `pressureReactive: true` receive the impulse. Their velocity is damped, positions remain inside authored bounds, and their linked plate state is recalculated by the normal puzzle update.
- **Cooldown and recovery:** each emitter has a bounded cooldown. Pressure object velocity is transient and is cleared on puzzle restore; saved object positions remain authoritative.
- **Combat interruption:** every completed burst emits `puzzle.pressureBurst`; the WorldSystem forwards it to the encounter system, which briefly stuns and knocks back ordinary enemies inside the cone. Boss attack telegraph interruption remains future work.
- **Limits:** at most 12 emitters per puzzle; emitter range, impulse strength, cone angle, warning time and cooldown are validated. Emitter object allowlists reject unmarked pushables.

## Level rollout

### Level 16 — Pressure Stations
Open the north station valve to trigger a forward pressure burst that propels the marked north-pressure core into its linked cradle. The player learns the warning cone while the core demonstrates pressure-reactive machinery. Then align the north deflector; the sponge-gallery receiver and lower transit lock continue the route through the three station chambers.

### Level 17 — Black Smoker Fields
After sonar reveals the smoker receiver and the western basalt baffle is aligned, fire the smoker burst. Its cone pushes the basalt core toward its linked cradle. The smoker's repeating SURGE/QUIET phase continues to govern the later current lane; it is not replaced by the one-shot burst.

### Level 18 — Abyssal Engine
Open the engine intake valve and align its deflector to route the first lantern into the intake prism. Use sonar to reveal and wake the hidden echo coil; this powers the pressure coil. Its upward impulse reaches an overhead relay, which redirects a weaker burst east across the upper shaft. Relay output is one hop only and shares its root emitter cooldown. Focus the engine light coil to route the second lantern into the engine prism, then restart the engine heart. In the Hadal Sovereign arena, activate the Pressure Core Station during the guardian's recovery to expose its core for a short damage window; the station then recharges.

## Runtime status and boundaries

The shared puzzle runtime validates pressure emitters and relays, schedules a visible warning interval, applies directional impulses to players and whitelisted pressure-reactive pushables, damps object velocity, clamps objects to authored bounds, and emits `puzzle.pressureBurst`. The encounter runtime applies a short stun/knockback to ordinary enemies inside each burst cone. Cooldown, warning, pulse feedback and transient object velocity are reset safely on restore. Focused runtime tests cover cone targeting, player/object impulses, warning timing, cooldown, invalid emitter/relay definitions, co-op player targeting, enemy interruption and transient restore behaviour; campaign graph tests validate the three Hadal emitter definitions, the Level 16 pressure-core cradle and the Level 18 relay. Additional tests cover local co-op targeting and ordinary-enemy interruption.

Still pending: boss attack telegraph interruption/recovery hooks, platform-aware collision for pressure-driven objects, browser playthrough and full test/check/build verification. There is no general fluid pressure simulation, buoyancy, or arbitrary rigid-body response.

## Acceptance tests

- Targets in front of an emitter and within range are affected; targets behind or outside its cone are not.
- The warning event and visible cone precede the impulse by the configured warning interval.
- Player velocity is clamped; only allowlisted pressure-reactive objects receive force.
- Object motion damps over time and remains inside authored bounds.
- Re-triggering inside cooldown does not produce a second burst.
- Invalid directions, ranges, strengths, warning intervals, cooldowns and object references reject puzzle initialization.
- Restore clears transient warning, cooldown, pulse and object-velocity state without losing saved puzzle object positions.
- Levels 16–18 define valid emitters; Level 16 and Level 17 route their marked cores through the pressure-reactive object path, and Level 18 has a valid overhead-to-east relay.
