from types import SimpleNamespace

import pytest

from orca_game.enemy_sprites import choose_enemy_state


@pytest.mark.parametrize(
    ("enemy", "expected"),
    [
        (SimpleNamespace(type="walker", hit_flash=0, direction=1), "move"),
        (SimpleNamespace(type="flyer", hit_flash=0), "move"),
        (SimpleNamespace(type="shooter", hit_flash=0, fireTimer=0.2), "telegraph"),
        (SimpleNamespace(type="shooter", hit_flash=0, fireTimer=1.0), "idle"),
        (SimpleNamespace(type="swordfish", hit_flash=0, chargeState="windup"), "telegraph"),
        (SimpleNamespace(type="swordfish", hit_flash=0, chargeState="charge"), "attack"),
        (SimpleNamespace(type="barracuda", hit_flash=0, chaseState="dash"), "attack"),
        (SimpleNamespace(type="piranha", hit_flash=0, biteState="bite"), "attack"),
        (SimpleNamespace(type="undertowEel", hit_flash=0, lungeState="windup"), "telegraph"),
        (SimpleNamespace(type="frostWisp", hit_flash=0, blinkState="vanish"), "attack"),
        (SimpleNamespace(type="razorfin", hit_flash=0, dashing=True), "attack"),
        (SimpleNamespace(type="bubbleMine", hit_flash=0, burstTimer=0.3), "attack"),
        (SimpleNamespace(type="lionfish", hit_flash=0, spineTimer=0.2), "telegraph"),
        (SimpleNamespace(type="lanternfish", hit_flash=0, lureTimer=0.2), "telegraph"),
        (SimpleNamespace(type="angelfish", hit_flash=0), "move"),
        (SimpleNamespace(type="clownfish", hit_flash=0), "move"),
    ],
)
def test_enemy_state_machine_maps_to_original_sprite_row(enemy, expected):
    assert choose_enemy_state(enemy) == expected


def test_hurt_animation_has_priority_over_enemy_attack_animation():
    enemy = SimpleNamespace(type="swordfish", hit_flash=0.1, chargeState="charge")
    assert choose_enemy_state(enemy) == "hurt"
