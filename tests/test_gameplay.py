"""Requirements referenced by this module: OG-GAME-001, OG-GAME-002, OG-GAME-004, OG-GAME-005, OG-GAME-006, OG-GAME-007, OG-GAME-008."""

import pytest

from orca_game.game import Game


def test_level_one_starts_with_closed_upper_reef_seal():
    game = Game()

    assert any(platform.id == "upper-reef-seal" for platform in game.active_platforms)
    game.puzzle.states["bubble-vent"] = True
    game._sync_puzzle_geometry()
    assert all(platform.id != "upper-reef-seal" for platform in game.active_platforms)


def test_powerup_pickup_applies_original_sea_berry_effect():
    game = Game()
    berry = next(item for item in game.world.collectibles if item.id == "sea-berry-1-1")
    game.player.x, game.player.y = berry.x, berry.y

    game._collect_items()

    assert game.player.size_scale == 1.4
    assert game.player.jump_scale == 1.0
    assert game.player.protection_hits == 1
    assert "sea-berry-1-1" in game.collected_ids


def test_life_and_checkpoint_pickups_update_game_state():
    game = Game()
    game.lives = 2
    life = next(item for item in game.world.collectibles if item.kind == "life")
    game.player.x, game.player.y = life.x, life.y
    game._collect_items()
    assert game.lives == 3

    checkpoint = next(item for item in game.world.collectibles if item.kind == "checkpoint")
    game.player.x, game.player.y = checkpoint.x, checkpoint.y
    game._collect_items()
    assert game.checkpoint == (checkpoint.x, checkpoint.y - game.player.height)


def test_hazard_uses_bubble_protection_before_consuming_a_life():
    game = Game()
    game.player.x, game.player.y = 690, 430
    game.player.invulnerability_seconds = 0
    game.player.protection_hits = 1
    game.player.active_power_up = "bubble-shell"

    game._apply_hazards()
    assert game.lives == 3
    assert game.player.protection_hits == 0
    assert game.player.invulnerability_seconds > 0

    game.player.invulnerability_seconds = 0
    game._apply_hazards()
    assert game.lives == 2


def test_last_life_recovery_restores_three_lives_at_checkpoint():
    game = Game()
    game.checkpoint = (2200, 372)
    game.lives = 1
    game.player.active_power_up = "sea-berry"
    game.player.size_scale = 1.4
    game.player.protection_hits = 0
    game.player.invulnerability_seconds = 0

    game._take_damage("test hazard")

    assert game.lives == 3
    assert game.deaths == 1
    support = next(
        platform for platform in game.active_platforms
        if not platform.one_way
        and platform.x <= game.checkpoint[0] <= platform.x + platform.width
        and abs(platform.y - 500) < 1e-6
    )
    assert (game.player.x, game.player.y) == (2200, support.y - game.player.height)
    assert game.player.grounded
    assert game.player.size_scale == 1.0
    assert game.player.protection_hits == 0


def test_exit_does_not_complete_until_all_required_puzzle_devices_are_awake():
    game = Game()
    x, y, _, _ = game.world.exit_bounds
    game.player.x, game.player.y = x, y

    game._check_exit()
    assert not game.level_complete

    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        game.puzzle.states[device_id] = True
    game._check_exit()

    assert game.level_complete


def test_shooting_uses_seedshot_projectiles_and_double_shot_pair():
    game = Game()
    game.input.press_key("f")
    game.player.double_shot = True

    game._update_shooting(1 / 60)

    assert len(game.projectiles) == 2
    assert game.projectiles[0].vx == 560
    assert game.projectiles[1].vx == 560


@pytest.mark.parametrize(("facing", "double_shot"), [
    (-1, False), (-1, True), (1, False), (1, True),
])
def test_seedshots_are_culled_at_horizontal_world_bounds(facing, double_shot):
    game = Game()
    player = game.player
    player.x = game.world.width / 2
    player.y = -10_000
    player.facing = facing
    player.double_shot = double_shot

    game._fire(player)

    expected_count = 2 if double_shot else 1
    assert len(game.projectiles) == expected_count
    assert all(projectile.vx == pytest.approx(560 * facing) for projectile in game.projectiles)
    assert [projectile.vy for projectile in game.projectiles] == (
        [-65, 65] if double_shot else [0]
    )

    for _ in range(300):
        game._update_projectiles(1 / 60)
        if not game.projectiles:
            break

    assert game.projectiles == []
    assert any(event == "seedshotRetract" for event, _details in game.audio_events)


def test_size_powerups_preserve_player_feet_position():
    game = Game()
    game.player.y = 400
    original_feet = game.player.y + game.player.height

    game._apply_power_up("sea-berry")
    assert game.player.y + game.player.height == original_feet

    game._apply_power_up("golden-krill")
    assert game.player.y + game.player.height == original_feet

    game._clear_power_up()
    assert game.player.y + game.player.height == original_feet
    assert game.player.height == 43



