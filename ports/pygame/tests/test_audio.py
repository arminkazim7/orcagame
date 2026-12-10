import pygame

from orca_game.audio import (
    BOSS_IDS,
    SOUND_SPECS,
    TRACKS,
    AudioManager,
)
from orca_game.game import Game


def test_generated_tracks_cover_campaign_echo_boss_and_convergence():
    expected = {
        *(f"realm-{i}" for i in range(1, 8)),
        *(f"echo-{i}" for i in range(1, 8)),
        *(f"boss-{i}" for i in range(1, 8)),
        "convergence",
    }
    assert set(TRACKS) == expected
    assert all(len(track["melody"]) == len(track["bass"]) == 16 for track in TRACKS.values())
    assert all(track["bpm"] > 0 for track in TRACKS.values())


def test_all_campaign_guardians_have_dedicated_music_ids():
    assert set(BOSS_IDS) == {
        "coral-warden", "ruin-colossus", "abyss-emperor", "kelp-guardian",
        "ice-leviathan", "hadal-sovereign", "frost-jotunn",
        "primordial-convergence", "coral-warden-ascendant",
        "ruin-colossus-echo", "abyss-emperor-void", "kelp-guardian-thorn",
        "ice-leviathan-whiteout", "hadal-sovereign-pressure",
        "frost-jotunn-ragnarok",
    }
    audio = AudioManager()
    for boss_id, track_number in BOSS_IDS.items():
        audio.play_boss_music(boss_id)
        expected = (
            track_number if isinstance(track_number, str)
            else "convergence" if track_number == 8
            else f"boss-{track_number}"
        )
        assert audio.current_track == expected
        assert audio.current_boss_id == boss_id
    audio.dispose()


def test_stage_music_is_selected_for_campaign_echo_and_convergence():
    pygame.init()
    try:
        audio = AudioManager()
        campaign = Game(level_number=14)
        audio.start_stage(campaign)
        assert audio.current_track == "realm-5"

        echo = Game(bonus_stage=4)
        audio.start_stage(echo)
        assert audio.current_track == "echo-4"

        final = Game(bonus_stage=8)
        audio.start_stage(final)
        assert audio.current_track == "convergence"
        audio.dispose()
    finally:
        pygame.quit()


def test_puzzle_device_changes_generate_adaptive_motif_notes():
    pygame.init()
    try:
        game = Game(level_number=1)
        audio = AudioManager()
        audio.start_stage(game)
        device_id = next(
            key for key, value in game.puzzle.states.items()
            if isinstance(value, bool) and value is False
        )
        observed = []
        audio._play_motif_note = observed.append
        game.puzzle.states[device_id] = True
        audio._sync_motif(game)
        assert len(observed) == 1
        assert observed[0] > 0
        assert audio.played_motif_notes == []
        audio.dispose()
    finally:
        pygame.quit()


def test_gameplay_audio_events_are_transient_and_dispatched():
    pygame.init()
    try:
        game = Game(level_number=1)
        game.input.press_key("f")
        game._update_shooting(1 / 60)
        assert game.audio_events == [("shoot", {})]

        audio = AudioManager()
        played = []
        audio.play_sound = lambda sound_id, *, pan=0.0: played.append(sound_id)
        audio.update(1 / 60, game)
        assert played == ["shoot"]
        assert game.audio_events == []
        audio.dispose()
    finally:
        pygame.quit()


def test_legacy_level_seven_acoustic_events_are_consumed_by_audio_manager():
    pygame.init()
    try:
        game = Game(level_number=7)
        game.puzzle.audio_events.append(("sharp", 0.9))
        audio = AudioManager()
        played = []
        audio.play_acoustic_tone = lambda signature, intensity, *, pan=0.0: played.append((signature, intensity, pan))
        audio.update(1 / 60, game)
        assert played == [("sharp", 0.9, 0.0)]
        assert game.puzzle.audio_events == []
        audio.dispose()
    finally:
        pygame.quit()


