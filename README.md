# Orca Adventure

A browser-based underwater platform adventure built with HTML5 Canvas and JavaScript ES modules. Explore seven themed worlds, solve environmental puzzles, defeat guardians, collect level badges and uncover a secret bonus campaign.

## Player guide

- [Start playing](#start-playing)
- [Controls](#controls)
- [Campaign and level guide](#campaign-and-level-guide)
- [Enemies and guardians](#enemies-and-guardians)
- [Collectibles and power-ups](#collectibles-and-power-ups)
- [Bonus campaign](#bonus-campaign)
- [Badges, profile and world map](#badges-profile-and-world-map)

## Start playing

**Requirements:** Python 3 and Node.js 20+.

From the repository root, start a local web server:

```bash
# Windows
py -m http.server 8000

# macOS / Linux
python3 -m http.server 8000
```

Open [http://localhost:8000/demo/orca-adventure.html](http://localhost:8000/demo/orca-adventure.html) in your browser. Keep the server running while playing. The game uses JavaScript ES modules, so serve it over HTTP rather than opening the file directly with `file://`.

## Controls

| Action | Player 1 / solo | Player 2 (co-op) |
|---|---|---|
| Move left / right | A / D | ← / → |
| Swim up | W or Space | ↑ |
| Swim down | S | ↓ |
| Shoot | F | Enter |
| Whistle call | C | Numpad * |
| Low-pulse call | V | Numpad + |
| Contact call | B | Numpad − |

Use the in-game **Interact** prompt when a puzzle device or mechanism can be activated. The same interaction action is used for switches, rune anchors and other marked devices. Whistle emits an expanding double ring; low pulse emits a single, heavier ring; contact call emits a dotted ring. In co-op, a nearby partner answers a contact call, while nearby companions rally to follow the caller. In Level 2, after waking the blue anemone, whistle near the optional garden crystal to make it resonate. The on-screen touch controls include **WHISTLE**, **LOW PULSE** and **CONTACT CALL**.

### Two-player co-op

Choose **Players: 2 (co-op)** on the main menu to play with a friend on one keyboard. Player 2 has a separate character and colour; choose the colour using the player toggle.

- Lives, score, checkpoints and badges are shared by the team. Power-ups and shields belong to the player who collects them.
- The camera follows the leader and keeps the other player on screen. If a player falls into the void, the team loses one life and that player rejoins their partner. Losing all lives sends both players back to the checkpoint.
- Enemies and bosses target the nearest player. Either player can reach the exit to finish a level, after its boss has been defeated where applicable.
- Co-op is a session setting. Saves store the main player's progress; loading a save places Player 2 beside Player 1. On-screen touch buttons control Player 1.

## Campaign and level guide

The main campaign contains **21 levels across seven worlds**, with three levels in each realm. Every level has its own authored route, puzzle objective and optional discoveries. Each world ends with its guardian encounter.

| World | Realm | What to expect |
|---:|---|---|
| 1 | Coral Coast | Sunlit reefs, living coral, glowfish and gentle currents |
| 2 | Sunken Ruins | Ancient temples, movable relics, mirrors, sluices and water channels |
| 3 | Deep Sea Trench | Dark caverns, sonar, echo relays and vent routes |
| 4 | Kelp Forest | Root gates, spore sequences, seed weights and forest currents |
| 5 | Arctic Ice Shelf | Frozen mirrors, reflected light, floe routing and aurora prisms |
| 6 | Hadal Depths | Black-smoker chimneys, pressure valves, vent rhythms and deep-sea machinery |
| 7 | Nordic Realms | Rune sequences, root anchors, linked cradles and the World Tree |

### Level-by-level overview

| Level | Name | Main objective |
|---:|---|---|
| 1 | **The Living Reef** | Awaken three coral growths to open the reef gate |
| 2 | **Anemone Gardens** | Guide a glowfish school through garden basins to light the central lantern |
| 3 | **Heart of the Reef** | Restore the Tide, Glow and Root Hearts before facing the Coral Warden |
| 4 | **Forgotten Entrance** | Align guardian statues and mirrors to focus light on the temple seal |
| 5 | **Flooded Archives** | Route water through sluices and guide a marked relic and stone weight into their cradles |
| 6 | **Colossus Sanctuary** | Transfer the magnetic core, restore the sanctuary systems and awaken the Ruin Colossus |
| 7 | **Echo Caverns** | Use sonar and a resonant crystal relay to activate three echo beacons |
| 8 | **Vent Labyrinth** | Map hidden channels and redirect three vent streams to stabilise the rift gate |
| 9 | **Rift Below** | Stabilise the Echo, Current and Light Anchors before confronting the Abyss Emperor |
| 10 | **Tangled Forest** | Open three root gates by activating switches and redirecting a current |
| 11 | **Spore Gardens** | Activate the garden's spore bells in the correct sequence |
| 12 | **Kelp Cathedral** | Restore the Tide, Spore and Anchor Pillars before facing the Kelp Guardian |
| 13 | **Frozen Labyrinth** | Align ice mirrors to guide light to the shore, frost and aurora prisms |
| 14 | **Drifting Ice Fields** | Bring three marked floes into their matching moorings |
| 15 | **Aurora Vault** | Activate the beacon sequence and focus the aurora beam to open the vault |
| 16 | **Pressure Stations** | Bring three pressure stations online using valves, currents and a sonar-revealed receiver |
| 17 | **Black Smoker Fields** | Route repeating vent pulses through deflectors and settle the basalt core |
| 18 | **Abyssal Engine** | Restart the Intake, Echo and Vent rings before facing the Hadal Sovereign |
| 19 | **Rune Fjords** | Read the shoreline clue, activate three runes in order and align the fjord gate |
| 20 | **Roots of Yggdrasil** | Seat two root weights, reveal the hidden runes and align the World Tree mirror |
| 21 | **Ragnarok Sanctum** | Restore the three sanctum seals and challenge the Frost Jötunn |

### Reading the puzzle language

The campaign introduces mechanics gradually and then combines them in later levels:

- **Living systems and currents:** interact with coral, anemones and switches; use visible water flow to find routes.
- **Objects and light:** move marked puzzle objects, use linked cradles, rotate mirrors and follow the beam to its receiver.
- **Sonar and echoes:** pulse sonar to reveal hidden devices and geometry; compare echo responses and use marked relays.
- **Sequences and environmental routing:** observe visual clues, activate runes or bells in order, and redirect currents or vent lanes.
- **Gravity wells in the bonus campaign:** interact with a rune anchor to cycle its state: **○ dormant**, **+ attract**, or **− repel**. Select the polarity shown for the marked target. Bonus-stage fields affect only their assigned puzzle object and remain inactive until the stage's prerequisite is met.

If a mechanism does not respond, look for a nearby clue, a missing prerequisite or a linked object that has not reached its marked cradle. Puzzle progress is designed to be readable from changes in the environment.

## Enemies and guardians

The game features **15 regular enemy types**, **seven campaign guardians**, and **seven empowered guardian echoes** in the secret bonus campaign. Regular enemies patrol, pursue or attack using distinct movement patterns. A well-timed downward stomp defeats regular enemies; keep moving when ranged enemies begin an attack and watch for wind-ups before lunges, bursts and blink attacks.

### Regular enemies

| Enemy | Appearance | Behaviour |
|---|---|---|
| **Walker** | Purple reef crawler with a domed shell and pincers | Patrols platforms and turns at platform edges |
| **Flyer** | Pink glow-jellyfish with trailing tentacles | Hovers and drifts along an aerial patrol |
| **Shooter** | Green spined puffer with a cannon muzzle | Patrols and fires aimed shots when the player enters range |
| **Razorfin** | Coral-red predator with a dorsal fin and forked tail | Makes fast aerial passes and high-speed dashes |
| **Electric Ray** | Cyan diamond-shaped ray with luminous markings | Glides through its patrol area and aims electric bolts |
| **Undertow Eel** | Violet ribbon-bodied eel with a glowing lure | Signals its target, then lunges toward the player's last position |
| **Bubble Mine** | Pink floating orb with a pulsing core | Bobs in place and releases a six-direction bubble burst nearby |
| **Frost Wisp** | Pale-blue spirit with an icy crown and bright eye | Drifts, vanishes briefly, reappears near the player and fires ice shards |
| **Angelfish** | Golden tropical fish with tall fins | Slow, gentle hovering patrol |
| **Clownfish** | Orange fish with white bands | Quick zigzag movement |
| **Piranha** | Red fish with visible teeth | Patrols and snaps at nearby players |
| **Swordfish** | Blue fish with a long pointed bill | Telegraphs and launches a targeted charge |
| **Lionfish** | Purple-red fish with venom spines | Fires a three-projectile spine fan |
| **Lanternfish** | Deep-sea fish with a glowing lure | Fires a single luminous projectile |
| **Barracuda** | Long blue predator with sharp teeth | Hunts at range and dashes after a wind-up |

Fish are introduced progressively from level 2 through level 19. See [Enemy Types and Encounter Progression](docs/ENEMIES.md) for the full encounter progression and save-state details.

### The seven campaign guardians

| Guardian | Realm | Signature encounter |
|---|---|---|
| **Coral Warden** | 1 — Coral Coast | Lobs arcing fire shots across the arena; watch the projectile arcs and keep moving |
| **Ruin Colossus** | 2 — Sunken Ruins | Sends a five-shard ice fan toward the player's position; change elevation or pass through the gaps |
| **Abyss Emperor** | 3 — Deep Sea Trench | Alternates a direct bolt with a telegraphed horizontal charge |
| **Kelp Guardian** | 4 — Kelp Forest | Alternates radial projectile bursts with summoned ground minions |
| **Ice Leviathan** | 5 — Arctic Ice Shelf | Relocates near the player before releasing a projectile ring; its second phase intensifies the barrage |
| **Hadal Sovereign** | 6 — Hadal Depths | Combines pressure-charged shots with fast arena-crossing dashes |
| **Frost Jötunn** | 7 — Nordic Realms | Launches a broad fan of ice shards; careful timing is essential |

## Collectibles and power-ups

| Item | Effect |
|---|---|
| **Sea Berry** | Enlarges the player to 1.4× and grants one shield hit |
| **Golden Krill** | Enlarges the player to 1.8×, boosts jump to 1.35× and grants one shield hit |
| **Bubble Shell** | Grants one shield hit without changing size or jump |
| **Bonus Life** | Adds one life |
| **Checkpoint** | Sets the player's recovery point |
| **Level badge** | Adds that level's badge to the profile collection |

Sea Berry and Golden Krill are mutually exclusive size upgrades: collecting one replaces the other. Bubble Shell is independent and can be collected before or after either size upgrade without shrinking the Orca. When a shield absorbs a hit, only the protection is consumed; size and jump boosts remain until power-ups are explicitly cleared during recovery.

## Bonus campaign

Collect **all 21 level badges** to unlock **The Seven Echoes**, a seven-stage guardian rematch gauntlet. Each echo is an empowered alternate form of one of the realm guardians, with its own name, visual treatment, increased durability and a more demanding attack pattern.

| Stage | Echo guardian | Signature attack |
|---:|---|---|
| 1 | **Crown of Tides** — Coral Warden | Sweeping seven-shot tidal fan |
| 2 | **Echo Titan** — Ruin Colossus | Dense nine-shot rune barrage |
| 3 | **Void Crown** — Abyss Emperor | Sixteen-projectile void pulse ring |
| 4 | **Thorn Sovereign** — Kelp Guardian | Thorn ring backed by Razorfin support |
| 5 | **Whiteout** — Ice Leviathan | Wide eleven-shot ice storm |
| 6 | **Pressure King** — Hadal Sovereign | Twenty-shot pressure wave |
| 7 | **Ragnarök** — Frost Jötunn | Heavy thirteen-shot frost volley |

### Gravity-well challenges

Each Echo Trial has one dedicated rune anchor and one marked puzzle object. Interact with the anchor to cycle **○ dormant**, **+ attract**, and **− repel**. Match the stage's required polarity and complete its progression prerequisite before expecting the field to move its target. The field affects only its assigned puzzle object, not the player or enemies. Guide the object to its linked cradle and let it settle.

| Bonus stage | Target and required polarity | Unlock condition |
|---|---|---|
| **Crown of Tides** | Attract (+) the tidal pearl into its cradle | Restore all three chorus pearls and turn the tidal vane |
| **Echo Titan** | Repel (−) the eastern foundry weight into its cradle | Open the resonance bridge |
| **Void Crown** | Attract (+) the orbit shard into the void cradle | Find all three void signatures and bind the void heart |
| **Thorn Sovereign** | Repel (−) the thornheart seed into its cradle | Aim the thornheart fan |
| **Whiteout** | Repel (−) the ice relic through the whiteout route | Reveal the hidden whiteout shard |
| **Pressure King** | Repel (−) the deep pressure core into its cradle | Open both pressure valves |
| **Ragnarök** | Attract (+) the last world-root anchor into its cradle | Open the last world-root current |

**Tips:** A dormant anchor is off; cycle it until its displayed + or − matches the stage requirement. If the target does not move, complete the prerequisite and check the polarity. Pressure King's timed pressure pulse is a separate hazard, not a replacement for the gravity anchor.

Each echo stage has an original synthesized music remix and a dedicated layered backdrop inspired by its matching realm. The echo fights attack more frequently as their health drops. Bonus completion is tracked separately from the main 21-level campaign, cleared echoes remain replayable, and bonus stages do not award duplicate campaign badges.

### Ultimate finale — The Convergence

Defeat **all seven** guardian echoes to unlock **The Convergence — Heart of All Realms**. Its route combines Nordic and hadal arenas with shifting realm fragments, cross-current hazards and a final arena at a luminous rift. The final boss, **The Primordial Convergence**, combines the silhouettes, colours and signature attacks of the seven original guardians and their empowered echoes. Its multi-phase cycle mixes arcing volleys, shard fans, telegraphed charges, thorn and pressure rings, repositioning and a crossfire finale.

The finale also uses a gravity well: after the third realm fragment is restored, set the rune anchor to attract (+) and draw the final realm shard into its balance cradle before harmonizing the heart.

## Badges, profile and world map

- Every level has a dedicated badge collectible along its route. Collect it to add that level's badge to the profile.
- Use the in-game **Badges / Profile** control to view all 21 badges, including locked and uncollected ones.
- Earned badges receive their own illustrated medallion treatment; unearned badges remain visually subdued.
- Opening the profile pauses the dive. Choose **Return to Dive** to resume.
- Badge ownership is included in portable save files. Replaying a level does not award duplicate copies.
- The **Expedition Atlas** world map shows the seven realms, route markers, cleared levels, available stages, locked stages and guardian encounters.

## Runtime reliability

The simulation uses bounded sub-steps after long frames, menu-safe keyboard handling and a single canonical level label. Respawns share one safe-start routine with configurable invulnerability and recovery timing. Event dispatch continues through all listeners before reporting subscriber failures; bonus unlock and level-completion notifications are idempotent.

## Developer guide

The integrated application package and its scripts are in `src/`:

```bash
cd src
npm test
npm run check
npm run build
```

Tests live in the repository-level `tests/` directory. Run `npm run build` from `src/`; the standalone HTML is written to `dist/orca-adventure.html` at the repository root, and CI uploads that file as an artifact. Browser playtesting is a separate acceptance requirement; passing automated tests alone does not establish visual or gameplay acceptance.

### Repository guide

- `src/` — integrated game runtime and production source
- `tests/` — automated tests for the integrated project
- `demo/` — browser entry points and demos
- `docs/` — player-facing module, API and level-design documentation
- `architecture/` — shared contracts and integration status
- `agents/` — original specialist work briefs, retained as historical planning material
- `project/` — project-wide rules and acceptance checklist

The `src/AGENT_*_HANDOFF.md` files are historical specialist handoffs, not authoritative current status. Use `architecture/INTEGRATION_STATUS.md`, the source code and the latest CI run for current integration state. Keep documentation aligned with implementation and tests.
