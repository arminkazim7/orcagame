# AGENTS.md — `orca_game.bonus` (Echo 1–7 and The Convergence)

Port of the archived JavaScript Echo-guardian rules and bonus levels. For direct source comparison, consult tag `javascript-final` (`src/enemies/bonusBosses.js` and `src/worlds/`); use `docs/PARITY_AND_ACCEPTANCE.md` and `docs/level-design/` for consolidated Pygame-facing requirements. Port-wide rules: repository `AGENTS.md`.

# Package overview

This internal `orca_game.bonus` subpackage contains the Python translation of the seven Echo bonus levels and the final Convergence arena.

## Contents

- `create_bonus_level(1..7)`: builds each authored Echo course from its corresponding campaign boss dive, preserving the bonus puzzle, altered hazards/platforms, pickups, backdrop, and Echo guardian ID.
- `create_final_level()`: builds the endgame Convergence course, puzzle, arena and Primordial Convergence encounter.
- `create_boss(...)`, `update_boss(...)`, `damage_boss(...)`: run the seven distinct Echo guardian rules and the seven-motif Convergence attack cycle.
- `bonus_hud(...)` and `validate_bonus_state(...)`: provide encounter captions and bounded JSON-compatible encounter-state validation.

The seven Echo rules are tide-cycle, echo-recall, void-veil, thorn-regrowth, mirror-ward, pressure-wake and rune-sequence. Boss state is kept in plain dictionaries so callers can serialize it.

## Quick start

```python
from orca_game.bonus import create_bonus_level, create_final_level, create_boss, BossApi, update_boss

echo = create_bonus_level(1)
arena = echo["boss"]["arena"]
boss = create_boss(echo["boss"]["id"], arena)
api = BossApi(
    fire_projectile=lambda x, y, vx, vy, options: None,
    player_bounds={"x": 360, "y": 400, "w": 24, "h": 24},
    arena=arena,
)
update_boss(boss, 1 / 60, api)

final = create_final_level()
convergence = create_boss(final["boss"]["id"], final["boss"]["arena"])
```

## Validation

From the repository root:

```bash
python -m pip install pytest
python -m compileall -q orca_game/bonus tests/test_bonus.py
python -m pytest -q tests/test_bonus.py
```

The automated suite checks all seven Echo level records, required-device references, boss-rule updates and phase behavior, difficulty scaling, and the final Convergence puzzle/guardian. It does not claim visual or gameplay acceptance in the Pygame app.


## Additional verified Echo runtime requirements (2027-01-01)

- Seven Echo stages and Convergence remain a separate bonus grouping; never assign regular campaign identity or campaign badge/progression side effects.
- Each Echo guardian retains its distinct rule engine, phase/window state, attack cadence and HUD caption. Convergence is a distinct finale identity combining the seven signature motifs.
- Bonus builders return fresh mutable level data; shared authored templates must not be mutated by construction or a prior run.
- Encounter state used for resume/import is JSON-compatible and validated against registered guardian/stage identity before restoration. Invalid phase cursors, timing ranges or cross-guardian state fail closed before live mutation.
- Runtime adapters preserve projectile ownership, collision routing to either diver, stage-specific puzzle requirements and deterministic update order. Echo sprite identity remains distinct from base combat-mechanics identity.
- Focused tests do not establish full browser playthrough, animation quality, visual parity or manual co-op acceptance; record these separately.


## Feature-level Echo and Convergence contracts

The module rows above identify ownership. The feature requirements below define the mechanics that bonus source generation must preserve. These are **implemented-unverified baseline contracts** derived from the current rule implementations and authored bonus data. They do not prove each mechanic has exhaustive assertion coverage or manual play acceptance. New bonus behavior requires a new approved OG-BONUS requirement before implementation.

### Stage builders and shared bonus data

**OG-BONUS-001 — Echo stage construction** *(implemented-unverified)*  
create_bonus_level(index) accepts only a real integer 1–7 (boolean is not an integer input) and builds Echo stage index from campaign level index × 3. It returns fresh mutable level data with stable identity bonus-NN, bonus=True, bonusIndex=index, the matching Echo guardian ID, stage-specific puzzle, backdrop, altered hazards/platforms, copied enemy-spawn points, and newly namespaced collectible IDs. Badge collectibles are removed. Breath and pressure zones are absent in Echo builds. Shared authored campaign and bonus templates must remain unchanged after any number or order of build calls. The returned world record, world palette, backdrop record, backdrop palette, and backdrop theme are detached mutable copies; edits to a generated stage cannot affect another stage or later build.

