# Echo guardians (bonus bosses)

The seven Echo guardians used to be their campaign boss with more health, faster attacks and a bigger fan of shots. Each one now owns a **fight rule** that changes what the player has to do, and the rule is explained on screen by a caption above the boss. The rules live in `src/enemies/bonusBosses.js`; campaign bosses and the Convergence are untouched.

All Echo levels already gate boss damage behind the sonar weak-point window. That still applies: a shot only hurts when the window is open **and** the guardian's own rule lets it through.

| # | Guardian | Rule | What the player does | Telegraph | Phase 2 (half health) |
|---|---|---|---|---|---|
| 1 | Coral Warden: Crown of Tides | `tide-cycle` | **FLOOD** (5.5 s): shell sealed, a tidal wall with one gap sweeps in from alternating sides, swim through the gap. **EBB** (6 s): shell open, 1.5x damage, only slow lobs. | Cyan ring while sealed, wall visible as it travels | Two chorus pearls appear each ebb; popping one extends the ebb 1.5 s |
| 2 | Ruin Colossus: Echo Titan | `echo-recall` | It records your path. After a guard period it marks 3 of your **old** positions, then fires a cross burst there and an aimed shot at each. Keep moving. It is only vulnerable while **ringing** (2.6 s), standing still. | Ghost rings with a filling countdown arc | Five marks, reaching back 5 s |
| 3 | Abyss Emperor: Void Crown | `void-veil` | A hunter. Nearly invisible and teleporting, it fires void rings from the dark. **Sonar reveals it and stuns it** (no attacks, no moves) for the window. It relocates the moment the window ends. | The veil trembles with a contracting ring just before each pulse | A **void echo** decoy fires too; sonar exposes it |
| 4 | Kelp Guardian: Thorn Sovereign | `thorn-regrowth` | Seedpods take root and shield it. Unsevered pods **bloom** after 7 s into a thorn ring and heal the boss 3%. Sever all pods to expose it for about 4.5 s. | Growth arc around each pod | 4 pods, bloom in 5.5 s, pods fire aimed thorns |
| 5 | Ice Leviathan: Whiteout | `mirror-ward` | A rotating **mirror ward** reflects shots back at you. Hit the flank for 1.25x damage. | Bright arc showing the ward | The ward turns to follow you (limited to about 1.1 rad/s), so you have to circle faster than it turns |
| 6 | Hadal Sovereign: Pressure King | `pressure-wake` | It telegraphs, dashes across and drops **mines**, then they detonate in order as vertical **pressure columns**. Read the gaps (wider than the orca). It is **exhausted** (1.4x damage) for 2.8 s afterwards. | Dashed vertical lines under every mine | Detonations run in from both ends toward the middle |
| 7 | Frost Jötunn: Ragnarok | `rune-sequence` | Three runes light in a sequence. **Shoot them in that order** to expose the heart for 4.5 s (2x damage). A mistake or timeout fires a ring and restarts the seal. | Runes light one by one, progress counter | Four-rune sequence, shorter input window |

## What changed in code
- `bonusBosses.js` (new): the seven rules. Each rule has `init`, `update`, `hit` and `render`, all state is plain JSON in `boss.bonus`.
- `bosses.js`: the seven definitions get a `bonusRule` and lower health, and `createBoss` creates the rule state. `runBossPattern` hands bonus bosses to their rule.
- `index.js`: player shots go through `resolveBonusHit`, the patrol pauses when a rule says `hold`, the rule overlay is drawn before the health bar, the Void Crown's veil sets the boss alpha, and `boss.bonus` is saved, validated and restored (old saves without it get a fresh state).

## Tuning notes (not yet playtested)
Health is now 40, 48, 46, 56, 64, 70 and 80 on Easy (Hard stays exactly double). They were 68 to 128 because those fights relied on damage uptime. With rule gating, the real uptime is roughly 30 to 50%, so these numbers are a starting point. Useful knobs, all at the top of each rule:
- Flood/ebb lengths, wave spacing and gap size (Tides)
- `ages` and ring time (Titan)
- Teleport and pulse intervals (Void Crown)
- Pod count, bloom time and heal amount (Thorn Sovereign)
- Ward turn rate (Whiteout)
- Dash speed, mine spacing and detonation delay (Pressure King)
- Sequence length and input time (Ragnarok)

## Adding a rule
Add an entry to `RULES` with `modes`, `init(arena)`, `update(boss, dt, api)`, `hit(boss, proj, api)` returning `{ damage, reflected? }`, and optional `render(g, boss, state)`. Give a boss definition `bonusRule: '<name>'` and the validator, save and render paths pick it up.

## Follow-up ideas
- Let each Convergence phase borrow one rule from its Echo, so the finale cycles through the seven fights instead of only shooting their patterns.
- Echo-specific boss sprites using the boss template.
