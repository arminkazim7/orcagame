import pytest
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
        "gameplay",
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
        assert audio.current_track == "gameplay"

        echo = Game(bonus_stage=4)
        audio.start_stage(echo)
        assert audio.current_track == "echo-4"

        final = Game(bonus_stage=8)
        audio.start_stage(final)
        assert audio.current_track == "convergence"
        audio.dispose()
    finally:
        pygame.quit()


def test_source_authored_track_data_and_echo_remixes_match_reference_contract():
    from orca_game.audio import BASE_TRACKS, ECHO_MOTIF_ORDER, FINAL_TRACK, NOTE

    assert TRACKS["gameplay"]["bpm"] == 112
    assert TRACKS["gameplay"]["melody"][:4] == (NOTE["C5"], NOTE["G4"], NOTE["A4"], NOTE["E4"])
    assert TRACKS["boss-1"]["bpm"] == 142
    assert TRACKS["boss-7"]["bpm"] == 160
    assert TRACKS["convergence"] is FINAL_TRACK
    assert NOTE["B3"] == 246.94
    assert NOTE["B5"] == 987.77
    assert NOTE["D6"] == 1174.66
    source = BASE_TRACKS["boss-1"]
    ratio = 2 ** (2 / 12)
    expected = tuple(
        0.0 if source["melody"][index] == 0 else source["melody"][index] * ratio * (2 if step % 8 == 7 else 1)
        for step, index in enumerate(ECHO_MOTIF_ORDER)
    )
    assert TRACKS["echo-1"]["bpm"] == 158
    assert TRACKS["echo-1"]["melody"] == expected
    assert len(TRACKS) == 16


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



def test_orca_call_phrases_match_source_notes_pitch_and_pan():
    audio = AudioManager()
    played = []
    audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(
        (frequency, duration, volume, waveform, pan)
    ) or True

    assert audio.play_call("pulse", pitch=1.1, pan=-0.5)
    audio._update_call_notes(0.0)
    audio._update_call_notes(0.11)
    assert played == [
        (round(130.81 * 1.1, 2), 0.17, 0.15, "sine", -0.5),
        (round(196.00 * 1.1, 2), 0.16, 0.11, "sine", -0.5),
    ]

    played.clear()
    assert audio.play_call("whistle", pitch=1.0, pan=0.25)
    audio._update_call_notes(0.0)
    audio._update_call_notes(0.10)
    audio._update_call_notes(0.13)
    assert [item[0] for item in played] == [659.25, 880.0, 1174.66]
    assert [item[4] for item in played] == [0.25, 0.25, 0.25]
    assert audio.play_call("unknown") is False
    audio.dispose()


def test_music_scheduler_uses_source_half_beat_and_instrument_envelopes():
    audio = AudioManager()
    audio.current_track = "gameplay"
    audio._ensure_channels = lambda: True
    audio._music_channels = tuple(object() for _ in range(8))
    observed = []
    audio._play_music_note = lambda channel, frequency, duration, volume, waveform="sine": observed.append(
        (frequency, duration, volume, waveform)
    )
    audio.update(0.001)
    beat = 60 / TRACKS["gameplay"]["bpm"]
    assert observed == [
        (TRACKS["gameplay"]["melody"][0], beat * 0.78, 0.12, "square"),
        (TRACKS["gameplay"]["bass"][0], beat * 0.90, 0.10, "triangle"),
    ]
    assert audio._music_countdown == pytest.approx(beat * 0.5 - 0.001)
    audio._ensure_channels = lambda: False
    audio.dispose()
