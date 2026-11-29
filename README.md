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

Regular enemies have distinct silhouettes and behaviors:

| Enemy | Visual design | Behavior |
|---|---|---|
| Walker | Purple armored body, eyes and orange feet | Patrols platforms and turns at boundaries |
| Flyer | Pink diamond body with wings and eyes | Flies on a hovering patrol |
| Shooter | Green armored body with a raised cannon | Patrols and fires projectiles when the player is in range |

All regular enemies are dangerous on contact. A successful downward stomp defeats them.

Each world has its own guardian encounter:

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