**OG-BONUS-002 — Echo stage variation contract** *(implemented-unverified)*  
The builder preserves the selected source level's authored geometry and required puzzle identity while applying only the documented Echo transformations: every other hazard is shifted by the builder's fixed eastward offset, one-way platform heights receive their alternating offset with the lower bound applied, and stage backdrop/theme/palette come from the matching BONUS_BACKDROPS record. Do not copy transformations to solid platforms or mutate source campaign records. Collectible IDs are prefixed to avoid collisions between campaign, Echo and finale records.

**OG-BONUS-003 — Convergence construction and identity** *(implemented-unverified)*  
create_final_level() derives a fresh finale arena from Echo stage 7 but assigns stable ID final-convergence, finalStage=True, bonus=False, final authored puzzle, distinct Primordial Convergence guardian ID/world identity and dedicated palette/theme/backdrop. It preserves non-badge Echo collectibles under finale-prefixed IDs and applies its own hazard offsets. Convergence is unlocked by the seven Echo defeats through the owning progression layer; construction alone must not award unlocks or progression.

**OG-BONUS-004 — Static data immutability and identity** *(implemented-unverified)*  
data.py is the canonical static record source for seven Echo boss IDs/definitions, seven backdrops, Echo puzzle/device requirements, source campaign level records, themes and finale puzzle. Preserve stable IDs, JS-compatible field spelling where intentionally retained for parity, authored values, required-device references and palette/theme associations. The builder must deep-copy world and backdrop records, including nested palette/theme values, before returning mutable stage data; no builder or runtime may modify module-level templates.

Acceptance targets: tests/test_bonus.py, tests/test_bonus_runtime.py, tests/test_puzzle_data_parity.py, tests/test_import_all_levels_playable.py.

### Authored Echo puzzle data requirements

The following per-stage records are normative. Device IDs, types, initial JSON state types, coordinates, labels, prerequisite values, object dimensions/stops/bounds, light-network geometry, magnetic/current field parameters, phase records and boss-weakness labels/windows in data.py are authored requirements, not free implementation choices. Any intentional change must update this document, the pinned source parity fixture and the parity tests together.

**OG-BONUS-005 — Echo 1: Tidal Chorus**
- Stable stage identity: echo-tidal-chorus; guardian coral-warden-ascendant; sequence echo-pearl-a → echo-pearl-b → echo-pearl-c; sonar range 820; boss weakness window 1,800 ms.
- Devices: activate pearls A/B/C; rotate tidal-vane and coral-crown-mirror; externally charged receiver coral-echo-prism; polarity tidal-gravity-anchor; movable tidal-gravity-pearl; linked plate tidal-gravity-cradle.
- Required states: pearls A/B/C=true; vane=1; crown mirror=2; echo prism=true; gravity anchor=1; pearl stop=1; cradle=true. The pearl's plate is derived from its stop state. Preserve the lantern→mirror→receiver light path, the gated current, and magnetic field binding.

**OG-BONUS-006 — Echo 2: Foundry**
- Stable stage identity: echo-colossus-foundry; guardian ruin-colossus-echo; boss weakness window 1,700 ms.
- Devices: movable west/east weights; linked west/east cradle plates; resonance-switch toggle; foundry-gravity-anchor polarity; colossus-drum activate; foundry-seal-mirror rotate; externally charged foundry-seal-prism receiver.
- Required states: west weight=1 and west cradle=true; resonance switch=true; east weight=1 and east cradle=true; colossus drum=true; seal mirror=2; seal prism=true; gravity anchor=2. East valve/weight prerequisites must remain ordered and the two independent weight/plate gates must both be satisfied.

**OG-BONUS-007 — Echo 3: Void Hunt**
- Stable stage identity: echo-void-hunt; guardian abyss-emperor-void; sequence void-signature-a → void-signature-b → void-signature-c; sonar range 920; void-tide phase period 3,600 ms, active 1,450 ms, offset 0; boss weakness window 1,500 ms.
- Devices: hidden activate signatures A/B/C; activate void-heart-anchor; polarity void-gravity-anchor; movable void-orbit-shard; linked void-orbit-cradle plate. Signature B requires A; C requires B; orbit shard requires the heart anchor.
- Required states: all three signatures=true; heart anchor=true; gravity anchor=1; orbit shard=1; orbit cradle=true. Boss vulnerability requires the active void-tide phase and heart anchor together.

