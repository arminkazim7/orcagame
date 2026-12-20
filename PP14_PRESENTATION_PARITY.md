# PP-14 — presentation regression guards

## Scope

PP-14 adds focused automated guards for two existing presentation risk areas:
the 21-item campaign Badge Collection and the 22-entry Expedition Journal.
It checks that displayed discovery/earned counts are derived from valid stable
IDs and that both screens render at common desktop and browser canvas sizes.

This package does not claim that visual acceptance has passed. Pixel-level
appearance, text legibility and accessibility still require desktop and browser
review.

## Acceptance

Run from the repository root:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_presentation_parity.py tests/test_badges_collection.py tests/test_journal.py
python -m compileall -q main.py orca_game tests
```

The GitHub-only editing environment cannot execute these commands.
