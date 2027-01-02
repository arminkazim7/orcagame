"""Requirements referenced by this module: OG-L21-001, OG-L21-002, OG-L21-003, OG-LIGHT-001, OG-DEVICE-STATE-001."""

from __future__ import annotations

from orca_game.game import Game
from orca_game.level_twenty_one import (
    BOSS_WEAKNESS_WINDOW_MS,
    LEVEL_TWENTY_ONE_REQUIRED,
    ROOT_ANCHOR_TARGET_X,
    LevelTwentyOnePuzzle,
)
from orca_game.models import Player
from orca_game.renderer import _level_twenty_one_device_state
from orca_game.resume_data import restore_game, snapshot_game
from orca_game.resume_data import restore_game, snapshot_game
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_level_twenty_one_matches_authored_ragnarok_sanctum_layout():
    level = create_campaign_level(21)
    assert level.id == "level-21"
    assert level.name == "Nordic Realms — Dive 3: Ragnarok Sanctum"
    assert level.world_id == "nordic-realms"
    assert level.boss_id == "frost-jotunn"
    assert level.width == 4800
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("valhalla-gate", 0, 820),
        ("storm-bifrost", 980, 900),
        ("world-tree-court", 2040, 900),
        ("nordic-throne", 3100, 1700),
    ]
    assert [(h.id, h.kind, h.x) for h in level.hazards] == [
        ("thor-spark", "vent", 730),
        ("world-root-spikes", "spikes", 1930),
        ("storm-surge", "vent", 2920),
    ]
    assert len(level.decorations) == 13
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-21-1", "golden-krill-21-2", "bubble-shell-21-3",
        "life-21-4", "checkpoint-21-5",
    }


def test_ragnarok_puzzle_orders_runes_root_anchor_wheel_and_aurora_seal():
    puzzle = LevelTwentyOnePuzzle()
    assert puzzle.progress == (0, len(LEVEL_TWENTY_ONE_REQUIRED))

    puzzle.interact(at(700, 335))
    puzzle.interact(at(1500, 335))
    assert puzzle.states["fjord-rune-a"] is True
    assert puzzle.states["fjord-rune-b"] is True
    assert "fjord-rune-c" not in puzzle.revealed

    puzzle.sonar(at(2500, 335))
    assert "fjord-rune-c" in puzzle.revealed
    puzzle.interact(at(2500, 335))
    puzzle.interact(at(2750, 330))
    puzzle.interact(at(2850, 340))
    assert puzzle.states["fjord-rune-c"] is True
    assert puzzle.states["ragnarok-gravity-anchor"] == 1
    assert puzzle.states["root-valve"] is True

    for _ in range(20):
        puzzle.update_environment(at(3150, 345), 0.1)
    assert puzzle.states["root-anchor"] == 1
    assert puzzle.states["root-cradle"] is True

    puzzle.interact(at(4250, 330))
    puzzle.interact(at(4250, 330))
    assert puzzle.states["sanctum-wheel"] == 2
    assert puzzle.states["sanctum-prism"] is True

    puzzle.sonar(at(3650, 330))
    assert "hidden-aurora-receiver" in puzzle.revealed
    puzzle.interact(at(3650, 330))
    assert puzzle.states["hidden-aurora-receiver"] is True
    assert puzzle.completed


