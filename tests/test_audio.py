"""Requirements referenced by this module: OG-AUDIO-001, OG-AUDIO-002, OG-AUDIO-003, OG-AUDIO-004, OG-AUDIO-005, OG-AUDIO-006."""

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
        "christmas",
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
    assert len(TRACKS) == 17


def test_puzzle_device_changes_schedule_authored_adaptive_motif_notes():
    pygame.init()
    try:
        game = Game(level_number=1)
        audio = AudioManager()
        audio.start_stage(game)
        game.puzzle.states["outer-bud"] = True
        audio._sync_motif(game)
        assert audio._motif_solved == {"outer-bud"}

        observed = []
        audio._ensure_channels = lambda: True
        audio._music_channels = tuple(object() for _ in range(8))
        audio._play_music_note = lambda *args, **kwargs: None
        audio._play_motif_note = lambda frequency, duration=0.25, volume=0.13: observed.append(
            (frequency, duration, volume)
        )
        audio.update(1 / 60, game)
        beat = 60 / 112
        assert observed == [(523.25, beat * 0.42, 0.045)]
        audio._ensure_channels = lambda: False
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



def test_victory_fanfare_uses_effect_toggle_and_source_six_note_phrase():
    audio = AudioManager(music_enabled=False, sound_enabled=True)
    played = []
    audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(
        (frequency, duration, volume, waveform, pan)
    ) or True

    assert audio.play_victory_fanfare()
    audio._update_effect_notes(0.0)
    for _ in range(5):
        audio._update_effect_notes(0.105)

    assert [item[0] for item in played] == [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5]
    assert [item[1] for item in played] == [0.085, 0.085, 0.085, 0.085, 0.085, 0.42]
    assert all(item[3] == "square" for item in played)
    audio.set_sound_enabled(False)
    assert audio.play_victory_fanfare() is False
    assert audio._pending_effect_notes == []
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
        audio.play_sonar_ping = lambda *, intensity=1.0, pan=0.0, delay=0.0: observed.append((intensity, pan, delay))
        audio._dispatch_events(game)
        assert observed == [(1.0, -0.5, 0.0)]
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
    assert played[0][:3] == pytest.approx((130.81 * 1.1, 0.17, 0.15))
    assert played[0][3:] == ("sine", -0.5)
    assert played[1][:3] == pytest.approx((196.00 * 1.1, 0.16, 0.11))
    assert played[1][3:] == ("sine", -0.5)

    played.clear()
    assert audio.play_call("whistle", pitch=1.0, pan=0.25)
    audio._update_call_notes(0.0)
    audio._update_call_notes(0.10)
    audio._update_call_notes(0.13)
    assert [item[0] for item in played] == [659.25, 880.0, 1174.66]
    assert [item[4] for item in played] == [0.25, 0.25, 0.25]
    assert audio.play_call("pulse", pitch=0.0)
    assert audio._pending_call_notes[-2][1] == 130.81
    assert audio._pending_call_notes[-1][1] == 196.0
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



def test_campaign_and_echo_adaptive_motifs_match_authored_required_device_order():
    from orca_game.audio import _build_motif_definition

    level_two = _build_motif_definition(Game(level_number=2))
    assert level_two["bpm"] == 116
    assert level_two["notes"][3] == ("garden-shell-weight", 2, 698.46)
    assert level_two["notes"][4] == ("shell-plate", True, 783.99)
    assert level_two["notes"][5] == ("garden-lantern", True, 1174.66)
    assert level_two["completion"] == (587.33, 698.46, 880.0, 1174.66)

    echo_one = _build_motif_definition(Game(bonus_stage=1))
    assert echo_one["bpm"] == 119
    assert echo_one["notes"][0] == ("echo-pearl-a", True, 783.99)
    assert echo_one["completion"] == tuple(note[2] for note in reversed(echo_one["notes"][:4]))


