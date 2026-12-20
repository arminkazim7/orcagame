# Level Designer Instructions

These instructions are the design authority for campaign-level layout and puzzle design. Follow them for every new or revised regular level unless the lead architect explicitly approves an exception.

## Product goal

OrcaGame should feel like an underwater adventure in which the environment is the puzzle, not a conventional platformer with water-themed scenery. Swimming is the player's way to explore and manipulate the world. Do not rely on jumping as the primary challenge, and do not assume that vertical reach or a platform gap will constrain the player.

## Non-negotiable design principles

1. **Every level has a distinct identity.** A new background, palette, enemy arrangement, or collectible route is not a new level design. Give each level a memorable environmental premise, a different spatial composition, and a meaningful objective.
2. **The level itself is the puzzle.** No popup riddles, separate puzzle screens, arbitrary key hunts, or instructions that explain the solution. Put clues, mechanisms, cause-and-effect feedback, and the goal in the world.
3. **Use environmental dependencies, not invisible barriers.** If the player can swim around an obstacle, make progress depend on changing a world state: powering a door, balancing pressure, redirecting a current, growing a living mechanism, or moving an object into a functional position.
4. **Build interconnected spaces.** Prefer a compact, legible network of chambers or regions that affect one another over a long corridor of unrelated obstacles. An action in one area should visibly change something elsewhere when appropriate.
5. **Teach, combine, then test.** Across a three-level world, Level 1 introduces its signature mechanic safely; Level 2 combines it with a second system and asks the player to reason across spaces; Level 3 asks the player to master the world vocabulary and connects it to the boss encounter. Vary this rhythm when it would otherwise feel formulaic.
6. **Use five puzzle families:** current manipulation; spatial manipulation of movable/rotatable objects; living systems involving plants or creatures; environmental states such as pressure, temperature, water level or light; and observation/discovery through patterns, symbols, animal behaviour and environmental clues.
7. **Combine mechanics for depth.** A strong puzzle may require a current to move an object, the object to activate a mechanism, and that mechanism to illuminate a clue or open a remote route. Avoid puzzles that are only a single switch.
8. **Preserve player freedom.** The player may explore around the intended route. Do not use invisible walls or arbitrary movement restrictions to force a solution. Make the objective logically depend on the puzzle state so that exploration alone cannot bypass it.
9. **Make failure recoverable.** Objects should not become permanently lost in inaccessible corners. Provide reset paths, return currents, generous interaction tolerances, or checkpoints before longer puzzle chains. Never require a full-level restart for a small experiment.
10. **Show cause and effect clearly.** Use animation, sound, light, water movement, creature behaviour, and persistent visual state to communicate what changed. The player should be able to form and test hypotheses without text prompts.
11. **Reward curiosity.** Add optional secrets, alternate routes, environmental storytelling, or collectible rewards that do not block the main solution. Secrets should reward observation or mastery, not pixel hunting.
12. **Bosses belong to their world.** Boss arenas should use or remix the world's environmental vocabulary. A boss should feel like the culmination of the world, not a disconnected combat room.
13. **Avoid repetition from layout expansion.** Do not stretch one authored section by copying/mirroring it several times and call the result a complete level. Design distinct regions, landmarks, pacing changes, and puzzle beats across the full playable route.
14. **Design for readability and pacing.** Introduce one new idea at a time, provide safe observation space, use optional challenge branches, and avoid stacking hazards on top of an unfamiliar puzzle's first explanation.
15. **Respect the actual runtime.** Before specifying an interactive feature, inspect its implementation and tests. Distinguish implemented mechanics from proposed mechanics. Do not silently add decorative props as if they were functional puzzles.

## Required level-design brief

For each level, document:
- Theme, fantasy, and one-sentence player-facing objective.
- A spatial plan with named regions and how they connect.
- The main puzzle loop and the exact dependency chain from start to exit.
- What the player can observe before acting, and how the environment confirms success.
- New mechanics versus mechanics reused from earlier levels.
- At least one optional secret or exploration reward.
- Enemy and hazard placement rationale; combat must not obscure the puzzle's readability.
- Checkpoint placement and how mistakes are recovered.
- Boss connection where applicable.
- Runtime dependencies: mark each mechanic as **implemented**, **needs extension**, or **new system required**. Never claim unsupported interactions already work.

## Inspiration and adaptation

Study the design principles of underwater and platform-adventure games such as Super Mario 64's Dire, Dire Docks (underwater exploration and landmarks), Donkey Kong Country: Tropical Freeze (environmental rhythm and set-piece variety), and Zelda dungeon design (interconnected rooms and world-state changes). Borrow principles, not level layouts, names, art, or puzzle sequences.

## Current implementation and extension constraints

The shared puzzle runtime is in `src/worlds/PuzzleSystem.js`; puzzle definitions for all 21 regular campaign levels are in `src/worlds/puzzle-data.js`. All 21 regular campaign levels use their individual authored 4,800px layouts directly, rather than fivefold mirrored expansion.

Implemented puzzle primitives include edge-triggered interact/sonar controls, activate/toggle/rotate/step-position devices, ordered sequences, short-range sonar reveal, current volumes that affect players and configured pushable puzzle objects, data-authored light networks with reflected rays, platform occlusion and external receivers, scripted glowfish route progression, objective progress rendering, puzzle-gated exits and bosses, and save/restore validation.

Do not overstate the current primitives. Step-position weights support simple swim-pushing and current-driven movement, but not full rigid-body/platform collision; current zones do not move creatures or simulate water levels; glowfish are not yet lure-steerable AI; light networks perform deterministic mirror reflection, platform-rectangle occlusion and receiver activation, but do not simulate refraction through ice or arbitrary curved transparent materials; linked-object pressure plates are available, but not generalized collision-based pressure sensors; and boss vulnerabilities use timed sonar windows on Levels 3, 6, 9, 12, 15, 18 and 21; they are not station-driven multi-phase fights. If a level brief depends on one of these missing behaviours, either extend the runtime and tests or redesign the puzzle around a supported primitive. Never represent a decorative element as a functional puzzle.

## Campaign design references

- [First Three Worlds](CAMPAIGN_STAGES.md#first-three-worlds--level-design-plan) is the design authority for Levels 1–9.
- [Remaining Worlds](CAMPAIGN_STAGES.md#remaining-worlds--level-design-plan) is the design authority for Levels 10–21.
- [Mechanic Backlog](../BACKLOG.md#new-mechanics-backlog) tracks proposed mechanics that are not implemented. Do not make a main-path puzzle depend on a backlog item.
- [Puzzle Runtime](PUZZLE_SYSTEMS.md#environmental-puzzle-runtime) documents shipped runtime behaviour and known limitations.

The timed sonar weak-point window is implemented for the guardians at the end of Levels 3, 6, 9, 12, 15, 18 and 21 after their world puzzle is solved. It is not a station-driven multi-phase boss system, and it must not be assumed to exist for later guardians without a corresponding data/runtime integration.

Keep the existing campaign count and progression unless a coordinated product decision changes them. Any new mechanic must include interaction rules, readable visual/audio feedback, recoverable failure, save/restore behaviour where state persists, and automated tests.
