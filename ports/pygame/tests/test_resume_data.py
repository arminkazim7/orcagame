from orca_game.game import Game
from orca_game.resume_data import (
    ResumeDataStore,
    restore_game,
    snapshot_game,
    validate_resume,
)


def test_midlevel_snapshot_restores_player_puzzle_and_collectibles():
    source = Game(1)
    source.player.x = 725.5
    source.player.y = 312.0
    source.player.vx = 44.0
    source.lives = 2
    source.score = 950
    source.collected_ids.add("reef-shell")
    source.checkpoint = (620.0, 330.0)
    source.puzzle.states["outer-bud"] = True

    snapshot = snapshot_game(source)
    assert validate_resume(snapshot) == (True, "")

    restored = Game(1)
    restore_game(restored, snapshot)
    assert restored.player.x == 725.5
    assert restored.player.y == 312.0
    assert restored.player.vx == 44.0
    assert restored.lives == 2
    assert restored.score == 950
    assert restored.collected_ids == {"reef-shell"}
    assert restored.checkpoint == (620.0, 330.0)
    assert restored.puzzle.states["outer-bud"] is True


def test_resume_store_round_trip_and_corrupt_snapshot_rejection(tmp_path):
    path = tmp_path / "resume.json"
    store = ResumeDataStore(path)
    snapshot = snapshot_game(Game(2))
    assert store.save_if_changed(snapshot)
    assert not store.save_if_changed(snapshot)
    loaded = ResumeDataStore(path).load()
    assert loaded == snapshot

    path.write_text('{"version":99}', encoding="utf-8")
    broken = ResumeDataStore(path)
    assert broken.load() is None
    assert broken.last_error


def test_snapshot_validation_rejects_tampered_player_fields():
    snapshot = snapshot_game(Game(1))
    snapshot["player"]["x"] = "not-a-number"
    valid, reason = validate_resume(snapshot)
    assert not valid
    assert "player" in reason.lower() or "motion" in reason.lower()


def test_coop_snapshot_restores_second_diver():
    source = Game(3, coop=True)
    source.partner.x = 410.0
    snapshot = snapshot_game(source)
    restored = Game(3, coop=True)
    restore_game(restored, snapshot)
    assert restored.partner is not None
    assert restored.partner.x == 410.0


def test_level_two_game_can_be_constructed_and_snapshotted():
    """Regression: LEVEL_TWO_DEVICES went missing and Game(2) crashed on creation."""
    game = Game(2)
    assert [device.id for device in game.puzzle.devices][:2] == ["blue-anemone", "crosscurrent-anemone"]
    assert snapshot_game(game)["puzzle_state"]["states"]["blue-anemone"] is False



def test_level_seven_acoustic_recordings_and_inflight_playback_resume():
    source = Game(7)
    west = source.player
    west.x, west.y = 2150 - 33, 315 - 21.5
    source.puzzle.sonar(west, player_index=0)
    east = source.partner
    # Keep the second recording attributed to diver one in this solo run.
    source.player.x, source.player.y = 2580 - 33, 315 - 21.5
    source.puzzle.sonar(source.player, player_index=0)
    source.player.x, source.player.y = 2380 - 33, 370 - 21.5
    source.puzzle.interact(source.player)
    source.puzzle.update(0.65)

    snapshot = snapshot_game(source)
    assert validate_resume(snapshot) == (True, "")
    assert "puzzle_resume" in snapshot

    restored = Game(7)
    restore_game(restored, snapshot)
    assert restored.puzzle.recording_count == 2
    assert [pulse["origin"] for pulse in restored.puzzle.recordings] == [
        pulse["origin"] for pulse in source.puzzle.recordings
    ]
    assert restored.puzzle.playback_active
    assert restored.puzzle.playback_index == source.puzzle.playback_index
    assert restored.puzzle.playback_wave["origin"] == source.puzzle.playback_wave["origin"]
    assert len(restored.puzzle.playback_echoes) == len(source.puzzle.playback_echoes)

    source.puzzle.update(0.65)
    restored.puzzle.update(0.65)
    assert restored.puzzle.playback_wave["origin"] == source.puzzle.playback_wave["origin"]
    assert restored.puzzle.playback_index == source.puzzle.playback_index


def test_level_seven_acoustic_resume_rejects_invalid_recording_data():
    snapshot = snapshot_game(Game(7))
    snapshot["puzzle_resume"]["recordings"] = [{
        "origin": [100.0, 200.0],
        "player_index": 9,
        "range": 760.0,
        "recorded_at": 1.0,
        "echoes": [],
    }]

    valid, reason = validate_resume(snapshot)
    assert not valid
    assert "acoustic" in reason.lower()
