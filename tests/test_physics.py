import math
from dataclasses import dataclass

import pytest

from orca_game.models import Platform, Player
from orca_game.game import Game
from orca_game.movable_objects import MovableObjectSet, ObjectSpec
from orca_game.physics import SwimPhysics


@dataclass
class Controls:
    actions: set[str]

    def is_down(self, action: str) -> bool:
        return action in self.actions


def test_horizontal_acceleration_uses_original_swim_tuning():
    player = Player()
    SwimPhysics().update(player, 1 / 30, Controls({"right"}))

    assert player.vx == pytest.approx(60.0)
    assert player.x > 80
    assert player.facing == 1


def test_water_drag_slows_player_when_no_direction_is_held():
    player = Player(vx=200.0)
    SwimPhysics().update(player, 1 / 30, Controls(set()))

    assert 0 < player.vx < 200


def test_up_and_down_are_buoyant_movement_not_gravity():
    rising = Player()
    diving = Player()
    physics = SwimPhysics()

    physics.update(rising, 1 / 30, Controls({"up"}))
    physics.update(diving, 1 / 30, Controls({"down"}))

    assert rising.vy < 0
    assert diving.vy > 0


def test_delta_time_is_clamped_to_one_thirtieth_second():
    long_frame = Player()
    single_step = Player()
    physics = SwimPhysics()

    physics.update(long_frame, 0.5, Controls({"right"}))
    physics.update(single_step, 1 / 30, Controls({"right"}))

    assert long_frame.x == pytest.approx(single_step.x)
    assert long_frame.vx == pytest.approx(single_step.vx)


def test_one_way_platform_stops_downward_swimming():
    player = Player(x=100, y=300)
    platform = Platform(80, 390, 180, 18, one_way=True)
    physics = SwimPhysics()
    controls = Controls({"down"})

    for _ in range(90):
        physics.update(player, 1 / 60, controls, [platform])

    assert player.y + player.height == pytest.approx(platform.y)
    assert player.vy == 0
    assert player.grounded


def test_one_way_platform_allows_upward_swimming_through_it():
    player = Player(x=100, y=405)
    platform = Platform(80, 390, 180, 18, one_way=True)

    for _ in range(90):
        SwimPhysics().update(player, 1 / 60, Controls({"up"}), [platform])

    assert player.y + player.height < platform.y


def test_solid_platform_blocks_vertical_movement_in_both_directions():
    platform = Platform(80, 390, 180, 50, one_way=False)
    player_below = Player(x=100, y=450)

    for _ in range(90):
        SwimPhysics().update(player_below, 1 / 60, Controls({"up"}), [platform])

    assert player_below.y == pytest.approx(platform.y + platform.height)


def test_surf_speed_bonus_only_applies_when_swimming_with_current():
    player = Player(current_flow_x=1, current_surf_multiplier=1.3)
    physics = SwimPhysics()

    physics.update(player, 1 / 30, Controls({"right"}))
    assert player.is_surfing_current
    # Acceleration is unchanged by the speed multiplier; the faster target is reached over time.
    assert player.vx == pytest.approx(60.0)

    for _ in range(20):
        physics.update(player, 1 / 30, Controls({"right"}))
    assert player.vx == pytest.approx(250.0 * 1.3)

    player = Player(current_flow_x=1, current_surf_multiplier=1.3)
    physics.update(player, 1 / 30, Controls({"left"}))
    assert not player.is_surfing_current


def test_solid_platform_blocks_horizontal_swimming():
    platform = Platform(300, 400, 120, 80)
    player = Player(x=200, y=410)
    physics = SwimPhysics()

    for _ in range(90):
        physics.update(player, 1 / 60, Controls({"right"}), [platform])

    assert player.x == pytest.approx(platform.x - player.width)
    assert player.vx == 0



def test_rotated_one_way_platform_catches_diver_on_its_actual_top_edge():
    angle = math.pi / 6
    normal = (math.sin(angle), -math.cos(angle))
    anchor_x, anchor_y = 300.0, 400.0
    platform = Platform(200.0, anchor_y, 200.0, 16.0, True, "rotated-floe", angle=angle)
    player = Player(
        x=anchor_x + normal[0] * 2.0,
        y=anchor_y + normal[1] * 2.0 - 43.0,
        vx=-normal[0] * 200.0,
        vy=-normal[1] * 200.0,
    )

    SwimPhysics(water_drag=0.0).update(player, 1 / 30, Controls(set()), [platform])

    assert player.grounded
    assert player.vx * normal[0] + player.vy * normal[1] == pytest.approx(0.0, abs=1e-6)
    bottom_left = (player.x, player.y + player.height)
    distance = (
        (bottom_left[0] - anchor_x) * normal[0]
        + (bottom_left[1] - anchor_y) * normal[1]
    )
    assert distance == pytest.approx(0.0, abs=1e-6)


