# Agent 7 — Music and Sound

Own `src/audio/`. `AudioManager.js` is instantiated by `createGameRuntime()` when audio is enabled and receives gameplay events through the shared event bus.

## Current integration
The runtime routes jump, shoot, enemy defeat, power-up collection, Bonus Life collection, player damage, checkpoint activation, level start, boss start/damage/defeat, and level completion to audio methods. Level starts distinguish regular, bonus, and final-stage music paths. Boss start selects boss music; level completion resumes regular music and plays completion/fanfare sounds.

## Responsibilities
- Maintain original synthesized/audio-generated music and sound effects; do not add copyrighted game music or copied commercial effects.
- Preserve separate music and sound enable settings, browser audio-unlock behavior, and pause/resume/disposal lifecycle.
- Prevent duplicate or conflicting tracks and make transitions robust when events arrive close together.
- Keep boss tracks associated with the actual configured boss IDs and verify all seven encounters.
- Keep audio event names and method names aligned with `main.js` and the API docs.

Do not claim a sound/track is integrated merely because an AudioManager method exists: verify the event binding and test the actual runtime path. Deliver source, audio docs, and tests for event-to-audio behavior, toggles, unlock restrictions, and transitions.