**OG-BONUS-008 — Echo 4: Thorn Circuit**
- Stable stage identity: echo-thorn-circuit; guardian kelp-guardian-thorn; sequence thorn-bloom-a → thorn-bloom-b → thorn-bloom-c; boss weakness window 1,900 ms.
- Devices: activate blooms A/B/C; rotate thornheart-fan; movable thornheart-seed; linked thornheart-cradle plate; polarity thornheart-gravity-anchor; activate thornheart-seal.
- Required states: blooms A/B/C=true; fan=2; seed stop=1; cradle=true; gravity anchor=2; seal=true. Seed movement requires the fan's authored state; seal requires the cradle. Preserve thornheart field and gated current.

**OG-BONUS-009 — Echo 5: Whiteout Prisms**
- Stable stage identity: echo-whiteout-prisms; guardian ice-leviathan-whiteout; sonar range 900; boss weakness window 1,600 ms.
- Devices: rotate mirrors A/B/C; externally charged receiver prisms A/B/C; hidden activate hidden-whiteout-shard; polarity whiteout-gravity-anchor; movable whiteout-ice-relic; linked whiteout-ice-cradle plate.
- Required states: mirror A=1 and prism A=true; mirror B=3 and prism B=true; hidden shard=true; mirror C=2 and prism C=true; gravity anchor=2; relic stop=1; cradle=true. Prism charging requires each complete authored light route; hidden shard/relic dependencies remain enforced.

**OG-BONUS-010 — Echo 6: Pressure Cycle**
- Stable stage identity: echo-pressure-cycle; guardian hadal-sovereign-pressure; deep-pressure-pulse period 3,600 ms, active 1,400 ms, offset 0; boss weakness window 1,450 ms.
- Devices: toggle west/east pressure valves; polarity pressure-gravity-anchor; movable deep-pressure-core; linked deep-pressure-cradle plate; rotate pressure-relief-wheel; activate deep-pressure-seal.
- Required states: both valves=true; core stop=1; cradle=true; gravity anchor=2; relief wheel=1; seal=true. East valve requires west valve; core/cradle and seal retain their authored dependencies. Puzzle phase drives the pressure corridor only; the guardian's own exhaustion window controls boss vulnerability.

**OG-BONUS-011 — Echo 7: Ragnarok Seal**
- Stable stage identity: echo-ragnarok-seal; guardian frost-jotunn-ragnarok; sequence echo-rune-a → echo-rune-b → echo-rune-c; sonar range 900; boss weakness window 1,250 ms.
- Devices: activate runes A/B/C; toggle echo-root-valve; polarity echo-gravity-anchor; movable echo-root-anchor; linked echo-root-cradle plate; rotate ragnarok-echo-mirror; externally charged ragnarok-echo-prism; hidden activate hidden-aurora-seal.
- Required states: runes A/B/C=true; root valve=true; root anchor stop=1; root cradle=true; gravity anchor=1; mirror=2; prism=true; aurora seal=true. Preserve root-valve/cradle prerequisites and the prism light path.

**OG-BONUS-012 — Convergence: Seven Realm Fragments**
- Stable finale identity: final-convergence-heart; guardian primordial-convergence; sequence convergence-shard-a → convergence-shard-b → convergence-shard-c → convergence-shard-d; boss weakness metadata label Primordial convergence heart, 1,100 ms.
- Devices: activate four shards; rotate west/east mirrors; externally charged west/east receiver prisms; activate convergence-heart; polarity convergence-gravity-anchor; movable convergence-gravity-shard; linked convergence-gravity-cradle plate.
- Required states: all four shards=true; west mirror=1 and prism=true; east mirror=2 and prism=true; convergence heart=true; gravity anchor=1; gravity shard stop=1; cradle=true. Preserve the ordered shard prerequisites, both light routes, heart dependency and balanced gravity-shard cradle.
### Echo guardian rules — orca_game/bonus/bosses.py

