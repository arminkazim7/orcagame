"""Requirements referenced by this module: OG-WORLD-001, OG-CAMPAIGN-001, OG-OBJECTIVE-001, OG-OBJECTIVE-002, OG-APP-002, OG-APP-003, OG-GAME-002, OG-GAME-003, OG-GAME-004, OG-GAME-005, OG-GAME-006."""

import pytest

from orca_game.world import create_campaign_level, validate_campaign_level


def test_level_one_matches_authored_coral_coast_geometry():
    level = create_campaign_level(1)

    assert level.id == "level-01"
    assert level.name == "Coral Coast — Dive 1"
    assert level.width == 4_800
    assert len(level.platforms) == 4
    assert len(level.hazards) == 2
    assert len(level.decorations) == 11
    assert len(level.enemy_spawn_points) == 4

    assert level.platforms[0].id == "reef-west"
    assert level.platforms[0].one_way is False
    assert all(not platform.one_way for platform in level.platforms)
    assert level.hazards[0].id == "urchins-1"


def test_level_one_pickups_checkpoint_and_badge_positions_are_ported():
    level = create_campaign_level(1)
    by_id = {item.id: item for item in level.collectibles}

    assert len(by_id) == 7
    assert (by_id["sea-berry-1-1"].x, by_id["sea-berry-1-1"].y) == (520, 442)
    assert (by_id["checkpoint-1-5"].x, by_id["checkpoint-1-5"].y) == (2200, 485)
    assert (by_id["badge-1"].x, by_id["badge-1"].y) == (2462, 462)
    assert by_id["golden-krill-1-2"].power_up == "golden-krill"
    assert (by_id["pearl-clam-1"].kind, by_id["pearl-clam-1"].x, by_id["pearl-clam-1"].y) == ("pearl", 1080, 382)


def test_first_three_authored_coral_coast_levels_are_available():
    level_two = create_campaign_level(2)
    level_three = create_campaign_level(3)

    assert level_two.id == "level-02"
    assert level_three.id == "level-03"
    assert level_three.boss_id == "coral-warden"


def test_game_uses_level_one_start_and_world_width():
    from orca_game.game import Game

    game = Game()

    assert (game.player.x, game.player.y) == (80, 432)
    assert game.camera.world_width == 4_800


def test_light_beam_collision_checks_segment_not_its_bounding_box():
    from orca_game.game import _segment_intersects_rect

    # The rectangle lies in the empty corner of the diagonal's bounding box.
    assert not _segment_intersects_rect(0, 0, 100, 100, 0, 90, 10, 10)
    # A rectangle crossed by the beam must still register a hit.
    assert _segment_intersects_rect(0, 0, 100, 100, 45, 45, 10, 10)


def test_level_one_seedshot_activates_only_the_hit_device():
    from orca_game.puzzle import LevelOnePuzzle

    puzzle = LevelOnePuzzle()
    puzzle.states["outer-bud"] = True
    assert puzzle.activate_shootable("not-the-seedshot-bud") is False
    assert puzzle.states["seedshot-bud"] is False
    assert puzzle.activate_shootable("seedshot-bud") is True
    assert puzzle.states["seedshot-bud"] is True


def test_custom_seedshot_activates_its_matching_shootable_device():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    puzzle = CustomLevelPuzzle(
        {"type": "reach_exit"},
        devices=({"id": "custom-target", "shootable": True},),
    )
    assert puzzle.activate_shootable("unknown-target") is False
    assert puzzle.states["custom-target"] is False
    assert puzzle.activate_shootable("custom-target") is True
    assert puzzle.states["custom-target"] is True


def test_exit_hint_does_not_replace_an_active_gameplay_message():
    from orca_game.game import Game

    game = Game()
    exit_x, exit_y, _, _ = game.world.exit_bounds
    game.player.x = exit_x
    game.player.y = exit_y
    game._set_message("Sonar return detected.", 2.0)

    game._check_exit()

    assert game.status_message == "Sonar return detected."
    assert game.status_remaining == pytest.approx(2.0)


def test_game_update_uses_fixed_sixty_hertz_substeps():
    from orca_game.game import Game

    one_frame = Game()
    four_frames = Game()
    one_frame.input.press_key("d")
    four_frames.input.press_key("d")

    one_frame.update(1 / 15)
    for _ in range(4):
        four_frames.update(1 / 60)

    assert one_frame.player.x == pytest.approx(four_frames.player.x)
    assert one_frame.player.vx == pytest.approx(four_frames.player.vx)


def test_player_receives_nine_hundred_milliseconds_start_invulnerability():
    from orca_game.game import Game

    assert Game().player.invulnerability_seconds == pytest.approx(0.9)


