from dataclasses import dataclass

import pytest

from orca_game.models import Platform, Player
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
        physics.update(player, 1 / 60, controls)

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