**OG-BONUS-101 — Shared guardian API and lifecycle** *(implemented-unverified)*  
Each rule is registered by a stable rule ID and defines its allowed modes, initial state, update function, hit-resolution function and HUD caption function. create_boss accepts only registered Echo guardian IDs or primordial-convergence, explicit arena data and difficulty easy, hard or explorer; unknown IDs/difficulties fail clearly. Hard health is exactly twice easy health; easy/explorer use the base authored health. Each boss owns an isolated JSON-compatible bonus state. Update order is hit-flash/defeat timer, bounded patrol or active dash, rule update, then player-projectile collision/hit resolution. A defeated boss only advances its defeat animation and cannot execute another attack cycle.

**OG-BONUS-102 — Crown of Tides / tide-cycle** *(implemented-unverified)*  
State modes are flood and ebb. Flood begins with a 5.5-second timer and alternates a horizontal wall of projectiles from opposing arena sides. Rows are spaced 34 px apart, travel at 260 px/s, and leave a 120 px-wide safe gap centred on a deterministic RNG-selected vertical coordinate; waves repeat every 1.9 seconds in phase one and 1.5 seconds in phase two. Flood transitions to a 6-second ebb interval where two aimed, gravity-700 lob projectiles fire every 1.8 seconds (first lob after 0.7 seconds). Player shots deal no boss damage during flood and 1.5× their declared damage during ebb. In phase two, ebb creates two one-hit pearl targets; each pearl hit extends the ebb timer by 1.5 seconds, and depleted targets are removed. The HUD communicates flood-gap avoidance and the exposed ebb strike window. The rule must use the injected deterministic RNG rather than global random when supplied.

**OG-BONUS-103 — Echo Titan / echo-recall** *(implemented-unverified)*  
Record the targeted player's recent centre positions at 0.2-second intervals, retaining at most 40 samples. Initial guard lasts 1.8 seconds; later guard intervals last 1.9 seconds in phase one and 1.4 seconds in phase two. Guard samples positions from historical ages 1.6/2.4/3.2 seconds (phase one) or 1.4/2.2/3.0/4.2/5.0 seconds (phase two). Recall telegraphs each marker after a 0.75-second lead plus 0.28 seconds per marker, then emits four cardinal projectiles at 170 px/s and an aimed shot at 330 px/s from each marker. After all markers fire and a 0.6-second settle interval, ring opens for 2.6 seconds. Player shots damage only during ring. Phase two uses the longer five-position recall; phase one uses three. HUD captions distinguish barrier, recall and ringing strike windows. History and marker state are bounded and validated before save/restore.

**OG-BONUS-104 — Void Crown / void-veil** *(implemented-unverified)*  
The boss is hidden while api.window_open is false and revealed while it is exactly true. Hidden alpha is 0.07 and revealed alpha is 1.0; fade rates are 1.6/s while hiding and 7/s while revealing. Damage is accepted only during the revealed window. While hidden, the guardian teleports within arena bounds every 3.2 seconds (2.2 seconds in phase two) and emits 12-shot radial rings after the initial 2.5-second delay, then every 3.2 seconds (2.2 seconds in phase two) at 0.82× the authored projectile speed. Phase two also creates a reflected-position decoy that emits its own ring at 0.26× the normal ring speed. The vulnerability window clears the decoy and suspends hidden attacks. Opening a vulnerability window clears the decoy and pauses hidden attacks; closing a previously open window triggers a reposition. Keep visual alpha, mode, damage window and movement synchronized.

**OG-BONUS-105 — Thorn Sovereign / thorn-regrowth** *(implemented-unverified)*  
Seedpods are shield targets with 2 hit points, bounded age and phase-specific firing timers. When no pods remain, the boss waits for its 1.5-second initial/4.5-second repeat cooldown, then creates three pods in phase one or four in phase two. While any pod remains, the boss is guarded and player shots cannot damage it; all pods must be severed to expose it. A pod that survives 7 seconds (5.5 seconds in phase two) emits an eight-shot radial attack at 230 px/s and restores 3% of boss maximum health, then is removed. In phase two, each living pod also fires an aimed shot every 2.4 seconds. The boss emits its own ten-shot radial attack at the authored interval ×1.4 (×0.65 in phase two). Pod state and count drive the HUD. Pod targets, timers and shot consumption must remain bounded and deterministic.