def test_coral_coast_level_two_static_layout_matches_source_catalogue():
    level = create_campaign_level(2)

    assert level.id == "level-02"
    assert level.name == "Coral Coast — Dive 2"
    assert level.width == 4_800
    # Includes the authored solid baffle that shields the flee-light source.
    assert len(level.platforms) == 5
    assert len(level.hazards) == 3
    assert len(level.decorations) == 14
    assert len(level.enemy_spawn_points) == 4
    assert level.platforms[0].id == "lagoon-start"
    # The flee-light baffle is an authored solid inserted before the ledges.
    assert level.platforms[4].id == "garden-flee-light-baffle"
    assert all(not platform.one_way for platform in level.platforms)
    assert level.hazards[1].id == "jelly-current"
    assert (level.enemy_spawn_points[2].x, level.enemy_spawn_points[2].y, level.enemy_spawn_points[2].platform_index) == (2450, 285, 2)

    items = {item.id: item for item in level.collectibles}
    assert (items["checkpoint-2-5"].x, items["checkpoint-2-5"].y) == (1832, 465)
    assert (items["badge-2"].x, items["badge-2"].y) == (2225, 442)
    assert (items["double-shot-2"].x, items["double-shot-2"].y) == (2400, 444)


def test_coral_coast_level_three_includes_authored_guardian_arena():
    level = create_campaign_level(3)

    assert level.id == "level-03"
    assert level.name == "Coral Coast — Dive 3"
    assert len(level.platforms) == 4
    assert len(level.hazards) == 3
    assert len(level.decorations) == 13
    assert len(level.enemy_spawn_points) == 4
    assert level.boss_id == "coral-warden"
    assert level.platforms[3].id == "boss-arena"
    assert (level.platforms[3].x, level.platforms[3].width) == (3300, 1500)
    assert (level.hazards[2].id, level.hazards[2].x) == ("boss-urchins", 3900)

    items = {item.id: item for item in level.collectibles}
    assert (items["checkpoint-3-5"].x, items["checkpoint-3-5"].y) == (2172, 465)
    assert (items["badge-3"].x, items["badge-3"].y) == (2635, 442)


def test_sunken_ruins_campaign_levels_four_and_five_are_available():
    level_four = create_campaign_level(4)
    level_five = create_campaign_level(5)

    assert level_four.id == "level-04"
    assert level_four.world_id == "sunken-ruins"
    assert level_five.id == "level-05"
    assert level_five.world_id == "sunken-ruins"


def test_deep_sea_trench_level_eight_static_layout_matches_authored_source():
    level = create_campaign_level(8)

    assert level.id == "level-08"
    assert level.name == "Deep Sea Trench — Dive 2"
    assert level.world_id == "deep-sea-trench"
    assert level.world_name == "Deep Sea Trench"
    assert level.width == 4_800
    assert len(level.platforms) == 4
    assert len(level.hazards) == 3
    assert len(level.decorations) == 13
    assert len(level.enemy_spawn_points) == 4

    assert [platform.id for platform in level.platforms] == [
        "abyss-mouth", "shelf-one", "shelf-two", "shelf-three"
    ]
    assert (level.platforms[2].x, level.platforms[2].width) == (1840, 860)
    assert level.hazards[0].id == "pressure-vent"
    assert level.hazards[1].id == "crystal-teeth"
    assert level.enemy_spawn_points[2].platform_index == 2

    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-8-1", "golden-krill-8-2", "bubble-shell-8-3",
        "life-8-4", "checkpoint-8-5", "double-shot-8", "badge-8"
    }
    assert (items["checkpoint-8-5"].x, items["checkpoint-8-5"].y) == (2040, 465)
    assert (items["double-shot-8"].x, items["double-shot-8"].y) == (2400, 444)
    assert (items["badge-8"].x, items["badge-8"].y) == (2255, 442)


def test_level_eight_is_available_to_the_runtime():
    from orca_game.game import Game
    from orca_game.level_eight import LevelEightPuzzle

    game = Game(level_number=8)

    assert game.world.number == 8
    assert isinstance(game.puzzle, LevelEightPuzzle)


def test_campaign_layout_import_supports_all_twenty_one_levels():
    for level_number in range(18, 22):
        assert create_campaign_level(level_number).number == level_number

    with pytest.raises(ValueError, match="integer from 1 to 21"):
        create_campaign_level(22)


@pytest.mark.parametrize(
    "number",
    [True, False, 1.0, 1.5, 21.0, "1", None, 0, 22],
)
def test_campaign_layout_rejects_non_integer_and_out_of_range_numbers(number):
    with pytest.raises(ValueError, match="integer from 1 to 21"):
        create_campaign_level(number)