def test_enemy_projectile_hits_player_and_uses_shared_damage_rules():
    from orca_game.enemies import EnemyProjectile

    game = Game()
    game.player.invulnerability_seconds = 0
    game.walkers.projectiles.append(
        EnemyProjectile(
            x=game.player.center_x,
            y=game.player.center_y,
            vx=0,
            vy=0,
        )
    )

    game.update(1 / 60)

    assert game.lives == 2
    assert game.player.invulnerability_seconds > 0
    assert not game.walkers.projectiles


def test_enemy_projectile_is_absorbed_by_bubble_shell_without_losing_life():
    from orca_game.enemies import EnemyProjectile

    game = Game()
    game.player.invulnerability_seconds = 0
    game.player.protection_hits = 1
    game.player.active_power_up = "bubble-shell"
    game.walkers.projectiles.append(
        EnemyProjectile(
            x=game.player.center_x,
            y=game.player.center_y,
            vx=0,
            vy=0,
        )
    )

    game.update(1 / 60)

    assert game.lives == 3
    assert game.player.protection_hits == 0
    assert game.player.invulnerability_seconds > 0
    assert not game.walkers.projectiles



@pytest.mark.parametrize("difficulty", ["easy", "hard"])
def test_score_awards_one_extra_life_per_crossed_ten_thousand(difficulty):
    game = Game(1, difficulty=difficulty)
    game.score = 9_999

    assert game.add_score(0) == ()
    assert game.lives == 3

    assert game.add_score(1) == (10_000,)
    assert game.score == 10_000
    assert game.lives == 4

    # A single award can cross multiple milestones.
    assert game.add_score(20_000) == (20_000, 30_000)
    assert game.score == 30_000
    assert game.lives == 6


def test_score_milestone_lives_respect_the_ninety_nine_life_cap():
    game = Game()
    game.lives = 98
    game.score = 9_999

    assert game.add_score(20_001) == (10_000, 20_000, 30_000)
    assert game.lives == 99


@pytest.mark.parametrize("points", [-1, float("inf"), float("-inf"), float("nan"), True])
def test_score_rejects_negative_non_finite_and_boolean_awards(points):
    game = Game()
    with pytest.raises(ValueError, match="finite non-negative"):
        game.add_score(points)
    assert game.score == 0
    assert game.lives == 3



@pytest.mark.parametrize("level_number", range(1, 22))
def test_every_campaign_level_uses_a_registered_puzzle_update_adapter(level_number):
    game = Game(level_number=level_number)

    game.update(1 / 60)

    assert game.world.number == level_number
    assert game.elapsed_seconds == pytest.approx(1 / 60)


@pytest.mark.parametrize(
    ("level_number", "valve_id"),
    [
        (16, "north-station-valve"),
        (17, "smoker-burst-valve"),
    ],
)
def test_enemy_pressure_burst_uses_each_level_runtime_emitter(level_number, valve_id):
    game = Game(level_number=level_number)
    puzzle = game.puzzle
    puzzle.states[valve_id] = True
    puzzle.pressure_warning_seconds = 0.01
    calls = []

    def capture_burst(x, y, radius, direction, *, half_angle, strength):
        calls.append((x, y, radius, direction, half_angle, strength))
        return 0

    game.walkers.apply_pressure_burst = capture_burst
    game._step(0.05)

    burst = puzzle.enemy_pressure_burst
    assert calls == [(
        burst["x"], burst["y"], burst["radius"], burst["direction"],
        burst["half_angle"], burst["strength"],
    )]

def test_custom_movable_object_gates_use_strict_typed_state_matching():
    from types import SimpleNamespace

    game = Game()
    game.puzzle.states["gate"] = True
    captured = {}
    spec = SimpleNamespace(requires=(("gate", 1),))
    field = SimpleNamespace(requires=(("gate", 1),))

    def step(_dt, _actors, _states, *, solids, locked, field_active,
             ecosystem_fields, source_states):
        captured["locked"] = locked
        captured["field_active"] = field_active(field)
        return {"crate": -1}

    game.movable_objects = SimpleNamespace(
        specs={"crate": spec},
        step=step,
    )
    game._step_custom_movable_objects(1 / 60)

    assert captured["locked"] == frozenset({"crate"})
    assert captured["field_active"] is False


def test_partner_anchor_interaction_updates_held_edge_state(monkeypatch):
    game = Game(coop=True)
    assert game.partner is not None
    held = {"value": True}
    monkeypatch.setattr(game.puzzle, "update_anchor", lambda player, is_held: True)
    controls = type("Controls", (), {"is_down": lambda self, action: held["value"]})()

    game._try_interact(game.partner, controls)
    assert game.partner_interact_was_held is True

    held["value"] = False
    game._try_interact(game.partner, controls)
    assert game.partner_interact_was_held is False