**OG-BONUS-106 — Whiteout / mirror-ward** *(implemented-unverified)*  
The guardian maintains a rotating mirror-ward angle. In phase one it advances through quarter-turn orientations every 2.6 seconds, turning at 3 rad/s; in phase two it tracks the player's direction at 1.1 rad/s. A seven-shot aimed fan fires at the authored attack interval (×0.65 in phase two) with 0.12-rad spacing. Incoming player shots whose approach direction is within 60 degrees (π/3) of the ward are reflected: the original shot is consumed, the boss takes no damage and a reflected hostile shot is emitted toward the player at 320 px/s. Shots outside the protected arc damage the boss at 1.25×. The HUD identifies the flank as the attack direction; reflection flash lasts 0.25 seconds.

**OG-BONUS-107 — Pressure King / pressure-wake** *(implemented-unverified)*  
Cycle through cruise, telegraph, dash, wake and spent. Cruise starts with a 2.4-second interval and fires aimed bolts (first after 1.2 seconds, then every 1.5 seconds). Telegraph lasts 0.7 seconds and commits a dash toward the far arena wall at speed 520; dash movement is bounded to the arena and drops at most 20 mines at 0.2-second spacing. After dash, mine detonation begins after 0.4 seconds and proceeds in a bounded vertical column sequence with 0.14-second spacing; each mine emits an up/down projectile pair at 260 px/s. Phase one detonates in placement order; phase two alternates the two ends of the mine list. The spent/exhausted interval lasts 2.8 seconds and is the only damage window; it applies a 1.4× multiplier. After spent, cruise resumes for 2.2 seconds in phase one or 1.6 seconds in phase two. HUD captions distinguish armor, wake columns and exhaustion. Dash/mine/detonation cursors are bounded and resume validation must reject impossible indexes or modes.

**OG-BONUS-108 — Ragnarok Jötunn / rune-sequence** *(implemented-unverified)*  
The rule authors three spatial rune targets and generates a deterministic sequence through the injected RNG. Phase one uses a three-rune sequence; phase two uses four and must not repeat adjacent rune IDs. The guardian displays each rune in the generated sequence for 0.8 seconds, then accepts input for 8 seconds in phase one or 7 seconds in phase two. Phase one shuffles all three rune IDs without replacement; phase two creates a four-entry sequence with no adjacent repeated ID. Correct shots advance the cursor and are consumed without directly damaging the rune target; an incorrect shot or timeout enters a 1.4-second broken/sealed interval and restarts the sequence. Correct completion opens a 4.5-second vulnerability window; player shots deal 2× damage only in that open state. Outside the open state, the guardian fires a seven-shot aimed fan on attackInterval ×1.3 (×0.65 in phase two ×1.3). The HUD reports show/input/progress/open/failed states without revealing the next sequence prematurely.

**OG-BONUS-109 — Primordial Convergence / convergence-cycle** *(implemented-unverified)*  
The finale uses its own convergence-cycle rule and stable guardian identity. It cycles deterministically through seven motifs: horizontal triple with gravity; aimed five-shot fan; short dash plus bolt; 10-projectile radial ring; reposition toward player x with an eight-shot radial ring; offset 14-shot radial ring; aimed five-shot fan plus slower eight-shot ring. The second phase multiplies cycle interval by 0.65 and projectile speed by 1.12. Convergence accepts normal player-shot damage without a special vulnerability multiplier. Its seven-motif cycle is separate from all seven Echo rule states.

**OG-BONUS-110 — Bonus state validation and deterministic execution** *(implemented-unverified)*  
Rule state is JSON-compatible and structurally bounded: nested values have a finite supported set of JSON types, list/dictionary sizes and nesting depth are limited, and each rule's mode must be present in its registered mode tuple. Rule-specific exact schemas and nested record keys are defined by OG-BONUS-116. Rule updates use the supplied RNG and player/projectile API so tests and replays can be deterministic. Invalid cross-rule state must be rejected before restore; no unknown fields, oversized target lists or invalid mode may be trusted to select a rule or create a projectile.