def test_pickup_support_rejects_fallback_when_every_floor_position_overlaps_a_hazard():
    from orca_game.models import Platform
    from orca_game.world import Hazard, _nearest_floor_support

    floors = (Platform(0, 480, 100, 80, False, "covered-floor"),)
    hazards = (Hazard("covering-hazard", "spikes", 0, 458, 100, 22),)

    with pytest.raises(ValueError, match="No hazard-free bottom-floor support"):
        _nearest_floor_support(50, floors, hazards, avoid_hazards=True)

    # Callers that do not request hazard avoidance retain best-effort placement.
    support, x = _nearest_floor_support(50, floors, hazards, avoid_hazards=False)
    assert support.id == "covered-floor"
    assert 12 <= x <= 58


def test_kelp_forest_level_ten_static_layout_matches_authored_source():
    level = create_campaign_level(10)

    assert level.id == "level-10"
    assert level.name == "Kelp Forest — Dive 1"
    assert level.world_id == "kelp-forest"
    assert level.world_name == "Kelp Forest"
    assert level.width == 4_800
    assert len(level.platforms) == 4
    assert len(level.hazards) == 3
    assert len(level.decorations) == 14
    assert len(level.enemy_spawn_points) == 4
    assert [platform.id for platform in level.platforms] == [
        "kelp-bank", "kelp-clearing", "forest-floor", "grove-exit"
    ]
    assert [(platform.x, platform.width) for platform in level.platforms] == [
        (0, 740), (900, 900), (1960, 820), (2940, 1860)
    ]
    assert [hazard.id for hazard in level.hazards] == [
        "thorn-root", "spore-vent", "thorn-bed"
    ]
    assert [point.platform_index for point in level.enemy_spawn_points] == [1, 1, 3, 3]

    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-10-1", "golden-krill-10-2", "bubble-shell-10-3",
        "life-10-4", "checkpoint-10-5", "pearl-clam-10", "badge-10"
    }
    assert (items["checkpoint-10-5"].x, items["checkpoint-10-5"].y) == (2140, 465)
    assert (items["badge-10"].x, items["badge-10"].y) == (2355, 442)


def test_level_ten_layout_uses_authored_enemy_support_and_world_identity():
    level = create_campaign_level(10)

    assert [(point.x, point.platform_index) for point in level.enemy_spawn_points] == [
        (920, 1), (1700, 1), (2960, 3), (4250, 3)
    ]



def test_deep_sea_trench_level_nine_static_layout_matches_authored_source():
    level = create_campaign_level(9)

    assert level.id == "level-09"
    assert level.name == "Deep Sea Trench — Dive 3"
    assert level.world_id == "deep-sea-trench"
    assert level.world_name == "Deep Sea Trench"
    assert level.width == 4_800
    assert len(level.platforms) == 4
    assert len(level.hazards) == 3
    assert len(level.decorations) == 13
    assert len(level.enemy_spawn_points) == 4
    assert [platform.id for platform in level.platforms] == [
        "rift-edge", "rift-islands", "rift-bridge", "leviathan-floor"
    ]
    assert (level.platforms[2].x, level.platforms[2].width) == (1940, 900)
    assert level.hazards[0].id == "rift-vent"
    assert level.enemy_spawn_points[3].platform_index == 3
    assert level.boss_id == "abyss-emperor"

    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-9-1", "golden-krill-9-2", "bubble-shell-9-3",
        "life-9-4", "checkpoint-9-5", "badge-9"
    }
    assert (items["checkpoint-9-5"].x, items["checkpoint-9-5"].y) == (2150, 465)
    assert (items["badge-9"].x, items["badge-9"].y) == (2375, 442)


def test_level_nine_is_available_to_runtime_with_abyss_emperor_arena():
    from orca_game.game import Game
    from orca_game.level_nine import LevelNinePuzzle

    game = Game(level_number=9)

    assert game.world.number == 9
    assert isinstance(game.puzzle, LevelNinePuzzle)
    assert game.world.boss_id == "abyss-emperor"
    assert game.boss_arena == (3000, 480, 1800, 210)



