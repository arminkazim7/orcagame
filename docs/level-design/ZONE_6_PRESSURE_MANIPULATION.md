# Zone 6 — Hadal Depths: Pressure Manipulation

**Campaign scope:** Levels 16–18 (Pressure Stations, Black Smoker Fields, Abyssal Engine).

**Player promise:** Valves do more than open water lanes. They release short, directional pressure bursts that propel nearby swimmers and move explicitly pressure-reactive machinery. The player reads the emitter's cone, lines up with its direction, and uses the impulse to cross a chamber or seat a heavy core.

## Core mechanic

- **Directed burst:** activating an authored toggle/activate controller fires its linked emitter once on the false-to-true state transition.
- **Cone and range:** each emitter defines a world-space origin, normalized direction, range and half-angle. Only targets inside that cone receive the impulse.
- **Impulse targets:** players are affected by default. A data-authored allowlist may additionally include pushable devices marked `pressureReactive: true`; unlisted objects are never moved by pressure.
- **Cooldown:** each emitter has an independent cooldown. Rapidly switching a valve off and on cannot spam a burst.
- **Bounded object movement:** pressure adds transient velocity to an eligible object; damping reduces it over time and the object's authored bounds clamp its travel. The existing linked pressure plates observe the resulting position.
- **Readable feedback:** emitters draw their directional cone and arrow. Their label indicates whether the emitter is off, ready or in its brief firing flash.
- **Existing systems remain:** currents still provide sustained flow, while periodic phases still gate surge lanes. A burst is an impulse, not a current and not a physical pressure-volume simulation.

## Level rollout

### Level 16 — Pressure Stations
Teach the player to stand in front of the north station outlet and open its valve. The short burst propels the swimmer along the first chamber, then the deflector and sustained current take over. Sonar still reveals the sponge-gallery receiver; the lower lock and transit relief wheel remain the final route controls.

### Level 17 — Black Smoker Fields
After sonar reveals the smoker receiver and the western basalt baffle is aligned, the player can open the dedicated burst valve. Its outlet drives the marked basalt core toward its linked cradle. The smoker's repeating SURGE/QUIET phase remains a second, separate force that helps carry the core through the lane. The eastern baffle and regulator still complete the puzzle.

### Level 18 — Abyssal Engine
Opening the pressure coil fires an upward burst at the engine shaft, giving the player a short vertical boost. The existing intake and engine light paths, hidden echo coil and three sustained current lanes remain required to restart the engine.

## Runtime contract and limitations

`PuzzleSystem` validates at most 12 emitters per puzzle. Each emitter references a toggle/activate controller and defines a nonzero direction, range (80–1400), strength (40–360), half-angle, cooldown (250–8000 ms), optional condition, player participation and an optional allowlist of pressure-reactive pushables. Invalid references and unmarked objects are rejected at initialization.

Pressure impulses are transient: object velocity and cooldown state are cleared on restore, while the existing device states and object positions remain saved. This avoids resuming a stale mid-burst force after loading. Object movement is bounded and damping-based, but it is not full rigid-body simulation: platform collision, object stacking, buoyancy and general mass are not implemented. The runtime emits a `puzzle.pressureBurst` event with affected-target counts; direct boss telegraph interruption is not part of this pass.

## Acceptance tests

- A rising-edge valve activation fires the configured emitter once.
- Player and explicitly marked pushable targets in the cone receive an impulse in the authored direction.
- Targets outside the cone/range and unlisted objects are unaffected.
- Repeated off/on interactions inside the cooldown do not fire another burst.
- Transient object velocity and cooldown are cleared on restore; saved object positions remain intact.
- All Level 16–18 emitter/controller/object references are valid and do not replace their existing current, sonar, light or phase requirements.
