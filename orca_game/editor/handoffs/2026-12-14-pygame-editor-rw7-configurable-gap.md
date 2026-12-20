# Pygame Level Editor — RW-7 configurable platform-gap warning

- Date: 2026-12-14
- Branch: `feature/pygame-editor-rw7-configurable-gap-warning`
- Base: `main`
- Scope: the repository root only, plus this handoff.

## Changes

- `orca_game/custom_level.py`: `validate_level` accepts a keyword-only `platform_gap_seconds` setting. The default remains 1.68 seconds at the baseline movement speed; callers can tune the same-height platform-gap warning from 0.1 to 60 seconds without changing level files or runtime physics.
- Invalid settings (including booleans, non-finite values and out-of-range values) are reported as validation errors. Validation continues using the default threshold so the editor can still display the remaining issues.
- `tests/test_custom_level.py`: add strict/relaxed threshold coverage and invalid-setting coverage.
- `LEVEL_EDITOR.md` and `LEVEL_EDITOR_AGENT_BRIEF.md`: document the API and update RW-7 status.

## Verification

- Tests were not run in the source-editing environment.
- No passing result is claimed.
- GitHub Actions must verify the PR head before merge.
- The committed JUnit report predates this branch and is not evidence for these changes.
