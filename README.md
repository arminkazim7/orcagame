# Orca Adventure

A browser-based underwater platform adventure built with HTML5 Canvas and JavaScript ES modules. Explore seven themed worlds, defeat distinct guardians, collect power-ups and level badges, and track campaign progress in your player profile.

## Play locally

**Requirements:** Python 3 and Node.js 20+.

From the repository root, start a local web server:

```bash
# Windows
py -m http.server 8000

# macOS / Linux
python3 -m http.server 8000
```

Then open [http://localhost:8000/demo/orca-adventure.html](http://localhost:8000/demo/orca-adventure.html).

Keep the server running while playing. The game uses ES modules and should be served over HTTP rather than opened directly through `file://`.

## Runtime reliability

The simulation uses bounded sub-steps after long frames, menu-safe keyboard handling, and a single canonical level label. Respawns share one safe-start routine with configurable invulnerability and recovery timing. Event dispatch continues through all listeners before reporting subscriber failures; bonus unlock and level-completion notifications are idempotent.

## Campaign

The main campaign contains **21 levels across seven worlds**, with three levels in each realm. Each course is expanded into five 4,800-unit sections (24,000 world units total). The sequence below follows the game's configured world order:

| World | Realm | Atmosphere |
|---:|---|---|
| 1 | Coral Coast | Sunlit reefs, coral shelves and warm-water hazards |
| 2 | Sunken Ruins | Ancient stonework, submerged halls and forgotten mechanisms |
| 3 | Deep Sea Trench | Lightless depths, strange life and crushing pressure |
| 4 | Kelp Forest | Towering kelp corridors and tangled underwater routes |
| 5 | Arctic Ice Shelf | Frozen caverns, drifting ice and frigid currents |
| 6 | Hadal Depths | Bioluminescent caverns, black-smoker vents and the hadal throne |
| 7 | Nordic Realms | Frozen fjords, rune bridges, Yggdrasil roots and mythic architecture |

Each realm has its own guardian encounter at the end of its three-level chapter. The Hadal Depths and Nordic Realms expand the campaign with individually authored stages, platform routes, hazards, enemy placements, pickups, checkpoints and badges.

## Enemies and guardians

The game features **15 regular enemy types**, **seven campaign guardians**, and **seven empowered guardian echoes** in the secret bonus campaign. Regular enemies patrol, pursue or attack using their own movement patterns; guardians are larger set-piece encounters with dedicated attack logic.

### Regular enemies

| Enemy | Silhouette and visual cues | Behaviour |
|---|---|---|
| **Walker** | Purple reef crawler with a domed shell, pincers and articulated legs | Patrols platforms and turns at platform edges |
| **Flyer** | Pink glow-jellyfish with a rounded bell and trailing tentacles | Hovers and drifts along an aerial patrol |
| **Shooter** | Green, spined puffer turret with a distinct cannon muzzle | Patrols the ground and fires aimed shots when the player enters range |
| **Razorfin** | Coral-red predator with a streamlined body, dorsal fin, teeth and forked tail | Makes fast aerial passes and periodically commits to a high-speed dash |
| **Electric Ray** | Cyan diamond-shaped ray with a long tail and luminous electrical markings | Glides through its patrol area and aims slow electric bolts at the player |
| **Undertow Eel** | Violet ribbon-bodied eel with swept fins and a glowing lure | Circles in the water, signals its target, then lunges toward the player's last position |
| **Bubble Mine** | Pink floating orb with a scalloped shell rim and a pulsing core | Bobs in place and releases a six-direction burst of slow bubbles when the player approaches |
| **Frost Wisp** | Pale-blue spirit with an icy crown and a bright central eye | Drifts, briefly vanishes, reappears near the player and fires a three-shard ice fan |
| **Angelfish** | Golden tropical fish with tall fins and vertical markings | Slow, gentle hovering patrol |
| **Clownfish** | Orange fish with bright white bands | Quick zigzag movement with frequent direction changes |
| **Piranha** | Red fish with visible teeth and a sharp tail | Patrols and snaps at nearby players with a short bite |
| **Swordfish** | Streamlined blue fish with a long pointed bill | Telegraphs and launches a targeted charge |
| **Lionfish** | Purple-red fish with long striped venom spines | Fires a three-projectile spine fan |
| **Lanternfish** | Deep-sea fish with a glowing lure | Fires a single luminous projectile |
| **Barracuda** | Long blue predator with a narrow head and sharp teeth | Hunts at range and dashes toward the player after a wind-up |

Fish are introduced progressively from level 2 through level 19; the full encounter progression and save-state details are documented in [Enemy Types and Encounter Progression](docs/ENEMIES.md).

All regular enemies are dangerous on contact. A well-timed downward stomp defeats them. Keep moving when ranged enemies begin an attack, and watch for the wind-up before lunges, bursts and blink attacks.

### The seven campaign guardians

Each guardian anchors one realm. Their attack patterns are deliberately different, so the safest approach is to learn the rhythm of each encounter rather than treating every boss as the same fight.

| Guardian | Realm | Signature encounter |
|---|---|---|
| **Coral Warden** | 1 — Coral Coast | A heavy reef brute that lobs arcing fire shots across the arena. Watch the projectile arcs and avoid standing still beneath them. |
| **Ruin Colossus** | 2 — Sunken Ruins | An ancient crystal-armoured giant that sends a five-shard ice fan toward the player's position. Change elevation or move through the gaps. |
| **Abyss Emperor** | 3 — Deep Sea Trench | A trench serpent that alternates a direct bolt with a telegraphed horizontal charge. Keep room to evade when it lines up a dash. |
| **Kelp Guardian** | 4 — Kelp Forest | A root-bound warden that alternates radial projectile bursts with summoned ground minions. Control the arena and avoid being surrounded. |
| **Ice Leviathan** | 5 — Arctic Ice Shelf | A massive sovereign that relocates near the player before releasing a projectile ring; its second phase intensifies the barrage. |
| **Hadal Sovereign** | 6 — Hadal Depths | A deep-sea serpent that combines pressure-charged shots with fast arena-crossing dashes. Read its positioning before committing to an attack. |
| **Frost Jötunn** | 7 — Nordic Realms | A crystalline giant that launches a broad fan of ice shards. Its heavy presence and hard-hitting volleys reward careful timing. |

### Guardian echoes — secret bonus campaign

Collect **all 21 level badges** to unlock **The Seven Echoes**, a seven-stage guardian rematch gauntlet. Each echo is an empowered alternate form of one of the realm guardians, with its own name, visual treatment, increased durability and a more demanding attack pattern.

| Bonus stage | Alternate guardian | Enhanced attack identity |
|---:|---|---|
| 1 | **Coral Warden — Crown of Tides** | A sweeping seven-shot tidal fan |
| 2 | **Ruin Colossus — Echo Titan** | A dense nine-shot rune barrage |
| 3 | **Abyss Emperor — Void Crown** | A sixteen-projectile void pulse ring |
| 4 | **Kelp Guardian — Thorn Sovereign** | A thorn ring backed by Razorfin support |
| 5 | **Ice Leviathan — Whiteout** | A wide eleven-shot ice storm |
| 6 | **Hadal Sovereign — Pressure King** | A twenty-shot pressure wave |
| 7 | **Frost Jötunn — Ragnarök** | A heavy thirteen-shot frost volley |

Each Echo Trial remixes the Nordic Realms gravity-well mechanic into a stage-specific object-routing challenge. Find and activate the rune gravity anchor, then interact with it to cycle its three states: **○ dormant**, **+ attract**, and **− repel**. Choose the polarity that moves the marked relic or weight toward its linked cradle. The well affects only the puzzle object named for that field—not the player or enemies—and stays inactive until the stage's stated progression condition is met. The target must reach its marked stop and settle into its linked cradle to satisfy the gravity objective.

| Bonus stage | Gravity-well target | Polarity | When the well becomes available |
|---|---|---|---|
| 1 — Crown of Tides | Draw the tidal pearl into the tidal cradle | **Attract (+)** | Restore all three chorus pearls and turn the tidal vane |
| 2 — Echo Titan | Push the eastern foundry weight across the lane into its cradle | **Repel (−)** | Open the resonance bridge |
| 3 — Void Crown | Draw the orbit shard into the void cradle | **Attract (+)** | Find all three void signatures and bind the void heart |
| 4 — Thorn Sovereign | Push the thornheart seed into its cradle | **Repel (−)** | Aim the thornheart fan |
| 5 — Whiteout | Push the ice relic through the whiteout route into its cradle | **Repel (−)** | Reveal the hidden whiteout shard |
| 6 — Pressure King | Push the deep pressure core into its cradle | **Repel (−)** | Open both pressure valves |
| 7 — Ragnarök | Draw the last world-root anchor into its cradle | **Attract (+)** | Open the last world-root current |

**Tips:** A dormant (○) anchor is off; cycle it until its displayed + or − matches the stage's polarity. If the relic does not move, complete the stage's prerequisite first and check that you have selected the required polarity. The pressure pulse in Pressure King is a separate timing hazard; it does not replace the gravity anchor.

The Convergence finale also combines the mechanic: after the third realm fragment is restored, use the attract state to draw the final realm shard into its balance cradle before harmonizing the heart.

Every echo stage has its own **original synthesized background-music remix** and a dedicated layered backdrop. Each soundtrack reshapes the melody and bass identity of its matching realm guardian theme, so it remains recognizable while sounding more urgent and otherworldly. The boss encounter keeps that stage's echo theme.

| Bonus stage | Music identity | Dedicated backdrop |
|---:|---|---|
| 1 — Crown of Tides | Coral Warden motif, lifted into a faster tidal phrase | Dark coral arches and branching reef fans |
| 2 — Echo Titan | Ruin Colossus motif, rearranged into a weightier rune march | Broken temple columns and carved lintels |
| 3 — Void Crown | Abyss Emperor motif, transposed into a spectral phrase | Abyssal spires and violet rift halos |
| 4 — Thorn Sovereign | Kelp Guardian motif, sharpened into a quicker rhythm | Towering kelp fronds and root arches |
| 5 — Whiteout | Ice Leviathan motif, reshaped into a glacial battle theme | Jagged ice ridges and aurora ribbons |
| 6 — Pressure King | Hadal Sovereign motif, deepened into a pulsing pressure march | Black-smoker chimneys and bioluminescent vent plumes |
| 7 — Ragnarök | Frost Jötunn motif, transformed into a northern battle theme | Yggdrasil roots, rune stones and northern aurora |

The echo fights attack more frequently as their health drops. Bonus-stage completion is tracked separately from the main 21-level campaign, and cleared echoes remain replayable. Bonus stages do not award duplicate campaign badges.

### Ultimate finale — The Convergence

Defeat **all seven** guardian echoes to unlock one final endgame level: **The Convergence — Heart of All Realms**. Its route remixes the Nordic and hadal arenas with shifting realm fragments, cross-current hazards, and a final arena at the heart of a luminous rift. The final boss, **The Primordial Convergence**, is a many-form chimera that fuses the silhouettes, colours and signature attacks of all seven original guardians and their empowered echoes. Its multi-phase attack cycle rotates through arcing volleys, aimed shard fans, telegraphed charges, thorn and pressure rings, repositioning, and a mixed crossfire finale. Each pattern has readable gaps; the encounter grows more demanding as the boss loses health. Defeating it records the true endgame completion. The finale also combines the gravity-well mechanic: a rune anchor draws the final realm shard into a linked balance cradle before the heart can be harmonized.

## Collectibles and power-ups

| Item | Effect |
|---|---|
| Sea Berry | Enlarges the player to 1.4× and grants one shield hit |
| Golden Krill | Enlarges the player to 1.8×, boosts jump to 1.35× and grants one shield hit |
| Bubble Shell | Grants one shield hit without changing size or jump; combines with either size upgrade |
| Bonus Life | Adds one life |
| Checkpoint | Sets the player's recovery point |

Sea Berry and Golden Krill are mutually exclusive size upgrades: collecting one replaces the other. Bubble Shell is an independent defensive layer and can be collected before or after either size upgrade without shrinking the Orca. When the shield absorbs a hit, only protection is consumed; size and jump boosts remain until power-ups are explicitly cleared during recovery.

## Two-player co-op

Choose **Players: 2 (co-op)** on the main menu to play with a friend on one keyboard. Player 2 gets their own character and colour (pick them under the toggle).

| | Move | Swim up | Swim down | Shoot |
| --- | --- | --- | --- | --- |
| Player 1 | A / D | W or Space | S | F |
| Player 2 | ← / → | ↑ | ↓ | Enter |

- Lives, score, checkpoints and badges are shared by the team; power-ups and shields belong to whoever collects them.
- The camera follows the leader and the other player is kept on screen. A player who falls into the void costs one life and rejoins their partner; losing every life sends both back to the checkpoint.
- Enemies and bosses chase the nearest player. A level ends when either player reaches the exit (after the boss, where there is one).
- Co-op is a session setting: saves store the main player's progress, and loading a save puts player 2 beside player 1. The on-screen touch buttons control player 1.
- Developers: `createGameRuntime().setPlayerCount(2)`; the world takes `world.players`, and `world.setCoop({ player, input, powerUps })` adds a second slot.

## Level badges and player profile

Every level has a dedicated badge collectible placed along its platform route. Collecting it adds that level's badge to the profile collection.

- Use the in-game **Badges / Profile** control to open the collection.
- The collection displays all 21 level badges, including locked or uncollected badges.
- Earned badges receive their own illustrated medallion treatment; unearned badges remain visually subdued.
- Opening the profile pauses the dive. Choose **Return to Dive** to resume.
- Badge ownership is included in portable save files and persists when a save is loaded. Replaying a level does not award duplicate copies.

## World map

The world map is presented as an **Expedition Atlas**, with a distinct visual identity for each of the seven realms. Its route and level markers communicate campaign progression, cleared levels, available stages, locked stages and guardian encounters.

## Develop and verify

The integrated application package and its scripts are in `src/`:

```bash
cd src
npm test
npm run check
npm run build
```

The tests live in the repository-level `tests/` directory. Run `npm run build` from `src/`; the standalone HTML is written to the repository-level `dist/orca-adventure.html`, and CI uploads that file as an artifact. Browser playtesting is a separate acceptance requirement; passing automated tests alone does not establish visual or gameplay acceptance.

## Repository guide

- `src/` — integrated game runtime and production source
- `tests/` — automated tests for the integrated project
- `demo/` — browser entry points and demos
- `docs/` — current public module and API documentation
- `architecture/` — shared contracts and integration status
- `agents/` — original specialist work briefs, retained as historical planning material
- `project/` — project-wide rules and acceptance checklist

The `src/AGENT_*_HANDOFF.md` files are historical specialist handoffs, not authoritative current status. Use `architecture/INTEGRATION_STATUS.md`, the source code and the latest CI run for current integration state. Keep documentation aligned with implementation and tests.