def test_sanctum_current_gravity_beam_and_frost_jotunn_weakness_window():
    puzzle = LevelTwentyOnePuzzle()
    player = Player(x=3000, y=300)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["root-valve"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 105

    gravity_player = Player(x=3000, y=300)
    puzzle.states["ragnarok-gravity-anchor"] = 1
    before = gravity_player.vx
    puzzle.update_environment(gravity_player, 0.1)
    assert gravity_player.vx > before

    puzzle.root_anchor_x = 3400.0
    puzzle.states["sanctum-wheel"] = 2
    puzzle.update(0)
    assert len(puzzle.beam_segments) == 2
    assert puzzle.states["sanctum-prism"] is True

    assert not puzzle.is_boss_vulnerable()
    puzzle.sonar(at(4580, 330))
    assert not puzzle.is_boss_vulnerable()
    puzzle.sonar(at(4580, 330), boss_active=True)
    assert puzzle.is_boss_vulnerable()
    for _ in range(round(BOSS_WEAKNESS_WINDOW_MS / 100)):
        puzzle.update(0.1)
    assert not puzzle.is_boss_vulnerable()


def test_level_twenty_one_game_runtime_selects_puzzle_and_frost_jotunn():
    game = Game(level_number=21)
    assert game.world.number == 21
    assert game.world.boss_id == "frost-jotunn"
    assert isinstance(game.puzzle, LevelTwentyOnePuzzle)
    assert game.boss_arena is not None
    game.update(0.05)
    assert game.puzzle.progress == (0, len(LEVEL_TWENTY_ONE_REQUIRED))



def test_sanctum_dawn_dusk_roles_auto_activate_only_for_assigned_divers():
    puzzle = LevelTwentyOnePuzzle()
    dawn_diver = at(3750, 330)
    dusk_diver = at(4000, 330)

    puzzle.update(1 / 60, dawn_diver, None)
    assert puzzle.states["sanctum-dawn-role"] is True
    assert puzzle.states["sanctum-dusk-role"] is False
    assert not puzzle.duet_ready
    assert puzzle.states["sanctum-duet-cache"] is False

    # A single diver cannot satisfy both player-indexed source roles.
    puzzle.update(1 / 60, dawn_diver, dawn_diver)
    assert not puzzle.duet_ready
    assert puzzle.states["sanctum-duet-cache"] is False

    puzzle.update(1 / 60, dawn_diver, dusk_diver)
    assert puzzle.duet_ready
    # Co-op activates the live duet, not the solo-only optional cache.
    assert puzzle.states["sanctum-duet-cache"] is False
    assert "sanctum-duet-cache" not in puzzle.revealed

    # Releasing either assigned role releases the external cache output.
    puzzle.update(1 / 60, dawn_diver, None)
    assert puzzle.states["sanctum-duet-cache"] is False


def test_solo_fallback_is_ignored_in_coop_and_activates_when_only_one_slot_remains():
    puzzle = LevelTwentyOnePuzzle()
    coop_player = at(3750, 330)
    partner = at(4000, 330)
    puzzle.update(1 / 60, coop_player, partner)

    puzzle.interact(at(3875, 245))
    assert puzzle.solo_release_used
    assert puzzle.states["sanctum-duet-cache"] is False

    # The stored fallback becomes effective only after the partner slot leaves.
    puzzle.update(1 / 60, coop_player, None)
    assert puzzle.states["sanctum-duet-cache"] is True
    assert "sanctum-duet-cache" in puzzle.revealed


def test_solo_fallback_persists_but_live_duet_occupancy_resets_on_resume():
    solo = Game(level_number=21)
    try:
        solo.puzzle.interact(at(3875, 245))
        solo.update(1 / 60)
        assert solo.puzzle.states["sanctum-duet-cache"] is True
        snapshot = snapshot_game(solo)
    finally:
        solo.stop()

    resumed = Game(level_number=21)
    try:
        restore_game(resumed, snapshot)
        assert resumed.puzzle.solo_release_used
        assert resumed.puzzle.states["sanctum-dawn-role"] is False
        assert resumed.puzzle.states["sanctum-dusk-role"] is False
        assert resumed.puzzle.states["sanctum-duet-cache"] is False
        resumed.update(1 / 60)
        assert resumed.puzzle.states["sanctum-duet-cache"] is True
    finally:
        resumed.stop()


def test_coop_fallback_waits_for_the_first_active_slot_count():
    puzzle = LevelTwentyOnePuzzle()
    puzzle.interact(at(3875, 245))

    assert puzzle.solo_release_used
    assert puzzle.states["sanctum-duet-cache"] is False

    dawn_diver = at(3750, 330)
    dusk_diver = at(4000, 330)
    puzzle.update(1 / 60, dawn_diver, dusk_diver)
    assert puzzle.states["sanctum-duet-cache"] is False
    assert puzzle.duet_ready


def test_player_two_only_slot_uses_the_solo_fallback_without_claiming_dawn():
    puzzle = LevelTwentyOnePuzzle()
    dusk_diver = at(4000, 330)
    puzzle.interact(at(3875, 245))
    puzzle.update(1 / 60, None, dusk_diver)

    assert puzzle.states["sanctum-dawn-role"] is False
    assert puzzle.states["sanctum-dusk-role"] is True
    assert not puzzle.duet_ready
    assert puzzle.states["sanctum-duet-cache"] is True


def test_resume_does_not_assume_solo_before_restored_slots_are_recounted():
    saved_game = Game(level_number=21, coop=True)
    try:
        saved_game.puzzle.update(1 / 60, saved_game.player, saved_game.partner)
        saved_game.puzzle.interact(at(3875, 245))
        assert saved_game.puzzle.solo_release_used
        assert saved_game.puzzle.states["sanctum-duet-cache"] is False
        snapshot = snapshot_game(saved_game)
    finally:
        saved_game.stop()

    resumed = Game(level_number=21, coop=True)
    try:
        restore_game(resumed, snapshot)
        assert resumed.puzzle.solo_release_used
        assert resumed.puzzle.states["sanctum-duet-cache"] is False
        assert resumed.puzzle._active_player_count is None

        # Interacting before the first post-load simulation tick must not
        # mistake the unknown slot count for a one-player session.
        resumed.puzzle.interact(at(3875, 245))
        assert resumed.puzzle.states["sanctum-duet-cache"] is False

        resumed.puzzle.update(1 / 60, resumed.player, resumed.partner)
        assert resumed.puzzle.states["sanctum-duet-cache"] is False

        resumed.puzzle.update(1 / 60, resumed.player, None)
        assert resumed.puzzle.states["sanctum-duet-cache"] is True
    finally:
        resumed.stop()


def test_level_twenty_one_runtime_updates_duet_with_both_players():
    game = Game(level_number=21, coop=True)
    game.player.x, game.player.y = 3750 - 33, 330 - 21.5
    game.partner.x, game.partner.y = 4000 - 33, 330 - 21.5
    game.update(1 / 60)

    assert game.puzzle.duet_ready
    assert game.puzzle.states["sanctum-duet-cache"] is False
    assert "sanctum-duet-cache" not in game.puzzle.revealed


def test_ragnarok_gravity_affects_both_divers_but_advances_world_root_once():
    puzzle = LevelTwentyOnePuzzle()
    puzzle.states["root-valve"] = True
    puzzle.states["ragnarok-gravity-anchor"] = 1
    player_one = Player(x=3000, y=300)
    player_two = Player(x=3000, y=300)
    before_root = puzzle.root_anchor_x

    puzzle.update_environment((player_one, player_two), 0.1)

    assert player_one.vx > 0
    assert player_two.vx > 0
    assert puzzle.root_anchor_x == before_root + 22.0


def test_level_twenty_one_rejects_typed_aliases_and_recovers_invalid_controls():
    puzzle = LevelTwentyOnePuzzle()
    for key, expected in LEVEL_TWENTY_ONE_REQUIRED:
        puzzle.states[key] = 1 if type(expected) is bool else True
    assert puzzle.progress == (0, len(LEVEL_TWENTY_ONE_REQUIRED))
    assert puzzle.completed is False

    player = at(2850, 340)
    puzzle.states["fjord-rune-a"] = True
    puzzle.states["fjord-rune-b"] = True
    puzzle.states["fjord-rune-c"] = True
    puzzle.states["root-valve"] = 1
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.interact(player)
    assert puzzle.states["root-valve"] is True

    puzzle.states["ragnarok-gravity-anchor"] = True
    puzzle.root_anchor_x = 3000.0
    before = player.vx
    puzzle.update_environment(player, 0.1)
    assert puzzle.root_anchor_x == 3000.0
    assert player.vx == before
    puzzle.interact(at(2750, 330))
    assert puzzle.states["ragnarok-gravity-anchor"] == 1
    puzzle.update_environment(player, 0.1)
    assert puzzle.root_anchor_x > 3000.0

    puzzle.root_anchor_x = ROOT_ANCHOR_TARGET_X
    puzzle._refresh_derived()
    puzzle.states["sanctum-wheel"] = True
    puzzle.interact(at(4250, 330))
    assert puzzle.states["sanctum-wheel"] == 1
    puzzle.interact(at(4250, 330))
    assert puzzle.states["sanctum-wheel"] == 2
    assert puzzle.states["sanctum-prism"] is True

    puzzle.states["sanctum-solo-switch"] = 1
    assert puzzle.solo_release_used is False
    puzzle.update(0.0, at(3750, 330), None)
    assert puzzle.states["sanctum-duet-cache"] is False

    puzzle.states["fjord-rune-b"] = 1
    puzzle.revealed.clear()
    assert "fjord-rune-c" not in puzzle.sonar(at(2500, 335))


def test_level_twenty_one_renderer_requires_exact_typed_device_state():
    assert _level_twenty_one_device_state(21, "root-valve", 1) is False
    assert _level_twenty_one_device_state(21, "root-valve", True) is True
    assert _level_twenty_one_device_state(21, "ragnarok-gravity-anchor", True) == 0
    assert _level_twenty_one_device_state(21, "sanctum-wheel", 2.0) == 0
    assert _level_twenty_one_device_state(21, "sanctum-wheel", 2) == 2
    assert _level_twenty_one_device_state(20, "root-valve", 1) == 1


def test_level_twenty_one_boss_station_requires_active_boss_and_resets_on_resume():
    game = Game(level_number=21)
    actor = at(4580, 330)
    game._pulse_sonar(actor, 0)
    assert not game.puzzle.is_boss_vulnerable()

    game.boss_started = True
    game._pulse_sonar(actor, 0)
    assert game.puzzle.is_boss_vulnerable()
    assert game.puzzle.boss_cooldown_ms > 0

    snapshot = snapshot_game(game)
    assert "boss_window_ms" not in snapshot["puzzle_state"]
    assert "boss_cooldown_ms" not in snapshot["puzzle_state"]
    assert "beam_segments" not in snapshot["puzzle_state"]

    restored = Game(level_number=21)
    restore_game(restored, snapshot)
    assert not restored.puzzle.is_boss_vulnerable()
    assert restored.puzzle.boss_cooldown_ms == 0
    assert restored.puzzle.duet_ready is False
    assert restored.puzzle.states["sanctum-dawn-role"] is False
    assert restored.puzzle.states["sanctum-dusk-role"] is False
    assert restored.puzzle.states["sanctum-duet-cache"] is False
