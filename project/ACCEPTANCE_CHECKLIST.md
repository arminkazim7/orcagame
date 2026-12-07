# Final Acceptance Checklist

Use this checklist against the integrated game in `src/`. Keep browser-only items unchecked until they have been exercised in a real browser. Automated test success alone does not establish release acceptance.

## Campaign structure
- [ ] Exactly 21 regular campaign levels across seven worlds (three levels per world)
- [ ] Seven distinct campaign guardians, one per world
- [ ] Every regular level has one unique, reachable campaign badge
- [ ] Every regular course uses the intended five-section, 24,000-world-unit layout
- [ ] Expedition Atlas shows all 21 levels, world boundaries, unlock states and guardian locations
- [ ] Level completion unlocks the next regular level without duplicating completion rewards
- [ ] All seven worlds are visually distinct and authored as intended
- [ ] Seven guardian-echo stages unlock only after all 21 campaign badges are collected
- [ ] Echo stages are replayable and do not award duplicate campaign badges
- [ ] The Convergence unlocks only after all seven echo stages are completed
- [ ] The Primordial Convergence has a complete multi-phase finale and records final completion

## Difficulty and progression
- [ ] Easy and Hard modes work throughout regular and bonus encounters
- [ ] Hard mode applies the intended enemy difficulty/count changes
- [ ] Hard guardian health and attack tuning match the documented design
- [ ] Hard completion awards permanent Gold for that level
- [ ] Easy completion never removes an earned Gold result
- [ ] Difficulty changes are limited to setup and the permitted completion/recovery screens
- [ ] Boss unlocks and defeated-boss records remain consistent with level completion
- [ ] Orcalord unlock follows the configured all-Hard campaign requirement

## Movement, collision and controls
- [ ] Keyboard movement, jump, drop-through and shooting work
- [ ] Touch controls support simultaneous inputs and release safely on cancellation/blur
- [ ] Solid platforms block traversal; one-way platforms allow upward passage and downward landing
- [ ] Down+Jump drops through one-way platforms without dropping through solid terrain
- [ ] Long frames are sub-stepped without tunnelling through platforms or hazards
- [ ] Falling through a world gap costs a life and respawns safely
- [ ] Pause, visibility changes and focus loss cannot leave controls stuck
- [ ] All three playable characters move and animate correctly

## Puzzle mechanics
- [ ] Gravity anchors clearly show dormant, attract and repel states without relying on colour alone
- [ ] Levels 19–21 teach and use gated player gravity fields with bounded acceleration and safe solo traversal
- [ ] Level 20's separate attract/repel anchors route each magnetic root weight into only its linked cradle
- [ ] Level 21's gravity anchor seats the final root weight before the sanctum wheel can be aligned
- [ ] Gravity-driven objects stop at solid platforms and land on one-way platforms; they remain within authored bounds
- [ ] Overlapping player and object fields remain bounded and deterministic
- [ ] Gravity fields work independently for both co-op players and recover cleanly after respawn, level transition and save/load
- [ ] All seven Echo Trials and The Convergence retain their intended polarity/object-routing challenges
- [ ] Gravity does not bypass the Frost Jötunn's recovery-gated guardian station or affect unrelated enemies/scenery

## Combat and encounters
- [ ] All 15 regular enemy types spawn, move and attack as authored
- [ ] Enemy contact damages the player; stomp/shoot defeat rules work
- [ ] All seven campaign guardians have distinct, readable attack patterns
- [ ] All seven empowered echoes use their intended enhanced patterns
- [ ] The Primordial Convergence cycles through its intended multi-phase attack patterns
- [ ] Boss health, damage feedback, defeat events and victory transitions work
- [ ] Enemy, boss and player collision remain correct across all 21 regular levels and bonus/final stages

