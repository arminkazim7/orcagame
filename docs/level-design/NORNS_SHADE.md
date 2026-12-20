# W-7: Norn's Shade

**Status: Implemented (verification pending).**

## Player-facing mechanic

Norn's Shade records one player's recent movement and replays it as a translucent, non-combat echo. In Level 19 — Rune Fjords, the optional Norn memory cache teaches the mechanic: record a route that ends on the memory plate, replay it, then leave the shade holding the plate while the live player reaches the cache switch.

The secret is optional and is not part of the level's required completion conditions.

## Controls

| Mode | Record / stop | Play |
|---|---|---|
| Solo | **R** | **T** |
| Co-op, Player 1 | **R** | **T** |
| Co-op, Player 2 | **Num /** | **Num 5** |

The in-game puzzle hint shows Player 1 and Player 2's respective shade controls when co-op is active.

- Press Record once to begin a new trace; press it again to stop.
- Press Play to replay the latest completed trace.
- A completed shade remains at the final recorded position after playback, so it can continue holding an opted-in plate.
- Starting a new recording replaces that player's previous shade.
- Changing level or returning to the menu clears all shades.

## Runtime contract

- One independent recorder and shade per active player slot.
- Maximum trace duration: 8 seconds.
- Sample interval: 50 ms; at most 160 samples.
- At most 24 recorded interactions, restricted to the level's explicit `shade.deviceIds` allowlist.
- Playback uses linear interpolation and simulation delta time.
- Recorded interactions are replayed only for devices authored with `shadeInteractable: true` and an `activate` action. Replay rechecks the device allowlist, interaction range, sequence position and current prerequisites. It cannot fire pressure emitters or bypass normal puzzle conditions.
- Pressure plates count a shade only when authored with `acceptShade: true`. Shade occupancy is separate from player occupancy.
- Shades are not live players: they cannot take damage, collect items, fight enemies, trigger checkpoints, or satisfy cooperative player-role gates.
- Traces use a versioned snapshot and are validated before world restore. Playback restarts from the beginning after restore; legacy saves without shade data remain valid.
- Invalid, empty or over-limit traces are rejected. Level transitions, reset and menu exit clear transient actors.

## Level 19 optional cache

The Rune Fjords puzzle adds a hidden, allowlisted memory sigil, a shade-only memory plate, a plate-gated cache switch and a hidden cache device. The gate and cache are optional; none of their device IDs appear in the level's required objective list. The main three-rune route remains completable without recording a shade.

## Verification status

The runtime integration, controls, rendering, co-op ownership, snapshot handling and Level 19 authoring are implemented. Regression coverage includes the recorder duration/sample/interaction bounds, replacement recording, allowlist/prerequisite/range rejection, shade-only plate occupancy, real Level 19 sigil recording and replay through the runtime, per-slot co-op controls and trace ownership, playback save/restore, legacy saves, invalid snapshot rejection, and cleanup on level/menu transitions. W-7 remains **Implemented (verification pending)** until the following are completed:

1. Run `node --experimental-default-type=module --test tests/input/controls.test.mjs tests/worlds/NornsShadeSystem.test.mjs tests/integration/norns-shade.test.mjs`. The focused suites also cover automatic eight-second stop, the 160-sample and 24-interaction caps, replacement recording, and the integration suite exercises real-runtime co-op controls, per-slot traces, save/restore during playback, legacy saves replay of the authored Level 19 memory sigil, cleanup on level/menu transitions, and rejection of an unapproved saved interaction.
2. Run the full test suite, `npm run check` and `npm run build`; obtain green GitHub Actions for the exact verified commit.
3. In solo Level 19, record a trace ending on the memory plate, stop, play it, and confirm the shade remains on the plate while the player activates the cache switch.
4. Repeat with both co-op players. Confirm each slot owns only its own shade and a shade never satisfies a live-player cooperative role.
5. Verify an unapproved device, unmet prerequisite, out-of-range interaction and invalid trace cannot activate anything.
6. Save and restore while a trace exists and while playback is active. Confirm the trace validates, playback restarts from its beginning, and legacy saves load.
7. Confirm a new recording replaces the previous shade, level changes clear it, the 8-second / 160-sample / 24-interaction bounds hold, and the optional cache does not gate campaign completion.
8. Check the shade silhouette, control hints and HUD at supported viewport sizes; confirm the actor remains visually distinct from the live orca.

Do not mark W-7 **Done** until the automated gate and all applicable browser checks pass on the same commit.