def test_kelp_forest_level_eleven_static_layout_matches_authored_source():
    level = create_campaign_level(11)

    assert level.id == "level-11"
    assert level.name == "Kelp Forest — Dive 2"
    assert level.world_id == "kelp-forest"
    assert level.world_name == "Kelp Forest"
    assert level.width == 4_800
    assert [platform.id for platform in level.platforms] == [
        "fern-bank", "root-crossing", "green-basin", "canopy-exit"
    ]
    assert [(platform.x, platform.width) for platform in level.platforms] == [
        (0, 610), (770, 940), (1870, 900), (2930, 1870)
    ]
    assert [hazard.id for hazard in level.hazards] == [
        "thorns-a", "spore-bloom", "thorns-b"
    ]
    assert len(level.decorations) == 13
    assert [(point.x, point.y, point.platform_index) for point in level.enemy_spawn_points] == [
        (800, 355, 1), (1430, 270, 1), (3300, 350, 3), (4500, 275, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-11-1", "golden-krill-11-2", "bubble-shell-11-3",
        "life-11-4", "checkpoint-11-5", "double-shot-11", "badge-11",
    }
    assert (items["sea-berry-11-1"].x, items["sea-berry-11-1"].y) == (782, 442)
    assert (items["checkpoint-11-5"].x, items["checkpoint-11-5"].y) == (2050, 465)
    assert (items["double-shot-11"].x, items["double-shot-11"].y) == (2400, 444)
    assert (items["badge-11"].x, items["badge-11"].y) == (2305, 442)


def test_every_campaign_number_loads_its_own_layout_without_silent_fallback():
    """Regression: level 7 had no dispatch entry and silently returned level 1."""
    from orca_game.world import create_campaign_level

    for number in range(1, 22):
        level = create_campaign_level(number)
        assert level.number == number
        assert level.id == f"level-{number:02d}"



def test_campaign_floors_accepts_campaign_level_and_platform_tuple():
    from orca_game.world import campaign_floors

    level = create_campaign_level(1)

    assert campaign_floors(level.platforms) == campaign_floors(level)


def test_campaign_layouts_use_only_bottom_terrain_and_supported_pickups():
    """All 21 source layouts retain floor gaps, supported actors, and no static ledges."""
    from orca_game.world import campaign_floors

    for number in range(1, 22):
        level = create_campaign_level(number)
        floors = campaign_floors(level)
        assert floors, f"level {number} has no bottom terrain"
        assert all(not platform.one_way for platform in level.platforms)
        assert any(
            left.x + left.width < right.x
            for left, right in zip(floors, floors[1:])
        ), f"level {number} should preserve authored bottom-floor gaps"

        for spawn in level.enemy_spawn_points:
            assert 0 <= spawn.platform_index < len(level.platforms)
            support = level.platforms[spawn.platform_index]
            assert support in floors
            assert spawn.x >= support.x
            assert spawn.x + 30 <= support.x + support.width

        for item in level.collectibles:
            if item.kind == "pearl":
                continue
            support = next(
                floor for floor in floors
                if item.x + 30 > floor.x and item.x < floor.x + floor.width
            )
            offset = (
                15 if item.kind == "checkpoint"
                else 36 if item.power_up == "double-shot"
                else 38
            )
            assert item.y == support.y - offset
            assert not any(
                item.x + 30 > hazard.x
                and item.x < hazard.x + hazard.width
                and item.y + 30 > hazard.y
                and item.y < hazard.y + hazard.height
                for hazard in level.hazards
            )


def test_campaign_retains_the_solid_level_two_flee_light_baffle():
    level = create_campaign_level(2)
    baffle = next(
        platform for platform in level.platforms
        if platform.id == "garden-flee-light-baffle"
    )
    assert (baffle.x, baffle.y, baffle.width, baffle.height) == (3350, 330, 20, 26)
    assert baffle.one_way is False


def test_pickup_support_ignores_hazards_outside_pickup_vertical_band():
    from orca_game.models import Platform
    from orca_game.world import Hazard, _nearest_floor_support

    floors = (Platform(0, 480, 300, 80, False, "floor"),)
    overhead = (Hazard("overhead-vent", "vent", 40, 250, 80, 60),)

    support, x = _nearest_floor_support(50, floors, overhead, avoid_hazards=True)

    assert support.id == "floor"
    assert x == 50


def test_pickup_support_still_avoids_hazards_that_overlap_pickup_height():
    from orca_game.models import Platform
    from orca_game.world import Hazard, _nearest_floor_support

    floors = (Platform(0, 480, 300, 80, False, "floor"),)
    floor_hazard = (Hazard("floor-spikes", "spikes", 40, 458, 80, 22),)

    support, x = _nearest_floor_support(50, floors, floor_hazard, avoid_hazards=True)

    assert support.id == "floor"
    assert x >= 120


def test_campaign_builder_table_covers_exactly_the_supported_levels():
    from orca_game.world import _LEVEL_BUILDERS

    assert set(_LEVEL_BUILDERS) == set(range(1, 22))
    assert all(_LEVEL_BUILDERS[number]().number == number for number in _LEVEL_BUILDERS)


def test_campaign_flora_rejects_unknown_world_identity():
    from dataclasses import replace
    from orca_game.world import _flora_species_for_level

    level = replace(create_campaign_level(1), world_id="unknown-world")
    with pytest.raises(ValueError, match="No campaign flora is configured"):
        _flora_species_for_level(level)



def test_level_six_expanded_world_width_is_an_intentional_runtime_contract():
    level = create_campaign_level(6)
    # The Pygame Level Six sanctuary stations and boss arena extend beyond
    # the archived base-layout width; preserve that deliberate expanded arena.
    assert level.width == 8_200
    assert level.exit_bounds == (8_090, 390, 70, 90)
    assert max(platform.x + platform.width for platform in level.platforms) == 8_200


def test_every_non_pearl_pickup_has_minimum_hazard_clearance():
    from orca_game.world import MIN_PICKUP_HAZARD_CLEARANCE

    for number in range(1, 22):
        level = create_campaign_level(number)
        for item in level.collectibles:
            if item.kind == "pearl":
                continue
            for hazard in level.hazards:
                vertical_overlap = (
                    item.y < hazard.y + hazard.height
                    and item.y + 30 > hazard.y
                )
                if not vertical_overlap:
                    continue
                horizontal_gap = max(
                    hazard.x - (item.x + 30),
                    item.x - (hazard.x + hazard.width),
                )
                assert horizontal_gap >= MIN_PICKUP_HAZARD_CLEARANCE, (
                    number, item.id, hazard.id, horizontal_gap,
                )


def test_campaign_validator_accepts_all_authored_levels_and_rejects_broken_records():
    from dataclasses import replace
    from orca_game.world import validate_campaign_level

    for number in range(1, 22):
        validate_campaign_level(create_campaign_level(number))

    valid = create_campaign_level(1)
    with pytest.raises(ValueError, match="duplicate authored IDs"):
        validate_campaign_level(replace(valid, hazards=valid.hazards + (valid.hazards[0],)))
    with pytest.raises(ValueError, match="invalid spawn platform index"):
        validate_campaign_level(replace(
            valid,
            enemy_spawn_points=(replace(valid.enemy_spawn_points[0], platform_index=999),),
        ))
    with pytest.raises(ValueError, match="invalid collectible power-up"):
        validate_campaign_level(replace(
            valid,
            collectibles=(replace(valid.collectibles[0], power_up=None),),
        ))
    with pytest.raises(ValueError, match="exit is outside"):
        validate_campaign_level(replace(valid, exit_bounds=(valid.width - 10, 0, 70, 90)))


def test_game_rejects_boss_world_without_solid_arena_floor():
    from dataclasses import replace

    from orca_game.game import Game
    from orca_game.models import Platform

    world = replace(
        create_campaign_level(1),
        boss_id="test-guardian",
        platforms=(Platform(0, 480, 4800, 30, True, "one-way-only"),),
    )

    with pytest.raises(ValueError, match="requires a solid platform"):
        Game(custom_level=world)



def test_add_score_rejects_strings_and_oversized_values():
    from orca_game.game import Game

    game = Game(1)
    with pytest.raises(ValueError, match="no greater than"):
        game.add_score("250")
    with pytest.raises(ValueError, match="no greater than"):
        game.add_score(1e18)
    assert game.score == 0


def test_add_score_calculates_milestones_with_bounded_increment():
    from orca_game.game import Game, MAX_SCORE_INCREMENT

    game = Game(1)
    awards = game.add_score(MAX_SCORE_INCREMENT)

    assert len(awards) == MAX_SCORE_INCREMENT // 10_000
    assert awards[0] == 10_000
    assert awards[-1] == MAX_SCORE_INCREMENT
    assert game.lives == 99


def test_initial_objective_messages_cover_level_seven_and_custom_levels():
    from orca_game.game import Game
    from orca_game.world import create_campaign_level

    level_seven = Game(7)
    assert "Echo Caverns" in level_seven.status_message

    custom = Game(
        custom_level=create_campaign_level(1),
        custom_objective={"type": "reach_exit", "title": "Find the hidden lagoon"},
    )
    assert "Find the hidden lagoon" in custom.status_message

def test_partner_sonar_emits_partner_relative_radar_markers_and_captions():
    from types import SimpleNamespace

    from orca_game.game import Game

    game = Game(coop=True)
    game.partner.x = 1_000
    game.partner.y = 250
    device = SimpleNamespace(
        id="hidden-relay", x=1_360.0, y=270.0,
        label="Hidden relay", hidden=True,
    )

    class SonarPuzzle:
        devices = (device,)
        revealed = {"hidden-relay"}
        states = {"hidden-relay": False}
        sonar_range = 800.0
        last_hint = "Partner sonar pulse emitted."

        def sonar(self, actor):
            self.sonar_actor = actor

    game.puzzle = SonarPuzzle()
    game._pulse_sonar(game.partner, 1)

    returns = [
        payload for event, payload in game.audio_events
        if event == "sonarReturn"
    ]
    assert len(returns) == 1
    assert returns[0]["listener_x"] == game.partner.center_x
    assert returns[0]["source_x"] == device.x
    assert game.sonar_markers[0]["id"] == "hidden-relay"
    assert "Hidden relay" in game.status_message
    assert game.puzzle.sonar_actor is game.partner



def test_game_rejects_invalid_constructor_level_and_difficulty_arguments() -> None:
    from orca_game.game import Game

    with pytest.raises(ValueError, match="level_number"):
        Game(level_number=22)
    with pytest.raises(ValueError, match="level_number"):
        Game(level_number=True)
    with pytest.raises(ValueError, match="difficulty.*easy.*explorer.*hard"):
        Game(difficulty="hrad")
    with pytest.raises(ValueError, match="bonus_stage"):
        Game(bonus_stage=9)


def test_coop_partner_can_start_boss_encounter_without_player_one_crossing() -> None:
    from orca_game.game import Game

    game = Game(level_number=3, coop=True)
    assert game.partner is not None
    assert game.boss_arena is not None
    arena_x, _, _, _ = game.boss_arena
    game.puzzle.completed = True
    game.player.x = arena_x - game.player.width - 100
    game.partner.x = arena_x

    game._start_boss_if_ready()

    assert game.boss_started is True
    assert game.bosses.boss is not None
    assert game.partner.character_type == "raccoon"



def test_game_event_buffers_retain_only_the_newest_entries():
    from orca_game.game import (
        MAX_AUDIO_EVENTS,
        MAX_JOURNAL_EVENTS,
        Game,
        _append_bounded_event,
    )

    game = Game(1)
    for index in range(MAX_AUDIO_EVENTS + 25):
        game._emit_audio_event("test", sequence=index)

    assert len(game.audio_events) == MAX_AUDIO_EVENTS
    assert game.audio_events[0][1]["sequence"] == 25
    assert game.audio_events[-1][1]["sequence"] == MAX_AUDIO_EVENTS + 24

    journal_events = []
    for index in range(MAX_JOURNAL_EVENTS + 10):
        _append_bounded_event(journal_events, {"sequence": index}, MAX_JOURNAL_EVENTS)

    assert len(journal_events) == MAX_JOURNAL_EVENTS
    assert journal_events[0]["sequence"] == 10
    assert journal_events[-1]["sequence"] == MAX_JOURNAL_EVENTS + 9


def test_every_campaign_puzzle_factory_has_an_explicit_update_contract():
    from orca_game.game import (
        _CAMPAIGN_PUZZLE_FACTORIES,
        _PUZZLE_DEFAULT_UPDATE_TYPES,
        _PUZZLE_UPDATE_ADAPTERS,
        _create_campaign_puzzle,
        _puzzle_update_adapter,
    )

    campaign_types = {
        type(_create_campaign_puzzle(create_campaign_level(number)))
        for number in _CAMPAIGN_PUZZLE_FACTORIES
    }
    deliberate_types = set(_PUZZLE_UPDATE_ADAPTERS) | set(_PUZZLE_DEFAULT_UPDATE_TYPES)

    assert campaign_types <= deliberate_types
    assert not (set(_PUZZLE_UPDATE_ADAPTERS) & set(_PUZZLE_DEFAULT_UPDATE_TYPES))
    for number in _CAMPAIGN_PUZZLE_FACTORIES:
        puzzle = _create_campaign_puzzle(create_campaign_level(number))
        assert callable(_puzzle_update_adapter(puzzle))


def test_unregistered_puzzle_subclass_does_not_silently_use_default_update():
    from orca_game.game import _puzzle_update_adapter
    from orca_game.puzzle import LevelOnePuzzle

    class UnregisteredLevelOnePuzzle(LevelOnePuzzle):
        pass

    with pytest.raises(TypeError, match="has no registered update adapter"):
        _puzzle_update_adapter(UnregisteredLevelOnePuzzle())



def test_calls_emit_global_audio_without_a_puzzle_listener():
    from orca_game.controls import InputState
    from orca_game.game import Game

    game = Game(level_number=1)
    controls = InputState()
    controls.press_key("c")
    game._try_calls(controls=controls)

    calls = [
        payload for event, payload in game.audio_events
        if event == "call" and payload.get("call") == "whistle"
    ]
    assert len(calls) == 1
    assert game.status_message == "Whistle call sent."


def test_puzzle_call_listener_can_reject_a_call_without_audio():
    from orca_game.controls import InputState
    from orca_game.game import Game

    game = Game(level_number=1)
    class RejectingPuzzle:
        last_hint = "No response."

        def emit_call(self, player, call, actor_index):
            return False

    game.puzzle = RejectingPuzzle()
    controls = InputState()
    controls.press_key("c")
    game._try_calls(controls=controls)

    assert not any(event == "call" for event, _ in game.audio_events)



def test_gameplay_balance_constants_define_core_game_tuning():
    from orca_game.config import (
        CONTACT_CALL_RANGE, FALL_RECOVERY_MARGIN, JOURNAL_SCAN_RADIUS,
        MAX_LIVES, PEARL_SCORE_AWARD, PICKUP_COLLISION_SIZE,
        PLAYER_SHOT_COOLDOWN_SECONDS, PROJECTILE_SPREAD_SPEED, PROJECTILE_SPEED,
        RECOVERY_FREEZE_SECONDS, RECOVERY_INVULNERABILITY_SECONDS,
        RECOVERY_LIVES, SCORE_LIFE_THRESHOLD, SHOT_ENEMY_SCORE_AWARD,
    )

    assert (RECOVERY_LIVES, MAX_LIVES, SCORE_LIFE_THRESHOLD) == (3, 99, 10_000)
    assert (SHOT_ENEMY_SCORE_AWARD, PEARL_SCORE_AWARD) == (250, 500)
    assert (PLAYER_SHOT_COOLDOWN_SECONDS, PROJECTILE_SPEED, PROJECTILE_SPREAD_SPEED) == (0.22, 560.0, 65.0)
    assert (RECOVERY_INVULNERABILITY_SECONDS, RECOVERY_FREEZE_SECONDS) == (1.5, 0.6)
    assert (PICKUP_COLLISION_SIZE, FALL_RECOVERY_MARGIN) == (30.0, 120.0)
    assert (JOURNAL_SCAN_RADIUS, CONTACT_CALL_RANGE) == (680.0, 900.0)



@pytest.mark.parametrize("level_number", (1, 10, 14, 19))
def test_campaign_geometry_sync_dispatches_to_level_owned_helpers(level_number):
    from orca_game.game import Game

    game = Game(level_number=level_number)
    game._sync_puzzle_geometry()

    if level_number == 1:
        assert game._closed_gate in game.active_platforms
    elif level_number == 10:
        assert game._kelp_gate_platforms
        assert all(platform in game.active_platforms for platform in game._kelp_gate_platforms.values())
    elif level_number == 14:
        assert all(platform in game.active_platforms for platform in game._ice_floe_platforms.values())
    else:
        assert game._norns_gate in game.active_platforms



def test_level_one_platform_factory_owns_gate_and_seedshot_shelf():
    from orca_game.puzzle import create_level_one_platforms

    closed_gate, seedshot_shelf = create_level_one_platforms()

    assert (closed_gate.id, closed_gate.x, closed_gate.y) == (
        "upper-reef-seal", 1240, 48,
    )
    assert (closed_gate.width, closed_gate.height, closed_gate.one_way) == (
        52, 432, False,
    )
    assert (seedshot_shelf.id, seedshot_shelf.x, seedshot_shelf.y) == (
        "seedshot-reef-shelf", 680, 418,
    )
    assert (seedshot_shelf.width, seedshot_shelf.height, seedshot_shelf.one_way) == (
        430, 18, True,
    )


def test_campaign_level_modules_build_their_own_dynamic_platforms():
    from orca_game.level_ten import create_level_ten_gate_platforms
    from orca_game.level_fourteen import create_level_fourteen_floe_platforms
    from orca_game.level_nineteen import create_level_nineteen_shade_gate

    kelp_gates = create_level_ten_gate_platforms()
    floe_platforms = create_level_fourteen_floe_platforms()
    shade_gate = create_level_nineteen_shade_gate()

    assert set(kelp_gates) == {"fan-root-gate"}
    assert set(floe_platforms) == {"west-floe", "middle-floe", "east-floe"}
    assert shade_gate.id == "norns-shade-cache-gate"


def test_level_fourteen_puzzle_owns_floe_runtime_and_coop_riders():
    from orca_game.game import Game

    game = Game(level_number=14, coop=True)
    observed = []
    game.puzzle.update_floes = lambda dt, players: observed.append((dt, players))

    game._step(1 / 60)

    assert observed == [(1 / 60, (game.player, game.partner))]


def test_level_eleven_puzzle_owns_entity_current_runtime_dispatch():
    from orca_game.game import Game

    game = Game(level_number=11)
    observed = []
    game.puzzle.update_entities_current = lambda dt: observed.append(dt)

    game._step(1 / 60)

    assert observed == [1 / 60]



def test_level_nineteen_puzzle_owns_shade_runtime_setup():
    from orca_game.game import Game
    from orca_game.level_nineteen import LevelNineteenPuzzle

    game = Game(level_number=19)

    assert isinstance(game.puzzle, LevelNineteenPuzzle)
    assert len(game.shades) == 2
    assert game.shade is game.shades[0]




def test_level_eighteen_boss_station_updates_by_puzzle_capability():
    from orca_game.game import Game

    game = Game(level_number=18)
    observed = []
    game.puzzle.update_boss_station = lambda dt, boss: observed.append((dt, boss))

    game._step(1 / 60)

    assert observed == [(1 / 60, game.bosses.boss)]



def test_companion_update_messages_are_owned_by_level_puzzles():
    from orca_game.level_ten import LevelTenPuzzle
    from orca_game.level_eleven import LevelElevenPuzzle
    from orca_game.level_twelve import LevelTwelvePuzzle

    assert LevelTenPuzzle.companion_completion_message == "All three root gates are open. Swim to the exit."
    assert LevelElevenPuzzle.companion_completion_message == "The Mooncap Bloom is awake. Swim to the exit."
    assert LevelTwelvePuzzle.show_companion_update_hints is True
    assert LevelTwelvePuzzle.companion_completion_message == "The Kelp Cathedral is restored. Swim to the Kelp Guardian."



def test_campaign_initial_objectives_cover_every_puzzle_runtime():
    from orca_game.campaign_objectives import initial_campaign_objective
    from orca_game.game import _CAMPAIGN_PUZZLE_FACTORIES
    from orca_game.world import create_campaign_level

    for level_number in _CAMPAIGN_PUZZLE_FACTORIES:
        puzzle = _CAMPAIGN_PUZZLE_FACTORIES[level_number](create_campaign_level(level_number))
        assert initial_campaign_objective(puzzle)


def test_campaign_completion_messages_are_dispatched_by_puzzle_runtime():
    from orca_game.campaign_objectives import campaign_completion_message
    from orca_game.game import _CAMPAIGN_PUZZLE_FACTORIES
    from orca_game.world import create_campaign_level

    for level_number, factory in _CAMPAIGN_PUZZLE_FACTORIES.items():
        puzzle = factory(create_campaign_level(level_number))
        assert campaign_completion_message(puzzle)
    assert campaign_completion_message(_CAMPAIGN_PUZZLE_FACTORIES[1](create_campaign_level(1))) == "The reef gate is awake. Swim to the exit."


def test_environment_transition_helpers_validate_authored_regions():
    from orca_game.environment import BreathPocket, PressureDome
    from orca_game.game import Game

    valid_rect = lambda rect, _label: tuple(float(value) for value in rect)

    pockets = (BreathPocket("air-shaft", 10, 20, 30, 40),)
    assert Game._normalize_transition_breath_pockets(pockets, valid_rect) == pockets
    with pytest.raises(ValueError, match="Invalid breathing-pocket"):
        Game._normalize_transition_breath_pockets(
            (pockets[0], BreathPocket("air-shaft", 50, 60, 30, 40)),
            valid_rect,
        )

    domes = (PressureDome("safe-dome", 10, 20, 30, 40, "valve", True),)
    assert Game._normalize_transition_pressure_domes(domes, valid_rect) == domes
    with pytest.raises(ValueError, match="Invalid pressure dome"):
        Game._normalize_transition_pressure_domes(
            (PressureDome("safe-dome", 10, 20, 30, 40, "valve", object()),),
            valid_rect,
        )


def test_environment_transition_commit_applies_only_prevalidated_values():
    from types import SimpleNamespace
    from orca_game.game import Game

    surface_profile = SimpleNamespace(waterline_y=240.0)
    surface = SimpleNamespace(profile=None, surface_y=0.0)
    breath = SimpleNamespace(zone=None, pockets=None)
    pressure = SimpleNamespace(zone=None, domes=None)
    game = SimpleNamespace(surface_system=surface, breath_system=breath)

    Game._commit_environment_transition(
        game, (pressure,), surface_profile, (0.0, 240.0, 800.0, 360.0),
        (), (0.0, 100.0, 800.0, 500.0), (),
    )

    assert surface.profile is surface_profile
    assert surface.surface_y == 240.0
    assert breath.zone == (0.0, 240.0, 800.0, 360.0)
    assert breath.pockets == ()
    assert pressure.zone == (0.0, 100.0, 800.0, 500.0)
    assert pressure.domes == ()