## Collectibles, lives and checkpoints
- [ ] Sea Berry, Golden Krill, Bubble Shell and Double Shot apply their intended effects
- [ ] Double Shot fires two normal-damage projectiles with a slight vertical spread for Orca, Raccoon and Octopus
- [ ] Double Shot collectible appears in the campaign and its active state is shown while shooting
- [ ] Sea Berry and Golden Krill are mutually exclusive size/jump upgrades; collecting either replaces the other
- [ ] Bubble Shell protection can coexist with either size upgrade or Double Shot, regardless of pickup order
- [ ] Consuming one protection hit removes only the shield and preserves any active size/jump upgrade or Double Shot effect
- [ ] Collecting any power-up refreshes protection to one hit; explicit clear/recovery removes all effects
- [ ] Power-up state persists across level transitions and clears on all-lives-lost recovery
- [ ] Bonus Life grants exactly one life and cannot be collected twice
- [ ] Every crossed 10,000-point threshold grants exactly one extra life
- [ ] Score milestones cannot be awarded twice after save/load
- [ ] Every checkpoint is reachable and restores the correct position
- [ ] Recovery restores three lives, preserves score/progression and returns the player to a safe floor

## UI, profile and audio
- [ ] Orca Voice: whistle, low pulse and contact call each produce distinct audible calls and shape-coded visual rings
- [ ] Low pulse briefly nudges nearby flyer, clownfish, angelfish and lanternfish without damage; larger enemies and bosses remain unaffected
- [ ] Whistle activates only in-range, prerequisite-satisfied resonant devices and temporarily attracts the authored glowfish school before it resumes its route
- [ ] Contact call rallies nearby companions and produces one partner response in co-op without recursively echoing
- [ ] Harmony gates open only when two distinct players make the two authored different calls inside the configured timing window
- [ ] Harmony gates use the authored solo fallback when only one player is active
- [ ] All three calls work on the separate Player 1 / Player 2 keyboard mappings and touch controls
- [ ] Sound Radar pans each revealed sonar target toward its world-space direction in stereo; verify left, centre and right targets in Levels 7–9
- [ ] Off-screen ECHO indicators point toward revealed hidden devices, remain inside the safe viewport and disappear when the target is visible or Sound Radar is disabled
- [ ] Sonar captions announce direction and relative distance in the live region; captions work with Sound Radar off and sound effects muted
- [ ] Disabling captions does not disable positional audio; disabling Sound Radar does not disable captions
- [ ] Co-op sonar from either player uses that player's scan origin for audio and caption direction
- [ ] Sound Radar remains understandable with colour-independent markers and in a captions-only configuration

- [ ] Setup validates and applies player name, colour, character and difficulty
- [ ] HUD shows the correct world, level, mode, lives, score, next-life progress and boss health
- [ ] Profile shows all 21 badges and pauses/resumes gameplay safely
- [ ] Expedition Atlas, pause, recovery, victory, bonus and final-stage screens navigate correctly
- [ ] Mobile layout and touch controls are usable at supported viewport sizes
- [ ] Gameplay, seven guardian themes, seven echo remixes and Convergence music select correctly
- [ ] Music/effect toggles and browser user-gesture audio activation work
- [ ] Victory animations match the selected character and encounter

## Save/load, build and release
- [ ] Portable save uses the current schema version and preserves profile, progression, score, lives, power-ups, checkpoints and active-world state
- [ ] Valid saves round-trip without changing gameplay state unexpectedly
- [ ] Invalid, oversized, malformed and unsupported-version saves are rejected without partial mutation
- [ ] Save download and file-picker load work in a real browser
- [ ] `npm test`, `npm run check` and `npm run build` pass from `src/`
- [ ] GitHub Actions passes for the exact release commit and publishes the standalone HTML artifact
- [ ] Standalone HTML launches and plays without runtime network dependencies
- [ ] No critical JavaScript errors or unhandled promise rejections occur during a complete playthrough
- [ ] Browser acceptance has been recorded for all worlds, guardians, echoes, finale, input modes, audio, save/load and responsive layout
