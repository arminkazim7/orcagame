# Zone 5 — Arctic Ice Shelf: Light Refraction

**Campaign scope:** Levels 13–15 (Frozen Labyrinth, Drifting Ice Fields, Aurora Vault).

**Player promise:** Ice mirrors redirect a beam; cut ice prisms split it into distinct wavelengths. The player learns to read the colour of each branch and route the correct wavelength to matching receivers. Refraction is a spatial puzzle, not a timed reaction test.

## Core mechanic

- **Reflection remains:** existing rotatable mirrors use their authored surface normals and reflect the incoming direction.
- **Refraction:** a prism intercepts one beam and emits two to four authored branches. Each branch has a relative angle, colour and optional intensity multiplier.
- **Colour receivers:** a receiver with a required colour activates only when a matching branch reaches it. Receivers without a colour requirement retain the legacy any-colour behaviour.
- **Occlusion:** solid platform rectangles stop every branch independently. A branch cannot pass through an ice wall simply because another branch clears it.
- **Determinism and bounds:** prism outputs are data-authored, branches are processed in stable order, and each network has a hard segment budget (default 64, maximum 128). Refraction geometry is derived from source and device state; no extra mutable save state is needed.
- **Accessibility:** colour is reinforced by beam direction and receiver placement; future art/audio pass should add distinct receiver symbols and tones rather than relying on hue alone.

## Level rollout

### Level 13 — Frozen Labyrinth
Teach the distinction between a mirror and a prism in a safe first chamber. First align the shore mirror; route its beam through the shore prism so cyan and amber branches reach separate matching receivers. Both receivers unlock the blue cavern mirror. Preserve the sonar-revealed frost receiver and final aurora mirror as the next steps.

### Level 14 — Drifting Ice Fields
Use refraction as an optional route-reading challenge alongside the three linked floe-and-mooring chains. A prism should reveal which of two ice channels is open; it must not replace the authored floe progression or become a mandatory timed gate.

### Level 15 — Aurora Vault
Combine the beacon sequence and prism wheel with a multi-branch refraction capstone. The wheel redirects the beam into a second prism; require cyan and amber at separate aurora receivers before the hidden archive receiver can be activated. The Ice Leviathan remains gated by the full puzzle and retains its existing sonar weak-point window.

## Runtime contract and status

The shared light tracer now supports data-authored prism nodes. A prism has a unique ID, world position, radius and two-to-four outputs; each output supplies a relative angle and colour, with an optional intensity multiplier. Each emitted branch continues through the normal mirror/obstacle/receiver intersection pipeline. Colour-specific receivers reject mismatched branches. Rendering uses each branch colour and intensity and draws a distinct prism marker.

The prism tracer is implemented and focused geometry tests have been added. Level 13 now teaches two-way refraction with separate cyan/amber receivers; Level 15 uses a second prism as its capstone and requires both wavelengths before the hidden archive receiver. Level 14 retains its three-floe progression without a prism side challenge in this pass. Platform-clearance integration assertions have been added for Levels 13 and 15; browser playthrough and full-suite verification remain pending.

## Acceptance tests

- A prism emits each authored branch exactly once and produces deterministic segment order.
- Branch angle and colour match the authored output; intensity is bounded and defaults to an equal split.
- A colour-specific receiver activates only for an accepted colour; an uncoloured receiver accepts any branch.
- Solid geometry occludes each branch independently.
- Invalid prism definitions emit no branches; the global segment cap prevents runaway branch growth.
- Existing mirror-only campaign, bonus and final networks preserve their receiver results.
- Levels 13–15 remain solvable without relying on an unimplemented prism definition until their data rollout is complete.
