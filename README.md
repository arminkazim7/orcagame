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

## Campaign

The campaign contains **21 levels across seven worlds**, with three levels in each realm.

| World | Realm | Theme |
|---:|---|---|
| 1 | Coral Cove | Bright coral reefs and warm-water hazards |
| 2 | Kelp Forest | Dense kelp passages and forest guardians |
| 3 | Arctic Depths | Frozen waters and icy encounters |
| 4 | Sunken Ruins | Ancient underwater structures and traps |
| 5 | Abyssal Reach | The deepest reaches before the hadal descent |
| 6 | Hadal Depths | Bioluminescent caverns, black-smoker vents and the hadal throne |
| 7 | Nordic Realms | Frozen fjords, rune bridges, Yggdrasil roots and Valhalla-inspired architecture |

The Hadal Depths and Nordic Realms each add three authored stages, with individual platform routes, hazards, enemy placements, pickups, checkpoints and level badges. Their guardians are the **Hadal Sovereign**, a deep-sea serpent, and the **Frost Jötunn**, a crystalline giant.

## Enemies and guardians

The game currently has **eight regular enemy types** and **seven world guardians**. Regular enemies have distinct silhouettes and behaviors:

| Enemy | Visual design | Movement / attack pattern |
|---|---|---|
| Walker | Purple reef-crawler with a domed shell, pincers and articulated legs | Ground patrol; turns at platform edges |
| Flyer | Pink glow-jellyfish with a domed bell and trailing tentacles | Hovers and drifts along an aerial patrol |
| Shooter | Green spined puffer turret with a cannon muzzle | Ground patrol; fires aimed shots when the player enters range |
| Razorfin | Coral-red streamlined predator with a forked tail, dorsal fin and teeth | Fast aerial patrol; periodically reverses into a high-speed dash |
| Electric Ray | Cyan diamond-shaped ray with a long tail and glowing electrical markings | Gliding patrol; aims slow electric bolts toward the player |
| Undertow Eel | Violet ribbon-bodied eel with swept fins and a glowing lure | Circles in the water, telegraphs its target, then lunges toward the player's last position |
| Bubble Mine | Pink floating orb with a scalloped shell rim and pulsing core | Bobs in place; releases a six-way radial burst of slow bubbles when the player is nearby |
| Frost Wisp | Pale-blue spectral spirit with an icy crown and bright central eye | Drifts, briefly vanishes, reappears beside the player and fires a three-shard ice fan |

All eight regular enemy types are dangerous on contact. A successful downward stomp defeats them. Ranged attacks can also damage the player; watch for the wind-up cues on lunges, bursts and blinks.

Each of the seven worlds has its own guardian encounter:

| Guardian | World | Combat identity |
|---|---|---|
| Coral Warden | 1 — Coral Cove | Brute guardian with fireball attacks |
| Kelp Guardian | 2 — Kelp Forest | Crystal guardian with shard attacks |
| Ice Leviathan | 3 — Arctic Depths | Serpent guardian with charging attacks |
| Ruin Colossus | 4 — Sunken Ruins | Warden with radial attacks and minions |
| Abyss Emperor | 5 — Abyssal Reach | Sovereign with teleporting barrages |
| Hadal Sovereign | 6 — Hadal Depths | Serpent with deep-pressure dash attacks |
| Frost Jötunn | 7 — Nordic Realms | Crystal giant with spreading ice shards |

## Collectibles and power-ups

| Item | Effect |
|---|---|
| Sea Berry | Enlarges the player and absorbs one hit |
| Golden Krill | Enlarges the player, boosts jump and absorbs one hit |
| Bubble Shell | Provides a protective hit |
| Bonus Life | Adds one life |
| Checkpoint | Sets the player's recovery point |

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

The tests live in the repository-level `tests/` directory. The build produces `src/dist/orca-adventure.html`, and CI uploads the build as an artifact. Browser playtesting is a separate acceptance requirement; passing automated tests alone does not establish visual or gameplay acceptance.

## Repository guide

- `src/` — integrated game runtime and production source
- `tests/` — automated tests for the integrated project
- `demo/` — browser entry points and demos
- `docs/` — current public module and API documentation
- `architecture/` — shared contracts and integration status
- `agents/` — original specialist work briefs, retained as historical planning material
- `project/` — project-wide rules and acceptance checklist

The `src/AGENT_*_HANDOFF.md` files are historical specialist handoffs, not authoritative current status. Use `architecture/INTEGRATION_STATUS.md`, the source code and the latest CI run for current integration state. Keep documentation aligned with implementation and tests.


## Secret bonus campaign — The Seven Echoes

Collect **all 21 campaign badges** to unlock the hidden seven-stage bonus campaign. The Seven Echoes are separate from the main campaign records and do not award duplicate campaign badges. Each stage remixes its realm's guardian arena and pits the player against an empowered alternate form:

1. **Coral Warden — Crown of Tides:** sweeping tidal fan volleys.
2. **Ruin Colossus — Echo Titan:** dense rune-shot barrages.
3. **Abyss Emperor — Void Crown:** a wide void pulse ring.
4. **Kelp Guardian — Thorn Sovereign:** thorn rings and razorfin support.
5. **Ice Leviathan — Whiteout:** a broad, faster ice storm.
6. **Hadal Sovereign — Pressure King:** an expanded high-speed pressure wave.
7. **Frost Jötunn — Ragnarök:** a heavy multi-shot frost volley.

Bonus unlock and completion progress are stored separately from the 21 campaign level records in portable saves. Cleared echoes can be replayed.


## Secret bonus campaign — The Seven Echoes

Collect **all 21 campaign badges** to unlock the hidden seven-stage bonus campaign. These stages are separate from the main campaign records and do not award duplicate campaign badges. Each stage remixes its realm's guardian arena and pits the player against an empowered alternate form:

1. **Coral Warden — Crown of Tides:** sweeping tidal fan volleys.
2. **Ruin Colossus — Echo Titan:** dense rune-shot barrages.
3. **Abyss Emperor — Void Crown:** a wide void pulse ring.
4. **Kelp Guardian — Thorn Sovereign:** thorn rings and razorfin support.
5. **Ice Leviathan — Whiteout:** a broad, faster ice storm.
6. **Hadal Sovereign — Pressure King:** an expanded high-speed pressure wave.
7. **Frost Jötunn — Ragnarök:** a heavy multi-shot frost volley.

The bonus atlas tracks cleared echoes separately. Unlock and completion progress are included in portable saves; each cleared echo can be replayed.
