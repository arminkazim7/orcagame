from types import SimpleNamespace

from orca_game.audio import AudioManager
from orca_game.game import Game
from orca_game.puzzle import PuzzleDevice
from orca_game.sonar_radar import (
    direction_label,
    distance_label,
    edge_indicator_position,
    sonar_caption,
)


def test_sonar_caption_reports_eight_way_direction_and_distance_band():
    assert sonar_caption("Hidden receiver", 100, 0, 120) == "Echo: right, close — Hidden receiver"
    assert direction_label(-100, 100) == "down-left"
    assert distance_label(400) == "mid-range"
    assert distance_label(700) == "far"


def test_edge_indicator_clamps_offscreen_target_inside_play_area():
    right_edge = edge_indicator_position(1200, 300, 960, 540)
    assert right_edge is not None and right_edge[0] == 938.0
    assert 116 <= right_edge[1] <= 498
    assert edge_indicator_position(400, 250, 960, 540) is None
    x, y = edge_indicator_position(-400, -200, 960, 540)
    assert 22 <= x <= 938
    assert 116 <= y <= 498


def test_game_sonar_captures_revealed_device_for_caption_audio_and_marker():
    game = Game(level_number=1)
    device = PuzzleDevice("hidden-relay", game.player.center_x + 180, game.player.center_y,
                          "Hidden relay", hidden=True)

    class PuzzleStub:
        devices = (device,)
        sonar_range = 500.0
        revealed = set()
        last_hint = "A hidden relay was revealed."

        def sonar(self, _player):
            self.revealed.add(device.id)

    game.puzzle = PuzzleStub()
    game.accessibility.update({"sound_radar_enabled": True, "sonar_captions_enabled": True})
    game.input.press_key("q")
    game._try_sonar()

    assert len(game.sonar_markers) == 1
    assert game.sonar_markers[0]["id"] == "hidden-relay"
    assert "Echo: right, close" in game.status_message
    assert any(name == "sonarReturn" for name, _details in game.audio_events)


def test_sound_radar_and_captions_are_independent():
    game = Game(level_number=1)
    device = PuzzleDevice("hidden-relay", game.player.center_x + 180, game.player.center_y,
                          "Hidden relay", hidden=True)

    class PuzzleStub:
        devices = (device,)
        sonar_range = 500.0
        revealed = set()
        last_hint = "A hidden relay was revealed."

        def sonar(self, _player):
            self.revealed.add(device.id)

    game.puzzle = PuzzleStub()
    game.accessibility.update({"sound_radar_enabled": False, "sonar_captions_enabled": True})
    game.input.press_key("q")
    game._try_sonar()

    assert "Echo: right, close" in game.status_message
    assert not any(name == "sonarReturn" for name, _details in game.audio_events)
    assert len(game.sonar_markers) == 1


def test_sonar_return_audio_dispatch_uses_stereo_pan(monkeypatch):
    audio = AudioManager()
    calls = []
    monkeypatch.setattr(audio, "play_sonar_return", lambda **kwargs: calls.append(kwargs) or True)
    game = SimpleNamespace(
        audio_events=[("sonarReturn", {
            "source_x": 700.0, "listener_x": 300.0,
            "pan_range": 400.0, "intensity": 0.6,
        })],
    )
    audio._dispatch_events(game)
    assert calls == [{"intensity": 0.6, "pan": 1.0}]


def test_screen_reader_includes_active_sonar_caption():
    from orca_game.presentation import Presentation

    ui = Presentation()
    ui.mode = "playing"
    game = Game(level_number=1)
    game.status_message = "Echo: right, close — Hidden relay"
    game.status_remaining = 2.0
    assert game.status_message in ui.narration_text(game)


def test_captions_can_be_disabled_without_disabling_radar_audio():
    game = Game(level_number=1)
    device = PuzzleDevice("hidden-relay", game.player.center_x + 180, game.player.center_y,
                          "Hidden relay", hidden=True)

    class PuzzleStub:
        devices = (device,)
        sonar_range = 500.0
        revealed = set()
        last_hint = "A hidden relay was revealed."

        def sonar(self, _player):
            self.revealed.add(device.id)

    game.puzzle = PuzzleStub()
    game.accessibility.update({"sound_radar_enabled": True, "sonar_captions_enabled": False})
    game.input.press_key("q")
    game._try_sonar()

    assert game.status_message == "A hidden relay was revealed."
    assert any(name == "sonarReturn" for name, _details in game.audio_events)


def test_sonar_markers_expire_after_their_pulse_window():
    game = Game(level_number=1)
    game.sonar_markers = [{
        "id": "hidden-relay", "label": "Hidden relay",
        "x": 900.0, "y": 250.0, "distance": 600.0, "remaining": 3.2,
    }]
    for _ in range(50):
        game.update(1 / 15)
    assert game.sonar_markers == []