def test_rotated_one_way_platform_allows_upward_swimming_from_below():
    angle = math.pi / 6
    normal = (math.sin(angle), -math.cos(angle))
    anchor_x, anchor_y = 300.0, 400.0
    platform = Platform(200.0, anchor_y, 200.0, 16.0, True, "rotated-floe", angle=angle)
    player = Player(
        x=anchor_x - normal[0] * 4.0,
        y=anchor_y - normal[1] * 4.0 - 43.0,
        vx=normal[0] * 200.0,
        vy=normal[1] * 200.0,
    )

    SwimPhysics(water_drag=0.0).update(player, 1 / 30, Controls(set()), [platform])

    assert not player.grounded
    assert player.vx * normal[0] + player.vy * normal[1] > 0.0


def _single_pushable_object(*, bounds=(0.0, 300.0, 0.0, 200.0)):
    spec = ObjectSpec(
        "crate", 40.0, 40.0, bounds, initial_position=(100.0, 100.0),
    )
    return MovableObjectSet((spec,))


def test_swept_object_collision_stops_player_instead_of_tunnelling_through():
    objects = _single_pushable_object()
    player = Player(x=0.0, y=80.0, vx=180.0)
    previous = {id(player): (player.x, player.y)}

    # Simulate a movement step that ends entirely beyond the object's original
    # right edge, the case a simple overlap-only collision check would miss.
    player.x = 200.0
    stops = objects.resolve_player_collisions((player,), previous)

    spec = objects.specs["crate"]
    object_left = objects.x("crate") - spec.w / 2
    assert objects.x("crate") > 100.0
    assert player.x + player.width <= object_left + 1e-6
    assert player.vx == 180.0
    assert stops["crate"] == -1


def test_player_is_blocked_when_a_pushed_object_cannot_move_farther():
    objects = _single_pushable_object(bounds=(0.0, 100.0, 0.0, 200.0))
    player = Player(x=0.0, y=80.0, vx=180.0)
    previous = {id(player): (player.x, player.y)}

    player.x = 80.0
    objects.resolve_player_collisions((player,), previous)

    spec = objects.specs["crate"]
    object_left = objects.x("crate") - spec.w / 2
    assert objects.x("crate") == pytest.approx(100.0)
    assert player.x + player.width == pytest.approx(object_left)
    assert player.vx == 0.0


def test_vertical_push_keeps_player_outside_the_object():
    objects = _single_pushable_object()
    player = Player(x=85.0, y=0.0, vy=180.0)
    previous = {id(player): (player.x, player.y)}

    player.y = 80.0
    objects.resolve_player_collisions((player,), previous)

    spec = objects.specs["crate"]
    object_top = objects.y("crate") - spec.h / 2
    assert objects.y("crate") > 100.0
    assert player.y + player.height <= object_top + 1e-6
    assert player.vy == 180.0


def test_game_resolves_locked_level_two_shell_weight_without_moving_it():
    game = Game(level_number=2)
    object_set = game.puzzle.shell_objects
    spec = object_set.specs["garden-shell-weight"]
    position = object_set.positions["garden-shell-weight"]
    initial_x = position["x"]

    player = game.player
    player.x = initial_x - spec.w / 2 - player.width - 20.0
    player.y = position["y"] - player.height / 2
    previous = {id(player): (player.x, player.y)}
    player.x = initial_x + 150.0

    game._resolve_movable_object_collisions(previous)

    object_left = position["x"] - spec.w / 2
    assert position["x"] == pytest.approx(initial_x)
    assert player.x + player.width == pytest.approx(object_left)


def test_player_is_blocked_when_object_pushes_against_solid_geometry():
    objects = _single_pushable_object()
    player = Player(x=0.0, y=80.0, vx=180.0)
    previous = {id(player): (player.x, player.y)}

    player.x = 80.0
    wall = (120.0, 80.0, 20.0, 40.0, False)
    objects.resolve_player_collisions((player,), previous, solids=(wall,))

    spec = objects.specs["crate"]
    object_left = objects.x("crate") - spec.w / 2
    assert objects.x("crate") == pytest.approx(100.0)
    assert player.x + player.width == pytest.approx(object_left)
    assert player.vx == 0.0

def test_game_clamps_fast_swimming_to_both_horizontal_world_bounds():
    game = Game(level_number=1)
    player = game.player
    player.y = 250

    player.x = 0
    player.vx = -100_000
    game.update(1 / 30)
    assert player.x == 0

    player.x = game.world.width - player.width
    player.vx = 100_000
    game.update(1 / 30)
    assert player.x == game.world.width - player.width
