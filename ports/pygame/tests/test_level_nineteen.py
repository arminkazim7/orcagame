from __future__ import annotations

import pytest

from orca_game.game import Game
from orca_game.level_nineteen import (
    LEVEL_NINETEEN_REQUIRED,
    LEVEL_NINETEEN_ECHO_SURFACES,
    LevelNineteenPuzzle,
    NornsShadeSystem,
)
from orca_game.models import Player
from orca_game.resume_data import snapshot_game
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_level_nineteen_matches_authored_rune_fjords_layout():
    level = create_campaign_level(19)

    assert level.id == "level-19"
    assert level.name == "Nordic Realms — Dive 1"
    assert level.world_id == "nordic-realms"
    assert level.world_name == "Nordic Realms"
    assert level.boss_id is None
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("fjord-shore", 0, 700),
        ("rune-bridge", 860, 880),
        ("frozen-rootway", 1900, 900),
        ("valhalla-road", 2960, 1840),
    ]
    assert [(h.id, h.kind, h.x) for h in level.hazards] == [
        ("rune-thorns", "spikes", 620),
        ("frost-geyser", "vent", 1510),
        ("broken-rune", "spikes", 2760),
    ]
    assert len(level.decorations) == 9
    assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
        (450, 255, 0), (2400, 260, 2), (3100, 330, 3), (4550, 310, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-19-1", "golden-krill-19-2", "bubble-shell-19-3",
        "life-19-4", "checkpoint-19-5", "badge-19",
    }
    assert (items["checkpoint-19-5"].x, items["checkpoint-19-5"].y) == (2020, 465)
    assert (items["badge-19"].x, items["badge-19"].y) == (2335, 442)


def test_three_fjord_runes_are_ordered_and_gate_prism_complete_the_route():
    puzzle = LevelNineteenPuzzle()

    blocked = puzzle.interact(at(2150, 335))
    assert "shore rune" in blocked
    assert puzzle.states["tide-rune"] is False

    puzzle.interact(at(700, 335))
    assert puzzle.states["shore-rune"] is True
    puzzle.interact(at(2150, 335))
    assert puzzle.states["tide-rune"] is True
    assert puzzle.states["fjord-prism"] is False

    puzzle.sonar(at(3650, 335))
    assert "sky-rune" in puzzle.revealed
    puzzle.interact(at(3650, 335))
    assert puzzle.states["sky-rune"] is True

    puzzle.interact(at(4250, 330))
    assert puzzle.states["fjord-gate"] == 1
    assert puzzle.states["fjord-prism"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_NINETEEN_REQUIRED), len(LEVEL_NINETEEN_REQUIRED))


