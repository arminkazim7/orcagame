# Orca Adventure

A browser-based underwater platform adventure built with HTML5 Canvas and JavaScript ES modules. Explore seven themed worlds, solve environmental puzzles, defeat guardians, collect level badges and uncover a secret bonus campaign.

## Player guide

- [Start playing](#start-playing)
- [Controls](#controls)
- [Campaign and level guide](#campaign-and-level-guide)
- [Enemies and guardians](#enemies-and-guardians)
- [Collectibles and power-ups](#collectibles-and-power-ups)
- [Bonus campaign](#bonus-campaign)
- [Tide Trials](#tide-trials)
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

Use the in-game **Interact** prompt when a puzzle device or mechanism can be activated. The same interaction action is used for switches, rune anchors and other marked devices. Whistle emits an expanding double ring; low pulse emits a single, heavier ring and briefly nudges nearby small fish away without harming them; contact call emits a dotted ring. In co-op, a nearby partner answers a contact call, while nearby companions rally to follow the caller. In Level 2, after waking the blue anemone, whistle near the optional garden crystal to make it resonate. Later, when the glowfish school is nearby, stand beside the optional creature plate and whistle to lure the school onto it; the latched plate opens a hidden grotto gate. The on-screen touch controls include **WHISTLE**, **LOW PULSE** and **CONTACT CALL**.

### Adaptive music

Every campaign level and Echo Trial builds a distinct musical phrase as required puzzle devices are solved. Each solved device adds its synthesized note to the current track; completing the puzzle resolves the phrase with a short cadence. The HUD shows non-colour progress pips, including when music is muted. Echo Trials use their own remixed motifs; the final Convergence keeps its separate finale music.

### Two-player co-op

Choose **Players: 2 (co-op)** on the main menu to play with a friend on one keyboard. Player 2 has a separate character and colour; choose the colour using the player toggle.

- Lives, score, checkpoints and badges are shared by the team. Power-ups and shields belong to the player who collects them.
- The camera follows the leader and keeps the other player on screen. If a player falls into the void, the team loses one life and that player rejoins their partner. Losing all lives sends both players back to the checkpoint.
- Enemies and bosses target the nearest player. Either player can reach the exit to finish a level, after its boss has been defeated where applicable.
- Co-op is a session setting. Saves store the main player's progress; loading a save places Player 2 beside Player 1. On-screen touch buttons control Player 1.


### Orca Voice

Use **C** for WHISTLE, **V** for LOW PULSE and **B** for CONTACT CALL (Player 2: Numpad *, + and −). Whistle attracts the glowfish school in Anemone Gardens for a short time; low pulse briefly nudges nearby small fish away without damaging them; contact calls rally nearby companions and receive a partner response in co-op. Two-player harmony gates use two different calls inside a short timing window, with a separate optional fallback for solo play.

## Campaign and level guide

This section is the single player-facing reference for the complete campaign: all 21 regular levels, all seven Echo Trials, their puzzle objectives, optional discoveries, guardian rules and the final Convergence. The separate files under `docs/level-design/` remain implementation/design notes rather than alternate player guides.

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

### Level-by-level guide

The main campaign has 21 individually authored levels. Each entry lists the required route and one optional discovery; optional discoveries never block campaign completion.

| Level | Name | Main objective and puzzle route | Optional discovery |
|---:|---|---|---|
| 1 | **The Living Reef** | Awaken three coral growths. Follow the glowing filaments through the shell nursery and anemone channel to open the reef gate. | A bubble trail leads to a hidden shell-bed collectible. Seedshot can grow a temporary shelf over the thorn gap. |
| 2 | **Anemone Gardens** | Guide a glowfish school through three basins by activating anemones, redirecting currents and opening coral petals until the central lantern lights. | Follow the glowfish that leaves the school to a secluded collectible nook. |
| 3 | **Heart of the Reef** | Restore the Tide, Glow and Root Hearts in any order to open the central chamber and face the Coral Warden. | Restore a hidden fourth heart fragment to open a collectible alcove. |
| 4 | **Forgotten Entrance** | Use magnetic attraction to seat an iron relic, then move a column and align guardian statues and mirrors to focus three beams on the entrance seal. | Read the glyph in the shadow of a misaligned statue to find a concealed wall niche. |
| 5 | **Flooded Archives** | Route water through three sluices, repel an iron relic into its cradle, and guide a stone weight through the channels to power the archive lift. | Divert the waterwheel current to reach a dry archive alcove and collectible. |
| 6 | **Colossus Sanctuary** | Balance the sanctuary weight, transfer the magnetic core between two cradles, align the observatory beam and open both pressure valves to awaken the Ruin Colossus. | Find the fourth pressure plate to reveal a treasure vault. |
| 7 | **Echo Caverns** | Compare sonar returns, move a resonant crystal into its relay socket and route echoes to activate three beacons. | Decode a hidden echo pattern that points to a collectible alcove. |
| 8 | **Vent Labyrinth** | Map hidden channels with sonar and redirect three thermal vents through baffles and a crystal regulator to stabilise the rift gate. | Follow an unused vent branch to a warm cavern collectible. |
| 9 | **Rift Below** | Use a resonant relay to reveal the Current Anchor, then stabilise the Echo, Current and Light Anchors to expose the Abyss Emperor. | Combine sonar with a distant light beacon to reveal a trench-record alcove. |
| 10 | **Tangled Forest** | Open three root gates by activating seedling switches and rotating a kelp fan to route the current through the forest. | Follow a faint spore trail against the main current to a collectible behind a root curtain. |
| 11 | **Spore Gardens** | Activate the three spore bells in amber, teal, violet order, then route the current through the crosswind bowl to wake the central bloom. | A harmless wrong-order sequence reveals a spore constellation pointing to a collectible. |
| 12 | **Kelp Cathedral** | Restore the Tide, Spore and Anchor Pillars in any order to open the cathedral heart and face the Kelp Guardian. | Restore a fourth unlit root vein to reach a collectible alcove and mural. |
| 13 | **Frozen Labyrinth** | Align ice mirrors, reveal a hidden receiver with sonar and light the shore, frost and aurora prisms to open the seal. | Aim a reflector at a secondary receiver to illuminate a collectible alcove. |
| 14 | **Drifting Ice Fields** | Open three crossing-current valves and guide each marked floe into its matching mooring to stabilise the crossing. | Divert a current temporarily to expose a quiet ice cave. |
| 15 | **Aurora Vault** | Activate the beacons in pulse order, align the prism wheel and reveal the powered archive receiver to open the vault and face the Ice Leviathan. | Complete a fourth beam route to reveal an aurora mural and collectible. |
| 16 | **Pressure Stations** | Open the North Chimney and Lower Lock valves, align the deflector and activate a sonar-revealed receiver to bring three pressure stations online. | Redirect a side current to reveal a warm sponge grotto. |
| 17 | **Black Smoker Fields** | Reveal the smoker receiver, align two baffles and use the repeating surge/quiet cycle to settle the basalt core before activating the regulator. | Enter a safe pocket during the repeating long lull to find a trench record and collectible. |
| 18 | **Abyssal Engine** | Restart the Intake, Echo and Vent rings in any order to open the arena and face the Hadal Sovereign. | Restore a fourth low-power ring to open an observation chamber. |
| 19 | **Rune Fjords** | Read the shoreline relief, reveal the sky rune with sonar, activate the shore, tide and sky runes in order, then align the fjord gate wheel. | Find the incomplete rune pattern on a side wall to locate a hidden collectible. |
| 20 | **Roots of Yggdrasil** | Set the western gravity rune to attract and the eastern rune to repel, route both root weights into their linked cradles, reveal and activate the Rune Hollow runes, then align the World Tree mirror to light the root prism. | Aim the mirror at a secondary beam segment to reveal a side-root collectible and story detail. |
| 21 | **Ragnarok Sanctum** | Complete the three fjord runes, set the sanctum gravity anchor to attract and draw the World Root into its linked cradle, align the sanctum prism and activate the aurora seal to open the gate and face the Frost Jötunn. | Align a non-required beam to reveal a fourth seal fragment. In co-op, the optional duet cache uses dawn/dusk runes; solo play has a shared release switch. |

### Reading the puzzle language

The campaign introduces mechanics gradually and then combines them in later levels:

- **Living systems and currents:** interact with coral, anemones and switches; use visible water flow to find routes.
- **Objects and light:** move marked puzzle objects, use linked cradles, rotate mirrors and follow the beam to its receiver.
- **Sonar and echoes:** pulse sonar to reveal hidden devices and geometry; compare echo responses and use marked relays.
- **Sequences and environmental routing:** observe visual clues, activate runes or bells in order, and redirect currents or vent lanes.
- **Gravity wells in Nordic Realms and the bonus campaign:** interact with a rune anchor to cycle its state: **○ dormant**, **+ attract**, or **− repel**. In Levels 19–21, gated fields pull or repel the orca and route only their marked root weights; in bonus stages, fields move only their assigned puzzle object. Select the polarity shown for the target. Fields remain inactive until their authored prerequisite is met, and solid platforms still block gravity-driven objects.

If a mechanism does not respond, look for a nearby clue, a missing prerequisite or a linked object that has not reached its marked cradle. Puzzle progress is designed to be readable from changes in the environment.

### Bonus stages — The Seven Echoes

Collect **all 21 level badges** to unlock **The Seven Echoes**, a seven-stage guardian rematch gauntlet. Each echo is an empowered alternate form of one of the realm guardians. Every trial adds a distinct fight rule, a readable telegraph and a phase-two escalation; the table below is the player-facing reference for all seven encounters.

| Stage | Echo guardian | Trial rule and how to respond |
|---:|---|---|
| 1 | **Crown of Tides** — Coral Warden | **Flood/ebb cycle:** swim through the gap in the sweeping tidal wall while the shell is sealed; attack during the ebb when the shell opens. In phase two, pop chorus pearls to extend the opening. |
| 2 | **Echo Titan** — Ruin Colossus | **Echo recall:** keep moving when it marks previous player positions for delayed cross-bursts and aimed shots. It is vulnerable only while ringing and standing still; phase two marks more positions further back in time. |
| 3 | **Void Crown** — Abyss Emperor | **Void veil:** pulse sonar to reveal and stun the nearly invisible, teleporting hunter during its attack window. In phase two, sonar also exposes its firing decoy. |
| 4 | **Thorn Sovereign** — Kelp Guardian | **Thorn regrowth:** sever seedpods before they bloom into thorn rings and heal the boss. Clear every pod to expose the guardian; phase two adds more, faster-growing pods that fire thorns. |
| 5 | **Whiteout** — Ice Leviathan | **Mirror ward:** avoid firing into the rotating reflective ward; circle to strike the exposed flank. In phase two, the ward tracks the player, so keep changing position. |
| 6 | **Pressure King** — Hadal Sovereign | **Pressure wake:** read the mine placements, then swim through the gaps between sequential vertical pressure columns. Attack during the exhaustion window after the sequence; phase two detonates from both ends inward. |
| 7 | **Ragnarök** — Frost Jötunn | **Rune sequence:** shoot the three illuminated runes in their displayed order to expose the heart. A wrong shot or timeout triggers a counterattack and resets the sequence; phase two uses a longer, faster sequence. |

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

## Tide Trials

Choose **Tide Trials · Daily Puzzles** from the main menu for three new challenges: **Easy**, **Medium** and **Hard**. The daily set changes at **00:00 UTC** and can be played in solo or local co-op. Each challenge uses familiar puzzle devices in a compact arena; harder tiers add ordered resonators or a pushable echo core that must visit two cradles before the final switch.

Every daily challenge is generated offline from the UTC date and a deterministic seed. Before it appears, the game checks that its layout is inside the safe playfield and asks the same puzzle runtime used by the campaign to find a solution within the tier's action limits. A challenge that cannot be proven solvable or is outside its difficulty bounds is rejected rather than shown.

**How generation works**

1. The current UTC date becomes a stable daily seed.
2. The selected tier derives a deterministic realm and template variant from that seed.
3. The layout validator checks safe bounds, device spacing, hazards, spawn and exit support.
4. The puzzle solver finds a route and independently replays it in a fresh runtime. Invalid or too-trivial candidates are rejected.
5. The share code stores the format version, seed and tier so the same challenge can be rebuilt offline.

Each card displays a **share code**. Enter a code on the Tide Trials screen to recreate the same realm, layout, puzzle and solution on another installation. Codes contain only a format version, seed and difficulty tier; no account, server or internet connection is needed. Tide Trials run in a separate arena and do not change campaign progression or portable campaign saves. The daily generator currently uses three small templates built from switches, sequence gates, pushable objects and persistent pressure plates.

## Badges, profile and world map

The Expedition Atlas includes a **Journal** for creatures discovered with pulse sonar. Scan any of the 15 regular enemy types throughout the campaign or one of the seven campaign guardians during its active encounter. The Journal groups 22 entries across all seven realms; unknown entries remain silhouettes until found. Each realm tracks its own completion, and logging every entry earns a distinct visual pod-marking crest. Realm names are adventure groupings, not claims about each species' natural habitat; several entries are deliberately drawn from very different real-world environments. Each real-creature entry links to a source; fictional guardians are labelled as in-game records. Discoveries and derived rewards are shared in local co-op and persist through portable saves.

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