def test_effect_catalog_and_audio_mute_controls_are_independent():
    audio = AudioManager(music_enabled=False, sound_enabled=True)
    assert "shoot" in SOUND_SPECS
    assert "bossDefeat" in SOUND_SPECS
    audio.set_music_enabled(True)
    assert audio.music_enabled is True
    assert audio.sound_enabled is True
    audio.set_sound_enabled(False)
    assert audio.sound_enabled is False
    assert audio.play_sound("shoot") is False
    assert audio.play_sound("not-a-sound") is False
    audio.dispose()



def test_music_fanfare_uses_music_toggle_not_sound_effect_toggle():
    class FakeChannel:
        def __init__(self):
            self.played = []

        def play(self, sound):
            self.played.append(sound)

    audio = AudioManager(music_enabled=True, sound_enabled=False)
    channel = FakeChannel()
    audio._motif_channel = channel
    audio._tone = lambda *args, **kwargs: object()

    audio.play_victory_fanfare()
    audio.update(0.01)

    assert len(channel.played) == 1
    assert audio.play_sound("shoot") is False
    audio.set_music_enabled(False)
    assert audio._fanfare_notes == []
    audio.dispose()


def test_spatial_pan_is_clamped_and_equal_power():
    import math
    import pytest
    from orca_game.audio import _clamp_pan, _pan_gains

    assert _clamp_pan(-4) == -1.0
    assert _clamp_pan(0.25) == 0.25
    assert _clamp_pan(4) == 1.0
    assert _clamp_pan(float("nan")) == 0.0
    assert _clamp_pan(float("inf")) == 0.0

    assert _pan_gains(-1) == pytest.approx((1.0, 0.0))
    assert _pan_gains(0) == pytest.approx((math.sqrt(0.5), math.sqrt(0.5)))
    assert _pan_gains(1) == pytest.approx((0.0, 1.0))
    for pan in (-1, -0.5, 0, 0.5, 1):
        left, right = _pan_gains(pan)
        assert left * left + right * right == pytest.approx(1.0)


def test_audio_event_dispatch_forwards_normalized_spatial_pan():
    pygame.init()
    try:
        game = Game(level_number=1)
        game.audio_events.append(("shoot", {"pan": 2.0}))
        audio = AudioManager()
        observed = []
        audio.play_sound = lambda sound_id, *, pan=0.0: observed.append((sound_id, pan))
        audio._dispatch_events(game)
        assert observed == [("shoot", 1.0)]
        assert game.audio_events == []

        game.audio_events.append(("sonar", {
            "source_x": 160.0, "listener_x": 320.0, "pan_range": 320.0,
        }))
        observed.clear()
        audio.play_sonar_ping = lambda *, intensity=1.0, pan=0.0: observed.append((intensity, pan))
        audio._dispatch_events(game)
        assert observed == [(1.0, -0.5)]
        audio.dispose()
    finally:
        pygame.quit()



def test_sonar_return_event_uses_positional_stereo_tick(monkeypatch):
    audio = AudioManager()
    calls = []
    monkeypatch.setattr(audio, "play_sonar_return", lambda **kwargs: calls.append(kwargs) or True)
    game = type("GameStub", (), {
        "audio_events": [("sonarReturn", {"source_x": 700.0, "listener_x": 300.0, "pan_range": 400.0, "intensity": 0.6})],
        "puzzle": type("PuzzleStub", (), {"audio_events": []})(),
        "accessibility": {"sound_radar_enabled": True},
        "level_complete": False,
        "is_bonus": False,
        "world": type("WorldStub", (), {"number": 1})(),
        "puzzle": type("PuzzleStub", (), {"completed": False, "progress": (0, 1), "audio_events": []})(),
    })()
    audio._dispatch_events(game)
    assert calls == [{"intensity": 0.6, "pan": 1.0}]