def test_fjord_current_and_optional_player_gravity_well_follow_device_states():
    puzzle = LevelNineteenPuzzle()
    player = Player(x=2600, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.states["tide-rune"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 105

    gravity_player = Player(x=2350, y=300)
    puzzle.states["fjord-gravity-anchor"] = 1
    before = gravity_player.vx
    puzzle.update_environment(gravity_player, 0.5)
    assert gravity_player.vx > before

    puzzle.states["fjord-gravity-anchor"] = 2
    before = gravity_player.vx
    puzzle.update_environment(gravity_player, 0.5)
    assert gravity_player.vx < before


def test_sonar_reveals_authored_hidden_runes_and_material_echo_surfaces():
    puzzle = LevelNineteenPuzzle()
    revealed = puzzle.sonar(at(1120, 245))

    assert "shade-memory-sigil" in revealed
    assert "fjord-stone-return" in puzzle.revealed_surfaces
    assert "fjord-crystal-return" in puzzle.revealed_surfaces
    assert puzzle.last_echoes
    assert {surface.material for surface in LEVEL_NINETEEN_ECHO_SURFACES} == {
        "stone", "crystal", "soft", "absorbing"
    }


def test_norns_shade_trace_is_bounded_and_interaction_allowlisted():
    shade = NornsShadeSystem()
    player = at(1120, 245)

    assert shade.start_recording(player)
    assert shade.record_interaction("not-allowlisted") is False
    for _ in range(5):
        shade.record(0.05, player)
    assert shade.record_interaction("shade-memory-sigil")
    for _ in range(5):
        shade.record(0.05, player)
    assert shade.stop_recording()
    assert shade.has_trace
    assert len(shade.frames) <= 160
    assert shade.frames[-1]["t"] <= 8000
    assert sum(frame["interactDeviceId"] is not None for frame in shade.frames) == 1

    assert shade.start_playback()
    called = []
    for _ in range(10):
        shade.update(0.05, lambda device_id, actor: called.append((device_id, actor)))
    assert not shade.is_playing
    assert shade.actor is not None
    assert called and called[0][0] == "shade-memory-sigil"


def test_optional_norn_cache_requires_shade_occupancy_and_live_switch():
    puzzle = LevelNineteenPuzzle()
    shade = NornsShadeSystem()
    sigil_player = at(1120, 245)

    puzzle.states["shore-rune"] = True
    puzzle.sonar(sigil_player)
    assert shade.start_recording(sigil_player)
    puzzle.interact(sigil_player)
    assert puzzle.last_interaction_id == "shade-memory-sigil"
    shade.record_interaction(puzzle.last_interaction_id)
    shade.record(0.05, sigil_player)

    plate_player = at(1378, 379)
    for _ in range(4):
        shade.record(0.05, plate_player)
    assert shade.stop_recording()

    # Clear the live sigil so the playback has to perform its allowlisted action.
    puzzle.states["shade-memory-sigil"] = False
    assert shade.start_playback()
    for _ in range(10):
        shade.update(0.05, puzzle.interact_from_shade)
        puzzle.update_shade_occupancy(shade.actor)

    assert puzzle.states["shade-memory-sigil"] is True
    assert puzzle.states["shade-memory-plate"] is True
    assert puzzle.states["shade-secret-switch"] is False

    puzzle.interact(at(1570, 330))
    assert puzzle.states["shade-secret-switch"] is True
    assert "shade-memory-cache" in puzzle.revealed
    puzzle.interact(at(1740, 330))
    assert puzzle.states["shade-memory-cache"] is True
    assert puzzle.completed is False, "the memory route is optional and never gates campaign completion"


def test_fjord_beam_uses_the_two_authored_segments_only_when_gate_is_aligned():
    puzzle = LevelNineteenPuzzle()

    assert puzzle.states["fjord-prism"] is False
    assert len(puzzle.beam_segments) == 1
    assert puzzle.beam_segments[0]["from"] == (3650.0, 205.0)
    assert puzzle.beam_segments[0]["to"] == (4250.0, 330.0)
    assert puzzle.beam_segments[0]["harmful"] is False

    puzzle.states["fjord-gate"] = 1
    puzzle.update(0.0)
    assert puzzle.states["fjord-prism"] is True
    assert [(beam["from"], beam["to"]) for beam in puzzle.beam_segments] == [
        ((3650.0, 205.0), (4250.0, 330.0)),
        ((4250.0, 330.0), (4650.0, 330.0)),
    ]


def test_norns_shade_is_solo_only_and_never_enters_resume_snapshot():
    solo = Game(level_number=19)
    try:
        assert solo.toggle_shade_recording()
        snapshot = snapshot_game(solo)
        assert "shade" not in snapshot
        assert "shade_frames" not in snapshot
    finally:
        solo.stop()

    coop = Game(level_number=19, coop=True)
    try:
        assert coop.toggle_shade_recording() is False
        assert coop.play_shade() is False
        assert coop.shade.mode == "idle"
        assert "solo mechanic" in coop.status_message.lower()
    finally:
        coop.stop()


def test_level_nineteen_runtime_selects_runes_shade_and_optional_gate():
    game = Game(level_number=19)

    assert game.world.number == 19
    assert isinstance(game.puzzle, LevelNineteenPuzzle)
    assert isinstance(game.shade, NornsShadeSystem)
    assert game.boss_arena is None
    assert game._norns_gate in game.active_platforms

    assert game.toggle_shade_recording()
    game.update(0.05)
    assert game.shade.is_recording
    assert game.toggle_shade_recording()
    assert game.shade.has_trace
    assert game.play_shade()
    game.update(0.05)
    assert game.shade.is_playing or game.shade.mode == "ready"


def test_norns_shade_enforces_eight_second_160_sample_and_24_interaction_caps():
    shade = NornsShadeSystem()
    player = at(1120, 245)

    assert shade.start_recording(player)
    accepted = []
    for _ in range(160):
        accepted.append(shade.record_interaction("shade-memory-sigil"))
        shade.record(0.05, player)

    assert shade.is_recording is False
    assert shade.mode == "ready"
    assert shade.recorded_ms == pytest.approx(8000)
    assert len(shade.frames) == 160
    assert sum(accepted) == 24
    assert shade.interaction_count == 24


def test_shade_interaction_rechecks_range_allowlist_and_completion():
    puzzle = LevelNineteenPuzzle()
    puzzle.states["shore-rune"] = True
    far_actor = {"x": 4000, "y": 400, "width": 66, "height": 43}

    assert puzzle.interact_from_shade("not-allowlisted", far_actor) is False
    assert puzzle.interact_from_shade("shade-memory-sigil", far_actor) is False

    near_actor = {"x": 1087, "y": 223, "width": 66, "height": 43}
    assert puzzle.interact_from_shade("shade-memory-sigil", near_actor) is True
    puzzle.states.update({
        "tide-rune": True, "sky-rune": True, "fjord-gate": 1, "fjord-prism": True,
    })
    assert puzzle.completed
    assert puzzle.interact_from_shade("shade-memory-sigil", near_actor) is False


def test_game_records_live_sigil_interaction_and_replays_shade_onto_memory_plate():
    game = Game(level_number=19)
    try:
        # Reveal the authored sigil through the same Q control used in play.
        game.player.x = 1087
        game.player.y = 223
        game.input.press_key("q")
        game.update(0.05)
        game.input.release_key("q")
        game.update(0.05)
        assert "shade-memory-sigil" in game.puzzle.revealed

        assert game.toggle_shade_recording()
        game.input.press_key("e")
        game.update(0.05)
        game.input.release_key("e")
        game.update(0.05)

        assert game.puzzle.states["shade-memory-sigil"] is True
        assert any(
            frame["interactDeviceId"] == "shade-memory-sigil"
            for frame in game.shade.frames
        ), "the actual E interaction must be captured in the active trace"

        # Continue recording as the player swims from the sigil to the shade-only plate.
        game.player.x = 1287
        game.player.y = 355
        game.player.vx = 0.0
        game.player.vy = 0.0
        for _ in range(3):
            game.update(0.05)
        assert game.toggle_shade_recording()
        assert game.shade.has_trace

        # Replay must perform the allowlisted sigil action and leave the shade on the plate.
        game.puzzle.states["shade-memory-sigil"] = False
        assert game.play_shade()
        for _ in range(5):
            game.update(0.05)

        assert game.puzzle.states["shade-memory-sigil"] is True
        assert game.puzzle.states["shade-memory-plate"] is True
        assert game._norns_gate not in game.active_platforms
    finally:
        game.stop()
