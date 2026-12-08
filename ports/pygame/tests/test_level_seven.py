import pytest

from orca_game.level_seven import LevelSevenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def player_at(center_x: float, center_y: float) -> Player:
    return Player(x=center_x - 33, y=center_y - 21.5)


def test_level_seven_authored_trench_layout_and_campaign_identity():
    level = create_campaign_level(7)

    assert level.id == "level-07"
    assert level.name == "Deep Sea Trench — Echo Caverns"
    assert level.world_id == "deep-sea-trench"
    assert len(level.platforms) == 13
    assert len(level.hazards) == 3
    assert len(level.enemy_spawn_points) == 4
    assert level.boss_id is None
    assert {item.id for item in level.collectibles} >= {
        "sea-berry-7-1", "golden-krill-7-2", "bubble-shell-7-3",
        "life-7-4", "checkpoint-7-5", "badge-7",
    }


def test_three_beacon_objective_uses_sonar_reveal_and_crystal_relay():
    puzzle = LevelSevenPuzzle()

    mouth = player_at(760, 340)
    assert puzzle.sonar(mouth) == ("mouth-beacon",)
    assert "mouth-beacon" in puzzle.revealed
    assert "activated" in puzzle.interact(mouth).lower()

    crystal = player_at(1700, 445)
    assert "crystal" in puzzle.interact(crystal).lower()
    assert puzzle.states["resonant-crystal"] == 1
    assert puzzle.states["gallery-beacon"] is True

    vault = player_at(3820, 330)
    assert puzzle.sonar(vault) == ("vault-beacon",)
    puzzle.interact(vault)
    assert puzzle.completed
    assert puzzle.progress == (4, 4)


def test_memory_cache_is_locked_from_normal_sonar_and_not_required():
    puzzle = LevelSevenPuzzle()
    inside = player_at(2150, 315)

    puzzle.sonar(inside)

    assert "memory-cache" not in puzzle.revealed
    assert puzzle.states["memory-cache"] is False
    assert puzzle.progress == (0, 4)
    assert not puzzle.completed


def test_two_separated_recordings_replay_and_reveal_optional_cache():
    puzzle = LevelSevenPuzzle()

    west = player_at(2150, 315)
    east = player_at(2580, 315)
    puzzle.sonar(west)
    puzzle.sonar(east)

    assert puzzle.recording_count == 2
    assert "memory-cache" not in puzzle.revealed

    console = player_at(2380, 370)
    assert "replaying" in puzzle.interact(console).lower()
    assert puzzle.playback_active
    puzzle.update(0.65)
    assert puzzle.playback_active
    puzzle.update(0.65)

    assert not puzzle.playback_active
    assert "memory-cache" in puzzle.revealed
    assert puzzle.cache_reveal_remaining == pytest.approx(9.0)
    assert puzzle.progress == (0, 4)

    cache = player_at(2600, 360)
    assert "cache opened" in puzzle.interact(cache).lower()
    assert puzzle.states["memory-cache"] is True


def test_memory_playback_can_be_cancelled_without_losing_recordings():
    puzzle = LevelSevenPuzzle()
    puzzle.sonar(player_at(2150, 315))
    puzzle.sonar(player_at(2580, 315))
    console = player_at(2380, 370)

    puzzle.interact(console)
    assert puzzle.playback_active
    message = puzzle.interact(console)

    assert "cancelled" in message.lower()
    assert not puzzle.playback_active
    assert puzzle.recording_count == 2


def test_memory_recording_buffer_is_bounded_to_four_pulses():
    puzzle = LevelSevenPuzzle()

    for x in (2100, 2200, 2300, 2400, 2500, 2600):
        puzzle.sonar(player_at(x, 315))

    assert puzzle.recording_count == 4
    assert puzzle.recordings[0]["origin"][0] == pytest.approx(2333)



def test_game_composes_level_seven_with_the_echo_caverns_puzzle():
    from orca_game.game import Game

    game = Game(level_number=7)

    assert game.world.number == 7
    assert isinstance(game.puzzle, LevelSevenPuzzle)
    assert game.world.boss_id is None