def test_adaptive_motif_plays_solved_device_note_on_authored_music_step():
    pygame.init()
    try:
        game = Game(level_number=1)
        audio = AudioManager()
        audio.start_stage(game)
        game.puzzle.states["outer-bud"] = True
        audio._sync_motif(game)
        assert audio._motif_solved == {"outer-bud"}

        observed = []
        audio._ensure_channels = lambda: True
        audio._music_channels = tuple(object() for _ in range(8))
        audio._play_music_note = lambda *args, **kwargs: None
        audio._play_motif_note = lambda frequency, duration=0.25, volume=0.13: observed.append(
            (frequency, duration, volume)
        )
        audio.update(0.001, game)
        beat = 60 / 112
        assert observed == [(523.25, beat * 0.42, 0.045)]

        audio._ensure_channels = lambda: False
        audio.dispose()
    finally:
        pygame.quit()


def test_puzzle_completion_uses_authored_motif_cadence():
    game = Game(level_number=1)
    audio = AudioManager()
    audio.start_stage(game)
    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        game.puzzle.states[device_id] = True
    audio._sync_motif(game)
    beat = 60 / 112
    assert audio._fanfare_notes == [523.25, 659.25, 783.99, 1046.5]
    assert audio._fanfare_interval == pytest.approx(beat * 0.42)
    assert audio._fanfare_duration == pytest.approx(beat * 0.38)
    assert audio._fanfare_volume == 0.075
    audio.dispose()



def test_synthesized_effects_use_source_multi_note_phrases_and_offsets():
    audio = AudioManager()
    played = []
    audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(
        (frequency, duration, volume, waveform, pan)
    ) or True

    assert audio.play_sound("shoot", pan=0.4)
    audio._update_effect_notes(0.0)
    audio._update_effect_notes(0.035)
    assert [item[0] for item in played] == [783.99, 1046.5]
    assert [item[1] for item in played] == [0.045, 0.045]
    assert [item[3] for item in played] == ["square", "square"]
    assert [item[4] for item in played] == [0.4, 0.4]

    played.clear()
    assert audio.play_sound("powerUp")
    for step in (0.0, 0.07, 0.07, 0.07):
        audio._update_effect_notes(step)
    assert [item[0] for item in played] == [523.25, 659.25, 783.99, 1046.5]
    assert audio.play_sound("unknown") is False
    audio.dispose()



def test_pending_sound_phrases_pause_without_losing_remaining_notes():
    audio = AudioManager()
    played = []
    audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(frequency) or True
    assert audio.play_sound("powerUp")
    assert len(audio._pending_effect_notes) == 4

    audio.set_paused(True)
    audio.update(0.1)
    assert audio._pending_effect_notes
    assert played == []

    audio.set_paused(False)
    audio.update(0.001)
    assert played == [523.25]
    audio.dispose()


def test_audio_event_dispatch_forwards_orca_call_pitch_and_pan():
    game = Game(level_number=1)
    game.audio_events.append(("call", {"call": "whistle", "pitch": 1.2, "pan": -0.4}))
    audio = AudioManager()
    observed = []
    audio.play_call = lambda call_id, *, pitch=1.0, pan=0.0: observed.append((call_id, pitch, pan))
    audio._dispatch_events(game)
    assert observed == [("whistle", 1.2, -0.4)]
    audio.dispose()



def test_sonar_ping_matches_source_frequency_duration_intensity_and_delay():
    audio = AudioManager()
    played = []
    audio._play_effect_tone = lambda frequency, duration, volume, waveform="sine", end_frequency=None, pan=0.0: played.append(
        (frequency, duration, volume, waveform, pan)
    ) or True

    assert audio.play_sonar_ping(intensity=0.5, pan=0.25, delay=0.2)
    audio._update_effect_notes(0.19)
    assert played == []
    audio._update_effect_notes(0.02)
    assert played[0][:2] == pytest.approx((1130.0, 0.045))
    assert played[0][2] == pytest.approx(0.0625)
    assert played[0][3:] == ("sine", 0.25)
    audio.dispose()



