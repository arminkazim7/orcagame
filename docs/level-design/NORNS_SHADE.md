# W-7: Norn's Shade

## First implementation slice

Norn's Shade is a deterministic echo of one player's recent movement. It records world-space body positions at a fixed interval, then replays those positions as a non-combat shade actor. A shade can be considered by puzzle plates only when the authored plate explicitly opts in with `acceptShade: true`.

The recorder is isolated in `src/worlds/NornsShadeSystem.js` so timing, bounds, allowlists and save validation can be tested independently of the campaign loop.

### Runtime contract

- Maximum trace duration: 8 seconds.
- Sample interval: 50 ms; at most 160 samples.
- Recorded interactions: at most 24, and only for device IDs supplied in the system's explicit allowlist.
- Playback uses linear interpolation between recorded samples and advances on simulation delta time.
- The shade is never a real player: it cannot take damage, collect items, fight enemies, trigger checkpoints, or activate devices outside its allowlist.
- A trace has a versioned snapshot and is fully validated before restore. Playback itself is transient and restarts from the beginning after restore.
- Invalid, empty or over-limit traces are rejected; clearing a level removes any ghost actor.

### Integration still required

1. Wire a dedicated player action to start/stop recording and playback, with an explicit keyboard/touch hint.
2. Feed the replay actor into the puzzle actor list and allow only plates marked `acceptShade: true` to count it.
3. Route recorded interaction IDs through a dedicated shade-safe interaction method that rechecks authored allowlists and current puzzle prerequisites at playback time.
4. Add one optional Nordic secret route (not a required campaign objective) that teaches recording, then uses a shade to hold a plate while the player operates a switch.
5. Define co-op ownership: one active shade per player slot, no shade counts as a second live player for cooperative role gates.
6. Verify recording limits, deterministic playback, interaction allowlists, reset, save/restore, solo/co-op behavior and browser readability.

W-7 remains **In progress** until the world and puzzle integration plus the verification gates above are complete.