**OG-BONUS-116 — Guardian rule-state schema and public API validation** *(implemented-unverified)*  
- Each registered guardian rule has an exact top-level state-key schema and mandatory mode from its registered mode tuple. Unknown/missing keys and cross-rule fields are rejected. Nested target/history/marker/pod/mine/rune records use exact bounded key sets and typed finite numeric/boolean values; pressure cursors and rune sequences must be internally consistent. State depth and collection sizes remain bounded; booleans cannot satisfy numeric timer/cursor fields.
- `create_boss` and `create_bonus_state` accept only registered string IDs/rules, exact difficulty values and finite positive arena geometry. The arena must be wide enough for guardian patrol margins. Invalid data raises `ValueError` before an encounter is created.
- `update_boss` accepts a finite non-negative delta capped at 0.25 s and validates the Boss record, exact rule-state schema, dash phase/timer, API callback, finite positive player/arena bounds, callable-or-None RNG, exact boolean vulnerability window and bounded player-projectile records (≤512) before advancing state. Damage must be a finite positive number; invalid values raise `ValueError`.
- Boss health must remain within [0,max_health] and agree with the defeated flag. A defeat transition occurs once and the defeated guardian advances only its 1.4-second animation; no further rule attacks or player-hit resolution occur.

**OG-BONUS-111 — Projectile ownership and collision handoff** *(implemented-unverified)*  
BossApi projectile creation uses the explicit enemy owner tag, authored damage/color/gravity, bounded radius and TTL. Player projectiles are consumed at most once when they overlap a boss or a rule-owned target; rule hit handlers decide damage/reflection based on the current vulnerability mode. The game adapter is responsible for routing hostile projectiles against either diver and preserving owner identity in any supported snapshot. A reflected shot is a new hostile projectile; it must not be reinterpreted as a player projectile.

Acceptance targets: tests/test_bonus.py, tests/test_bonus_runtime.py, tests/test_resume_data.py, tests/test_rendering_parity.py. Existing broad loop tests establish that rules update and produce projectiles, but direct assertions for each timed/blocked/damage/reflection condition should be added before claiming complete behavioral verification.

### Echo runtime adapter — orca_game/bonus_runtime.py

**OG-BONUS-112 — Echo world, puzzle and encounter adapters** *(implemented-unverified)*  
create_echo_world(index) converts the authored builder output for Echo stages 1–7 or Convergence stage 8 into immutable typed CampaignLevel records without reusing regular campaign identity. EchoPuzzle(index) creates one independent interactive puzzle adapter from that stage's authored puzzle definition: device IDs/types/positions, bool or integer device states, declared prerequisites, ordered sequence, movable objects/stops/bounds/magnetic fields, light network/occluders/receiver charging, optional school runtime, phase-gated currents, hidden sonar signatures, required progress and guardian vulnerability. Interaction is centre-distance based within 94 px; blocked dependencies and out-of-range interaction return readable hints and do not advance state. External receivers must first be illuminated by the complete light route and then charged by a seedshot; illumination alone does not satisfy the requirement. Receiver, plate and current state is derived from the current device/object/phase state on update, not permanently latched. Level-specific boss vulnerability is controlled by the authored phase/anchor or guardian-owned rule as declared; Echo 3's Emperor requires both active phase and void-heart anchor, while Echo 6's Pressure King owns its own exhaustion window.

EchoEncounter(stage, arena, difficulty) constructs the matching registered guardian and gives it an encounter-local deterministic random stream and hostile projectile collection. Each update chooses the nearest active diver for aimed/history-based boss behavior, but hostile projectiles collide with either diver; actor-owned hit events identify the diver hit. Explorer difficulty emits no hostile projectiles and clears any existing collection. Player shots are passed to the rule engine and consumed at most once when the boss/rule target accepts a hit. Boss rules remain in bonus/bosses.py; the adapter owns Pygame entity conversion and collision routing only.

Echo resume DTO stores exact stage identity, boss identity/state/phase/timers/dash/bonus state, hostile in-flight projectile list and RNG state. Validation requires the same stage, guardian, difficulty-derived health and world identity; exact known keys/types; finite bounded numeric data; valid dash phase, phase number, projectile radius/TTL/damage/colour and a restorable PRNG state. At most 256 projectiles are accepted. Restore validates the entire DTO before mutating live boss/projectile/RNG state; invalid input raises ValueError without partial mutation. validate_stage_snapshot creates a fresh authored stage/arena and validates without mutating a live game.

Acceptance targets: tests/test_bonus_runtime.py (stage/world identity, all stage puzzles, current/light/object/sequence behavior, guardian selection, nearest-diver targeting, both-diver projectile collision, stage/difficulty-bound resume and invalid snapshot rejection), tests/test_resume_data.py and tests/test_rendering_parity.py.

