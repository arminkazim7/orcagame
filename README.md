# Orca Adventure

A Python/Pygame underwater platform adventure. Explore seven themed campaign worlds, solve environmental puzzles, defeat guardians and collect level badges. The player guide and technical project instructions are now collected in this README.

The Python implementation is a separate port; it is not yet a feature-complete replacement for the former JavaScript implementation. The JavaScript implementation was removed from `main`; its final source is available at tag `javascript-final`.

## Player guide

- [Controls](#controls)
- [Campaign and level guide](#campaign-and-level-guide)
- [Enemies and guardians](#enemies-and-guardians)
- [Collectibles and power-ups](#collectibles-and-power-ups)
- [Tide Trials](#tide-trials)
- [Badges, profile and world map](#badges-profile-and-world-map)

## Controls

Player 1 uses the first column in solo play and Player 2 uses the second column in local co-op.

| Action | Player 1 / solo | Player 2 (co-op) |
|---|---|---|
| Move left / right | A / D | ← / → |
| Swim up | W or Space | ↑ |
| Swim down | S | ↓ |
| Shoot | F | Enter |
| Whistle call | C | Numpad * |
| Low-pulse call | V | Numpad + |
| Contact call | B | Numpad − |

Use the in-game **Interact** prompt when a puzzle device or mechanism can be activated. This interaction is used for switches, rune anchors and other marked devices.

Orca Voice calls have distinct visual cues and effects:
- **Whistle** emits an expanding double ring. In Anemone Gardens, use it near the optional garden crystal to make it resonate, or near the glowfish school to lure the school onto the optional creature plate and open a hidden grotto gate.
- **Low pulse** emits a single, heavier ring and briefly nudges nearby small fish away without harming them.
- **Contact call** emits a dotted ring, rallies nearby companions to follow the caller and receives a response from a nearby co-op partner.

On-screen touch controls are available for Player 1 and include **WHISTLE**, **LOW PULSE** and **CONTACT CALL**.

### Two-player co-op

Choose **Players: 2 (co-op)** on the main menu to play with a friend on one keyboard. Player 2 has a separate character and colour; choose the colour using the player toggle.

- Lives, score, checkpoints and badges are shared by the team. Power-ups and shields belong to the player who collects them.
- The camera follows the leader and keeps the other player on screen. If a player falls into the void, the team loses one life and that player rejoins their partner. Losing all lives sends both players back to the checkpoint.
- Enemies and bosses target the nearest player. Either player can reach the exit to finish a level, after its boss has been defeated where applicable.
- Co-op is a session setting. Saves store the main player's progress; loading a save places Player 2 beside Player 1.

## Campaign and level guide

This section is the single player-facing reference for all campaign and bonus content. Worlds 1–7 contain the 21 regular levels; **World 8 — Bonus stages** contains the seven Echo Trials and their finale, The Convergence. The separate files under `docs/level-design/` remain implementation/design notes rather than alternate player guides.

The main campaign contains **21 levels across seven worlds**, with three levels in each realm. Every level has its own authored route, puzzle objective and optional discoveries. Each world ends with its guardian encounter. Completing all 21 level badges unlocks **World 8 — Bonus stages**.

| World | Realm | What to expect |
|---:|---|---|
| 1 | Coral Coast | Sunlit reefs, living coral, glowfish and gentle currents |
| 2 | Sunken Ruins | Ancient temples, movable relics, mirrors, sluices and water channels |
| 3 | Deep Sea Trench | Dark caverns, sonar, echo relays, vent routes and optional echo-memory secrets |
| 4 | Kelp Forest | Root gates, spore sequences, seed weights and forest currents |
| 5 | Arctic Ice Shelf | Frozen mirrors, reflected light, floe routing and aurora prisms |
| 6 | Hadal Depths | Black-smoker chimneys, pressure valves, vent rhythms and deep-sea machinery |
| 7 | Nordic Realms | Rune sequences, root anchors, linked cradles and the World Tree |
| 8 | Bonus stages | Seven empowered guardian Echo Trials, dedicated gravity-well puzzles and the final Convergence |

### Level-by-level guide

Worlds 1–7 contain 21 individually authored campaign levels. World 8 is unlocked by earning all 21 campaign badges. Its seven Echo Trials are listed as Levels 22–28, followed by The Convergence as the World 8 finale. Optional discoveries never block campaign completion.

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
| 22 | **Crown of Tides** — Echo of the Coral Warden | Complete the flood/ebb trial: pass through the tidal wall while the shell is sealed, then attack during the ebb. Restore all three chorus pearls and turn the tidal vane; set the rune anchor to **attract (+)** to guide the tidal pearl into its cradle. Phase two adds chorus pearls that extend the opening. | Pop the phase-two chorus pearls to extend the shell's vulnerable window. |
| 23 | **Echo Titan** — Echo of the Ruin Colossus | Keep moving through delayed cross-bursts and aimed shots. Attack only while the titan is ringing and still. Open the resonance bridge, then set the eastern foundry anchor to **repel (−)** to move its weight into the cradle. | Read the marked positions and keep changing elevation as the delayed bursts resolve. |
| 24 | **Void Crown** — Echo of the Abyss Emperor | Pulse sonar to reveal and stun the nearly invisible hunter during its attack window. Find all three void signatures and bind the void heart; set the anchor to **attract (+)** to draw the orbit shard into its cradle. | Use sonar to expose the firing decoy during phase two. |
| 25 | **Thorn Sovereign** — Echo of the Kelp Guardian | Sever seedpods before they bloom into thorn rings and heal the guardian. Aim the thornheart fan, then set the anchor to **repel (−)** to guide the thornheart seed into its cradle. | Clear every pod quickly; phase two adds faster-growing pods that fire thorns. |
| 26 | **Whiteout** — Echo of the Ice Leviathan | Avoid firing into the rotating reflective ward; circle around to strike the exposed flank. Reveal the hidden whiteout shard, then set the anchor to **repel (−)** to move the ice relic through the whiteout route and into its cradle. | Keep changing position when the mirror ward begins tracking you in phase two. |
| 27 | **Pressure King** — Echo of the Hadal Sovereign | Read the mine placements and swim through the gaps between sequential vertical pressure columns. Open both pressure valves, then set the anchor to **repel (−)** to guide the deep pressure core into its cradle. | Attack during the exhaustion window after each pressure sequence; phase two detonates from both ends inward. |
| 28 | **Ragnarök** — Echo of the Frost Jötunn | Shoot the three illuminated runes in their displayed order to expose the heart. Open the last world-root current, then set the anchor to **attract (+)** to draw the last world-root anchor into its cradle. | A wrong shot or timeout triggers a counterattack and resets the sequence; phase two uses a longer, faster sequence. |
| 29 | **The Convergence — Heart of All Realms** | Defeat all seven guardian echoes to unlock the finale. Traverse the Nordic and hadal arenas, restore the third realm fragment, then set the rune anchor to **attract (+)** and draw the final realm shard into its balance cradle before harmonizing the heart. Face **The Primordial Convergence**, whose multi-phase cycle combines the seven guardians' signature attacks. | Watch for the shifts between arcing volleys, shard fans, telegraphed charges, thorn and pressure rings, repositioning and the crossfire finale. |

### Reading the puzzle language

The campaign introduces mechanics gradually and then combines them in later levels:

- **Living systems and currents:** interact with coral, anemones and switches; use visible water flow to find routes.
- **Objects and light:** move marked puzzle objects, use linked cradles, rotate mirrors and follow the beam to its receiver.
- **Sonar and echoes:** pulse sonar to reveal hidden devices and geometry; compare echo responses and use marked relays.
- **Sequences and environmental routing:** observe visual clues, activate runes or bells in order, and redirect currents or vent lanes.
- **Gravity wells in Nordic Realms and the bonus campaign:** interact with a rune anchor to cycle its state: **○ dormant**, **+ attract**, or **− repel**. In Levels 19–21, gated fields pull or repel the orca and route only their marked root weights; in bonus stages, fields move only their assigned puzzle object. Select the polarity shown for the target. Fields remain inactive until their authored prerequisite is met, and solid platforms still block gravity-driven objects.

If a mechanism does not respond, look for a nearby clue, a missing prerequisite or a linked object that has not reached its marked cradle. Puzzle progress is designed to be readable from changes in the environment.

## Enemies and guardians

The game features **15 regular enemy types**, **seven campaign guardians**, and **seven empowered guardian echoes** in World 8. Regular enemies patrol, pursue or attack using distinct movement patterns. A well-timed downward stomp defeats regular enemies; keep moving when ranged enemies begin an attack and watch for wind-ups before lunges, bursts and blink attacks.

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


## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The Surface (F-05) is an intentional Pygame-only Arctic traversal extension, not a pending JavaScript parity item. PP-1 score-based extra lives, PP-2 Orcalord progression, PP-8 `GTA6` cheat unlock, PP-9 next-life HUD meter and PP-10 per-level best-time records and PP-11 breath/pressure validation parity, PP-12 Deep Sea Trench darkness/lantern lighting and PP-13 enemy/guardian rendering parity regression guards are implemented on merged feature branches; PP-14 presentation regression guards are implemented in merged PR #461. PP-15 adds a repeatable desktop/browser runtime acceptance runbook; it does not claim that manual acceptance has been performed. Automated execution and desktop/browser visual acceptance remain pending.

Test status is recorded once, in the *Verification record* of [AGENTS.md](AGENTS.md): the latest recorded run on 2026-12-19 (`5bb2da25`) had **14 failing of 1,705 tests**. PR #465 addresses those reported regressions; its full-suite CI result and a fresh uploaded report are still pending. No desktop/browser acceptance result is recorded.

PR #242 added regular-enemy and enemy-owned-projectile restore for Echo 1–7 and Convergence, persisted in validated `echo_walkers` checkpoints. It also added a shared route/follow runtime for the source-authored schools on campaign Levels 1 and 3 and Echo 1 and 4, including rendering, live-save import and checkpoint persistence. Existing Level 2 and Level 11 school adapters remain in place. PR #243 fixes the report regressions: JSON-stable projectile colours, per-stage Echo source-level expectations, matching restore difficulty, and bounded large-delta school updates. The source currently authors no per-school member/scatter rosters, no campaign predator/prey roster and only one timed Seedshot device; those are not missing authored features.

PP-5's expanded automated source-data parity guard is implemented on `main`; CI refreshes the JavaScript fixture and checks all 21 campaign layouts, campaign/Echo/Convergence puzzle data, school and companion contracts, light-network device bindings, guardian tuning and phase records. PP-7's static subsystem-by-subsystem source-vs-Python audit is recorded in [PP-7 — JavaScript/Pygame behavioural parity audit](docs/PARITY_AND_ACCEPTANCE.md#pp-7--javascriptpygame-behavioural-parity-audit). [PR #247](https://github.com/testuserforme123777-byte/orcagame/pull/247) is merged and ports the source-authored gameplay/boss/Echo/Convergence tracks and half-beat scheduler, campaign/Echo adaptive motifs, complete multi-note SFX/victory fanfare, positional sonar ping, multi-note Orca-call phrases, missing source note constants, Player 2 defaults and Norn's Shade shortcuts (including migration of existing default bindings). [PR #249](https://github.com/testuserforme123777-byte/orcagame/pull/249) is also merged; it aligns Player 2 defaults with the save schema while retaining built-in legacy interaction aliases. The latest uploaded report passes with 1,645/1,653 tests and 8 skips. Desktop campaign/guardian playthroughs, input/audio acceptance, Pygbag build/browser testing and visual/accessibility acceptance remain open; the port is not yet a feature-complete replacement. Previously reported coral-layering, Level 4 mirror-interaction, Journal icon-overlap and badge-count issues are listed for current-build retest in [AGENTS.md](AGENTS.md).

## Requirements and setup

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install the port and its test/browser dependencies from this directory:

```powershell
py -m pip install -e ".[test,web]"
```

Node.js and npm are not required for the Python test suite.

## Run and verify

Run the desktop game:

```powershell
py main.py
```

Run the tests:

```powershell
py -m pytest
```

Package for the browser:

```powershell
py -m pygbag .
```

Pygbag serves the local build at the address it reports (normally
`http://localhost:8000`). The normal URL launches the game; append
`?editor=1` (for example, `http://localhost:8000/?editor=1`) to launch the
standalone level editor. Both browser entry points use cooperative asynchronous
loops and yield to the browser event loop each frame. Source sprite sheets are
stored under `assets/`; the runtime does not request remote game assets.

## Developer shortcuts

These are development shortcuts for selecting content directly; the normal title and stage selectors remain available.

| Shortcut | Starts |
|---|---|
| F1–F21 | Campaign Levels 1–21, respectively |
| Ctrl+B, Ctrl+N, Ctrl+M, Ctrl+G, Ctrl+H, Ctrl+J, Ctrl+K | Echo 1–7, respectively |


## Technical references

- [Port agent file](AGENTS.md) — module parity map, gaps, open acceptance work, porting workflow, rules and checklists.
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)

## Documentation index

The player guide is included above. The remaining documents are supporting references, design notes, audits and project records.

### Project status and audits

- [Backlog: features, mechanics and remaining gameplay work](docs/BACKLOG.md)
- [Native Level Editor — Full Gap Audit](docs/EDITOR_FULL_AUDIT_2026-12-20.md)
- [Enemy types and encounter progression](docs/ENEMIES.md)
- [Parity audits, specifications and acceptance runbook](docs/PARITY_AND_ACCEPTANCE.md)

### Archived material

- [Historical Pygame port test report](docs/archive/root-test-reports/REPORT.md)
- [Historical JavaScript-era agent instructions](docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md)
- The archived JavaScript implementation is available at the `javascript-final` tag:

```sh
git worktree add ../orca-js javascript-final
```

### Level design

- [Campaign stage designs](docs/level-design/CAMPAIGN_STAGES.md)
- [Level designer instructions](docs/level-design/DESIGN_PRINCIPLES.md)
- [Mechanic designs](docs/level-design/MECHANICS.md)
- [Puzzle runtime, solver and Tide Trials](docs/level-design/PUZZLE_SYSTEMS.md)

### Project and architecture references

- [Acceptance checklist and verification plan](docs/project/ACCEPTANCE_AND_VERIFICATION.md)
- [Architecture: integration status, interfaces and terrain handoff](docs/project/ARCHITECTURE.md)
- [F-06 ecosystem puzzles: handoff and specifications](docs/project/F06_ECOSYSTEM.md)
- [Archive of agent handoffs](docs/project/HANDOFF_ARCHIVE.md)
- [Specialist agent handoff template](docs/project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md)