def test_audio_resume_restarts_active_source_track():
    audio = AudioManager()
    audio.current_track = "echo-4"
    audio.music_enabled = True
    audio._ensure_channels = lambda: False
    restarted = []
    audio.play_music = lambda track_id: restarted.append(track_id)

    audio.set_paused(True)
    assert audio.paused
    audio.set_paused(False)

    assert not audio.paused
    assert restarted == ["echo-4"]
    audio.dispose()



def test_authored_adaptive_motif_definitions_cover_all_campaign_and_echo_stages():
    from types import SimpleNamespace
    from orca_game.audio import CAMPAIGN_MOTIF_DEVICE_IDS, ECHO_MOTIF_DEVICE_IDS, _build_motif_definition

    for level in range(1, 22):
        game = SimpleNamespace(
            is_convergence=False,
            is_bonus=False,
            world=SimpleNamespace(number=level),
        )
        definition = _build_motif_definition(game)
        assert definition is not None, level
        assert 4 <= len(definition["notes"]) <= 16, level
        expected_count = len(CAMPAIGN_MOTIF_DEVICE_IDS[level])
        assert len(definition["notes"]) == expected_count, level

    for stage in range(1, 8):
        game = SimpleNamespace(is_convergence=False, is_bonus=True, bonus_stage=stage)
        definition = _build_motif_definition(game)
        assert definition is not None, stage
        assert len(definition["notes"]) == len(ECHO_MOTIF_DEVICE_IDS[stage])



def test_motif_completion_cadence_waits_for_music_enable_or_resume():
    expected = [523.25, 659.25, 783.99, 1046.5]

    muted_game = Game(level_number=1)
    muted = AudioManager(music_enabled=False)
    muted.start_stage(muted_game)
    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        muted_game.puzzle.states[device_id] = True
    muted._sync_motif(muted_game)
    assert muted._motif_completion_pending
    assert muted._fanfare_notes == []
    muted.set_music_enabled(True)
    assert not muted._motif_completion_pending
    assert muted._fanfare_notes == expected
    muted.dispose()

    paused_game = Game(level_number=1)
    paused = AudioManager()
    paused.start_stage(paused_game)
    paused._ensure_channels = lambda: False
    paused.set_paused(True)
    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        paused_game.puzzle.states[device_id] = True
    paused._sync_motif(paused_game)
    assert paused._motif_completion_pending
    paused.set_paused(False)
    assert not paused._motif_completion_pending
    assert paused._fanfare_notes == expected
    paused._ensure_channels = lambda: False
    paused.dispose()


def test_christmas_music_window_includes_december_24_through_31_only():
    from datetime import date
    from orca_game.audio import is_christmas_music_date

    assert not is_christmas_music_date(date(2026, 12, 23))
    for day in range(24, 32):
        assert is_christmas_music_date(date(2026, 12, day))
    assert not is_christmas_music_date(date(2027, 1, 1))


def test_seasonal_music_overrides_campaign_and_boss_tracks_only_when_enabled():
    seasonal = AudioManager(seasonal_theme_enabled=True)
    assert seasonal.play_music("gameplay")
    assert seasonal.current_track == "christmas"
    assert seasonal.play_boss_music("coral-warden")
    assert seasonal.current_track == "christmas"
    assert seasonal.current_boss_id == "coral-warden"
    assert seasonal.play_music("unknown-track") is False
    seasonal.dispose()

    normal = AudioManager()
    assert normal.play_music("gameplay")
    assert normal.current_track == "gameplay"
    normal.dispose()


def test_motif_diagnostic_histories_are_bounded():
    audio = AudioManager()
    for index in range(300):
        audio._play_motif_note(float(index + 1))

    assert len(audio._motif_notes) == 256
    assert len(audio.played_motif_notes) == 256
    assert audio._motif_notes[0] == 45.0
    assert audio.played_motif_notes[-1] == 300.0
    audio.dispose()