**OG-BONUS-113 — Type-strict Echo puzzle state semantics** *(implemented-unverified; approved before implementation)*  
All EchoPuzzle state equality predicates compare both exact JSON state type and value. Boolean True/False must never satisfy integer 1/0, and integer values must not satisfy booleans. Apply this rule to required progress/completion, requiresDevices prerequisites, linked-object plate targets, magnetic-field activation gates and current-field device gates. Phase-active gates accept an actual boolean only. Missing device state is unmet, not equal to false or zero. A type mismatch is an unmet gate: do not activate the plate/field/current or award required progress. Any persisted Echo puzzle state must preserve its authored JSON type and be validated before restore; equality must not rely on Python's bool/int subtype behavior.

Acceptance targets: tests/test_bonus_runtime.py (bool/int mismatch for required progress, prerequisite, plate, magnetic/current and phase conditions), tests/test_puzzle.py, tests/test_custom_puzzle_state_semantics.py.


**OG-BONUS-114 — Echo adapter input, time-step and checkpoint integrity** *(implemented-unverified)*  
- Stage entry points accept exact integer stage IDs 1–8 only; booleans, floats and out-of-range values are rejected. Encounter construction requires exact difficulty `easy`, `hard` or `explorer` and a four-number finite arena with positive width/height.
- Puzzle and encounter updates reject booleans, negative and non-finite delta values, cap a valid step at 0.25 seconds, and validate world bounds, vulnerability-window boolean, player/shot record types and solid geometry before mutating simulation state. At most two diver records are accepted. Seedshot coordinates must be finite.
- Echo resume must bind to exact stage/guardian/world/health identity and reject impossible defeat/health, phase/health and timer combinations. Hostile projectile snapshots are capped at 256 and each projectile must have finite bounded position/velocity/gravity, radius in (0,64], TTL in (0,30], exact integer damage 0–99, exact alive=True and three exact integer RGB channels 0–255. Invalid snapshots fail before any live boss/projectile/RNG mutation.

### Editor and bonus requirements completion

The per-file module IDs identify the file that owns a contract. The feature IDs above authorize the actual externally observable behavior. Add further IDs whenever source inspection finds a feature not covered here. If an existing code path is not a requirement and should not be retained as a legacy behavior, document its removal instead of expanding the feature set implicitly.


## Per-file bonus requirements (traceability)

| Requirement ID | File | Requirement | Existing status note |
|---|---|---|---|
| OG-BONUS-MOD-001 | `orca_game/bonus/__init__.py` | Export the stable public API for Echo level builders, guardian rules and authored bonus data without runtime side effects. | Requirement added here; bonus API tests. |
| OG-BONUS-MOD-002 | `orca_game/bonus/bosses.py` | Implement seven Echo guardian rule engines and Convergence behavior with isolated JSON-able rule state, damage rules and HUD captions. | Requirement added here; bonus runtime tests. |
| OG-BONUS-MOD-003 | `orca_game/bonus/data.py` | Preserve authored Echo/Convergence level, backdrop, puzzle and guardian constants as source-compatible static data; do not mutate shared templates. | Requirement added here; bonus data parity tests. |
| OG-BONUS-MOD-004 | `orca_game/bonus/levels.py` | Build seven Echo levels and final Convergence arena from authored source data without leaking mutations between builds. | Requirement added here; bonus level tests. |
| OG-BONUS-MOD-005 | `orca_game/bonus/AGENTS.md` | Define contributor rules for Echo and Convergence source authority, guardian-state safety, authored bonus data, runtime/test boundaries, asset use and handoff evidence. | File/path identified; payload-level or runtime verification remains pending. |


## Requirements-first generation gate

Follow docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md and the core package guidance at orca_game/AGENTS.md. Bonus features require an approved OG-BONUS requirement in this file before implementation. The per-file IDs in this table allocate ownership but do not authorize additional guardian mechanics or progression effects.

For every new or changed Echo/Convergence feature, specify stage/guardian identity, puzzle preconditions, state transitions, attack/phase timing, projectile ownership/collision routing, difficulty behavior, co-op participation, HUD feedback, save/restore validation and tests. Preserve separate campaign/bonus progression and fresh mutable builders. A decorative or placeholder state must not be presented as an implemented mechanic.
