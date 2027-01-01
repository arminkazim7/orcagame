"""Requirements referenced by this module: OG-BONUS-101, OG-BONUS-102, OG-BONUS-103, OG-BONUS-104, OG-BONUS-105, OG-BONUS-106, OG-BONUS-107, OG-BONUS-108, OG-BONUS-109, OG-BONUS-110, OG-BONUS-111, OG-BONUS-112, OG-BONUS-113, OG-BONUS-114."""

from orca_game.bonus_runtime import BonusProjectile, EchoEncounter, EchoPuzzle, create_echo_world
from orca_game.game import Game
from orca_game.models import Player, Projectile


def test_echo_worlds_are_separate_from_numbered_campaign():
    for stage in range(1, 8):
        world = create_echo_world(stage)
        assert world.number == 21 + stage
        assert world.id == f"bonus-{stage:02d}"
        assert world.boss_id is not None
        assert world.width == 4800
        assert world.exit_bounds[0] > 4500


def test_echo_one_ordered_pearl_sequence_remains_playable():
    puzzle = EchoPuzzle(1)
    player = Player(x=1617, y=308)
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-b"] is False
    player.x, player.y = 617, 323
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-a"] is True
    player.x, player.y = 1617, 308
    puzzle.interact(player)
    assert puzzle.states["echo-pearl-b"] is True
    assert puzzle.progress[0] >= 2


def test_echo_two_foundry_requires_both_weights_and_prism_route():
    puzzle = EchoPuzzle(2)
    player = Player(x=700, y=320)
    _interact_device(puzzle, player, "foundry-west-weight")
    assert puzzle.states["foundry-west-weight"] == 1
    assert puzzle.states["foundry-west-cradle"] is True
    player.x = 1600
    puzzle.interact(player)
    assert puzzle.states["resonance-switch"] is True
    _interact_device(puzzle, player, "foundry-east-weight")
    assert puzzle.states["foundry-east-weight"] == 1
    assert puzzle.states["foundry-east-cradle"] is True
    player.x = 3650
    puzzle.interact(player)
    assert puzzle.states["colossus-drum"] is True
    assert puzzle.activate_projectile(4620, 330)
    assert puzzle.states["foundry-seal-prism"] is False
    player.x = 4100
    puzzle.interact(player)
    puzzle.interact(player)
    assert puzzle.states["foundry-seal-mirror"] == 2
    assert puzzle.states["foundry-seal-prism"] is False
    assert puzzle.activate_projectile(4620, 330)
    assert puzzle.states["foundry-seal-prism"] is True
    player.x, player.y = 2900, 196
    puzzle.interact(player)
    puzzle.interact(player)
    assert puzzle.progress == (9, 9)
    assert puzzle.completed


def test_echo_three_hidden_signatures_require_sonar_and_sequence():
    puzzle = EchoPuzzle(3)
    player = Player(x=680, y=300)
    assert puzzle.nearest(player) is None
    puzzle.sonar(player)
    assert "void-signature-a" in puzzle.revealed
    puzzle.interact(player)
    assert puzzle.states["void-signature-a"] is True

    player.x = 2220
    assert puzzle.nearest(player) is None
    puzzle.sonar(player)
    puzzle.interact(player)
    assert puzzle.states["void-signature-b"] is True

    player.x = 3650
    puzzle.sonar(player)
    puzzle.interact(player)
    assert puzzle.states["void-signature-c"] is True
    player.x = 4310
    puzzle.interact(player)
    assert puzzle.states["void-heart-anchor"] is True
    assert puzzle.progress[0] == 4


def test_echo_guardian_rule_engines_are_selected_by_stage():
    player = Player(x=3500, y=400)
    for stage, expected in (
        (1, "coral-warden-ascendant"),
        (2, "ruin-colossus-echo"),
        (3, "abyss-emperor-void"),
        (4, "kelp-guardian-thorn"),
        (5, "ice-leviathan-whiteout"),
        (6, "hadal-sovereign-pressure"),
        (7, "frost-jotunn-ragnarok"),
    ):
        encounter = EchoEncounter(stage, (3300, 480, 1500, 210))
        shot = Projectile(encounter.boss.x + 10, encounter.boss.y + 10, 0)
        encounter.update(1 / 60, player, [shot], 4800, 840)
        assert encounter.boss.id == expected
        assert encounter.boss.health <= encounter.boss.max_health


def test_echo_three_void_emperor_uses_weakness_window():
    puzzle = EchoPuzzle(3)
    puzzle.states["void-heart-anchor"] = True
    puzzle.update(0.01)
    assert puzzle.is_boss_vulnerable()
    puzzle.elapsed = 2.0
    puzzle.update(0.01)
    assert not puzzle.is_boss_vulnerable()


def test_game_selects_echo_one_two_three_without_replacing_campaign():
    for stage in range(1, 8):
        game = Game(bonus_stage=stage)
        assert game.is_bonus is True
        assert game.world.id == f"bonus-{stage:02d}"
        assert game.puzzle.completed is False
        assert game.boss_started is False


def _interact_device(puzzle, player, device_id):
    definition = next(item for item in puzzle.definition["devices"] if item["id"] == device_id)
    if definition["type"] == "move":
        if not puzzle._requirements_met(definition):
            return puzzle.interact(player)
        target = int(definition.get("target", 1))
        stop = definition["stops"][target]
        position = puzzle.movable_objects.positions[device_id]
        direction_y = 1 if stop["y"] > position["y"] else -1 if stop["y"] < position["y"] else 0
        direction_x = 1 if stop["x"] > position["x"] else -1 if stop["x"] < position["x"] else 0
        player.vx = direction_x * 180
        player.vy = direction_y * 150
        for _ in range(180):
            position = puzzle.movable_objects.positions[device_id]
            player.x = position["x"] - player.width / 2
            player.y = position["y"] - player.height / 2
            puzzle.update(0.05, (player,), ())
            if puzzle.states[device_id] == target:
                break
        return puzzle.last_hint
    player.x = float(definition["x"]) - player.width / 2
    player.y = float(definition["y"]) - player.height / 2
    return puzzle.interact(player)


def test_echo_four_thornheart_sequence_seed_and_cradle():
    puzzle = EchoPuzzle(4)
    player = Player()
    for device_id in ("thorn-bloom-a", "thorn-bloom-b", "thorn-bloom-c"):
        _interact_device(puzzle, player, device_id)
    assert puzzle.sequence_index == 3
    for _ in range(2):
        _interact_device(puzzle, player, "thornheart-fan")
    _interact_device(puzzle, player, "thornheart-seed")
    assert puzzle.states["thornheart-cradle"] is True
    for _ in range(2):
        _interact_device(puzzle, player, "thornheart-gravity-anchor")
    _interact_device(puzzle, player, "thornheart-seal")
    assert puzzle.completed


def test_echo_five_staged_prisms_only_need_their_upstream_mirrors():
    puzzle = EchoPuzzle(5)
    player = Player()
    _interact_device(puzzle, player, "whiteout-mirror-a")
    assert puzzle.activate_projectile(1450, 340)
    assert puzzle.states["whiteout-prism-a"] is True

    for _ in range(3):
        _interact_device(puzzle, player, "whiteout-mirror-b")
    assert puzzle.activate_projectile(2920, 335)
    assert puzzle.states["whiteout-prism-b"] is True

    player.x, player.y = 3367, 309
    puzzle.sonar(player)
    _interact_device(puzzle, player, "hidden-whiteout-shard")
    for _ in range(2):
        _interact_device(puzzle, player, "whiteout-gravity-anchor")
    _interact_device(puzzle, player, "whiteout-ice-relic")
    assert puzzle.states["whiteout-ice-cradle"] is True
    for _ in range(2):
        _interact_device(puzzle, player, "whiteout-mirror-c")
    assert puzzle.activate_projectile(4500, 335)
    assert puzzle.states["whiteout-prism-c"] is True
    assert puzzle.completed


def test_echo_six_pressure_cycle_and_seal_route():
    puzzle = EchoPuzzle(6)
    player = Player()
    _interact_device(puzzle, player, "deep-pressure-valve-a")
    _interact_device(puzzle, player, "deep-pressure-valve-b")
    _interact_device(puzzle, player, "deep-pressure-core")
    assert puzzle.states["deep-pressure-cradle"] is True
    for _ in range(2):
        _interact_device(puzzle, player, "pressure-gravity-anchor")
    _interact_device(puzzle, player, "pressure-relief-wheel")
    _interact_device(puzzle, player, "deep-pressure-seal")
    # Earlier movable-object operations advance the same simulation clock.
    # Wait for the next authored SURGE window instead of assuming a fixed phase.
    for _ in range(36):
        puzzle.update(0.1)
        if puzzle.phase_active:
            break
    assert puzzle.phase_active
    assert puzzle.is_boss_vulnerable()
    assert puzzle.completed


def test_echo_seven_hidden_rune_root_and_aurora_seal():
    puzzle = EchoPuzzle(7)
    player = Player()
    _interact_device(puzzle, player, "echo-rune-a")
    _interact_device(puzzle, player, "echo-rune-b")
    player.x, player.y = 2517, 314
    puzzle.sonar(player)
    _interact_device(puzzle, player, "echo-rune-c")
    _interact_device(puzzle, player, "echo-root-valve")
    _interact_device(puzzle, player, "echo-root-anchor")
    assert puzzle.states["echo-root-cradle"] is True
    for _ in range(2):
        _interact_device(puzzle, player, "ragnarok-echo-mirror")
    assert puzzle.activate_projectile(4650, 330)
    _interact_device(puzzle, player, "echo-gravity-anchor")
    player.x, player.y = 3867, 309
    puzzle.sonar(player)
    _interact_device(puzzle, player, "hidden-aurora-seal")
    assert puzzle.completed


def test_echo_six_pressure_guardian_controls_its_own_exhaustion_window():
    puzzle = EchoPuzzle(6)
    puzzle.update(0.01)
    assert puzzle.is_boss_vulnerable()
    puzzle.states["pressure-gravity-anchor"] = 2
    puzzle.elapsed = 2.0
    puzzle.update(0.01)
    assert puzzle.is_boss_vulnerable()



def test_convergence_world_and_puzzle_are_integrated_as_stage_eight():
    from orca_game.bonus_runtime import EchoPuzzle

    world = create_echo_world(8)
    puzzle = EchoPuzzle(8)
    assert world.id == "final-convergence"
    assert world.number == 29
    assert world.boss_id == "primordial-convergence"
    assert puzzle.definition["id"] == "final-convergence-heart"
    assert puzzle.progress == (0, 12)
    game = Game(bonus_stage=8)
    assert game.is_convergence
    assert game.world.boss_id == "primordial-convergence"


def test_convergence_encounter_uses_primordial_rule_engine():
    encounter = EchoEncounter(8, (3300, 480, 1500, 250))
    assert encounter.boss.id == "primordial-convergence"
    assert encounter.name == "The Primordial Convergence"
    encounter.update(1 / 60, Player(x=3500, y=400), [], 4800, 840)
    assert encounter.boss.bonus["mode"]


def test_convergence_puzzle_requires_fragments_light_and_balanced_shard():
    puzzle = EchoPuzzle(8)
    player = Player()
    for device_id in ("convergence-shard-a", "convergence-shard-b", "convergence-shard-c", "convergence-shard-d"):
        _interact_device(puzzle, player, device_id)
    _interact_device(puzzle, player, "convergence-west-mirror")
    _interact_device(puzzle, player, "convergence-west-prism")
    assert puzzle.states["convergence-west-prism"] is False
    assert puzzle.activate_projectile(1500, 330)
    assert puzzle.states["convergence-west-prism"] is True
    for _ in range(2):
        _interact_device(puzzle, player, "convergence-east-mirror")
    assert puzzle.activate_projectile(4600, 330)
    assert puzzle.states["convergence-east-prism"] is True
    _interact_device(puzzle, player, "convergence-heart")
    _interact_device(puzzle, player, "convergence-gravity-anchor")
    _interact_device(puzzle, player, "convergence-gravity-shard")
    assert puzzle.states["convergence-gravity-cradle"] is True
    assert puzzle.progress == (12, 12)
    assert puzzle.completed


def test_presentation_locks_convergence_until_all_echoes_are_cleared():
    from orca_game.presentation import Presentation

    presentation = Presentation()
    presentation.completed_levels = set(range(1, 22))
    presentation.badges = set(range(1, 22))
    presentation.echo_mode = True
    presentation.stage_index = 7
    assert presentation._start_selected_stage() is None
    for stage in range(1, 8):
        game = Game(bonus_stage=stage)
        game.level_complete = True
        presentation.mode = "playing"
        presentation.observe(game)
    assert presentation.echo_cleared == set(range(1, 8))
    game = presentation._start_selected_stage()
    assert game is not None
    assert game.is_convergence
    assert game.bonus_stage == 8



def test_echo_selector_requires_all_campaign_stages():
    from orca_game.presentation import Presentation

    presentation = Presentation()
    presentation.echo_mode = True
    assert presentation.bonus_unlocked is False
    assert presentation._start_selected_stage() is None
    assert "21" in presentation.save_notice

    presentation.completed_levels = set(range(1, 22))
    presentation.badges = set(range(1, 21))
    assert presentation._start_selected_stage() is None

    presentation.badges.add(21)
    assert presentation.bonus_unlocked is True
    game = presentation._start_selected_stage()
    assert game is not None
    assert game.is_bonus is True
    assert game.bonus_stage == 1



def test_echo_movable_objects_travel_continuously_between_authored_stops():
    puzzle = EchoPuzzle(2)
    device = next(item for item in puzzle.definition["devices"] if item["id"] == "foundry-west-weight")
    position = puzzle.movable_objects.positions[device["id"]]
    start_x = position["x"]
    player = Player(x=start_x - 16, y=position["y"] - 12, vx=180)
    for _ in range(10):
        position = puzzle.movable_objects.positions[device["id"]]
        player.x = position["x"] - player.width / 2
        player.y = position["y"] - player.height / 2
        puzzle.update(0.05, (player,), ())
    moved = puzzle.movable_objects.positions[device["id"]]["x"]
    assert start_x < moved < device["stops"][1]["x"]
    assert puzzle.states[device["id"]] == -1


def test_echo_light_route_uses_ray_geometry_and_platform_occlusion():
    puzzle = EchoPuzzle(5)
    puzzle.states["whiteout-mirror-a"] = 1
    puzzle._trace_light()
    assert "whiteout-prism-a" in puzzle.lit_receivers

    puzzle.light_obstacles = ({"x": 900, "y": 325, "w": 80, "h": 30},)
    puzzle._trace_light()
    assert "whiteout-prism-a" not in puzzle.lit_receivers
    assert puzzle.activate_projectile(1450, 340)
    assert puzzle.states["whiteout-prism-a"] is False


def test_echo_current_fields_combine_overlaps_with_a_bounded_result():
    puzzle = EchoPuzzle(1)
    puzzle.definition["currents"] = [
        {"x": 0, "y": 0, "w": 500, "h": 500, "vx": 220, "vy": 0},
        {"x": 0, "y": 0, "w": 500, "h": 500, "vx": 220, "vy": 0},
    ]
    player = Player(x=100, y=100)
    puzzle.update_currents(player)
    assert player.current_flow_x == 260
    assert player.current_flow_y == 0
    assert player.is_surfing_current is True



def test_echo_gravity_field_moves_pushable_objects_continuously():
    puzzle = EchoPuzzle(1)
    puzzle.states["tidal-vane"] = 1
    puzzle.states["tidal-gravity-anchor"] = 1
    start_x = puzzle.movable_objects.positions["tidal-gravity-pearl"]["x"]
    puzzle.update(0.05, (), ())
    moved_x = puzzle.movable_objects.positions["tidal-gravity-pearl"]["x"]
    assert start_x < moved_x < 1050
    assert puzzle.states["tidal-gravity-pearl"] == 0



def test_echo_guardian_targets_nearest_diver_and_projectiles_hit_either_player():
    encounter = EchoEncounter(2, (3300, 480, 1500, 210))
    player_one = Player(x=100, y=300)
    player_two = Player(x=4200, y=300)
    player_one.invulnerability_seconds = 0
    player_two.invulnerability_seconds = 0

    encounter.update(1 / 60, (player_one, player_two), [], 4800, 840)
    assert encounter.boss.bonus["history"][-1]["x"] == round(player_two.center_x)

    encounter.projectiles.append(BonusProjectile(
        player_two.center_x, player_two.center_y, 0, 0, 1, 0,
        (255, 255, 255), radius=8, ttl=1,
    ))
    hits = encounter.update(1 / 60, (player_one, player_two), [], 4800, 840)
    assert hits == [("Echo guardian projectile", player_two)]
    assert not encounter.projectiles


def test_echo_puzzle_required_progress_and_device_prerequisites_are_type_strict():
    puzzle = EchoPuzzle(1)
    puzzle.definition["required"] = [{"deviceId": "gate", "value": True}]
    puzzle.states["gate"] = 1

    assert puzzle.progress == (0, 1)
    assert not puzzle.completed
    assert not puzzle._requirements_met({
        "requiresDevices": [{"deviceId": "gate", "value": True}]
    })

    puzzle.states["gate"] = True
    assert puzzle.progress == (1, 1)
    assert puzzle.completed
    assert puzzle._requirements_met({
        "requiresDevices": [{"deviceId": "gate", "value": True}]
    })


def test_echo_plate_and_magnetic_field_gates_are_type_strict():
    puzzle = EchoPuzzle(1)
    puzzle.definition = {
        "devices": [{
            "id": "plate",
            "type": "plate",
            "linkedObject": "object",
            "target": True,
        }],
        "lightNetwork": {},
        "magneticFields": [{
            "id": "field",
            "when": {"deviceId": "object", "value": True},
        }],
    }
    puzzle.states = {"object": 1}

    puzzle._refresh_plates()
    assert puzzle.states["plate"] is False
    assert not puzzle._field_is_active("field")

    puzzle.states["object"] = True
    puzzle._refresh_plates()
    assert puzzle.states["plate"] is True
    assert puzzle._field_is_active("field")


def test_echo_current_device_and_phase_gates_are_type_strict():
    puzzle = EchoPuzzle(1)
    player = Player(x=100, y=100)
    puzzle.definition["currents"] = [{
        "x": 0, "y": 0, "w": 500, "h": 500, "vx": 100, "vy": 0,
        "when": {"deviceId": "switch", "value": True},
    }]
    puzzle.states["switch"] = 1

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.states["switch"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 100

    puzzle.definition["currents"] = [{
        "x": 0, "y": 0, "w": 500, "h": 500, "vx": 100, "vy": 0,
        "when": {"phaseId": "surge", "active": 1},
    }]
    puzzle.phase_active = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.definition["currents"][0]["when"]["active"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 100


def test_echo_puzzle_typed_state_matching_rejects_inverse_and_missing_values():
    puzzle = EchoPuzzle(1)
    puzzle.states["state"] = 0

    assert not puzzle._state_matches("state", False)
    assert not puzzle._state_matches("missing", False)

    puzzle.states["state"] = False
    assert puzzle._state_matches("state", False)



def test_echo_stage_adapters_reject_boolean_and_out_of_range_stage_ids():
    import pytest
    from orca_game.bonus_runtime import create_echo_world

    for stage in (True, 0, 9, 1.0, "1"):
        with pytest.raises(ValueError, match="integer from 1 through 8"):
            EchoPuzzle(stage)
        with pytest.raises(ValueError, match="integer from 1 through 8"):
            create_echo_world(stage)


def test_echo_puzzle_update_and_seedshot_reject_non_finite_inputs():
    import pytest

    puzzle = EchoPuzzle(1)
    with pytest.raises(ValueError, match="finite and non-negative"):
        puzzle.update(float("nan"))
    with pytest.raises(ValueError, match="finite and non-negative"):
        puzzle.update(True)
    with pytest.raises(ValueError, match="finite numbers"):
        puzzle.activate_projectile(float("inf"), 10)


def test_echo_encounter_rejects_invalid_stage_arena_difficulty_and_update_inputs():
    import pytest

    for stage, arena, difficulty in (
        (True, (0, 0, 100, 100), "easy"),
        (9, (0, 0, 100, 100), "easy"),
        (1, (0, 0, float("nan"), 100), "easy"),
        (1, (0, 0, 100, 100), "normal"),
    ):
        with pytest.raises(ValueError):
            EchoEncounter(stage, arena, difficulty)

    encounter = EchoEncounter(1, (0, 0, 1000, 210))
    player = Player(x=100, y=100)
    for delta in (True, -0.1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finite non-negative delta"):
            encounter.update(delta, player, [], 1000, 840)
    with pytest.raises(ValueError, match="positive world bounds"):
        encounter.update(0.1, player, [], 0, 840)


def test_echo_resume_rejects_impossible_defeat_phase_and_projectile_records():
    import copy

    encounter = EchoEncounter(1, (0, 0, 1000, 210))
    snapshot = encounter.resume_state()

    invalid = copy.deepcopy(snapshot)
    invalid["boss"]["defeated"] = True
    assert not encounter.validate_resume_state(invalid)

    invalid = copy.deepcopy(snapshot)
    invalid["boss"]["phase"] = 2
    assert not encounter.validate_resume_state(invalid)

    invalid = copy.deepcopy(snapshot)
    invalid["projectiles"] = [{
        "x": 10.0, "y": 10.0, "vx": 0.0, "vy": 0.0, "damage": 1,
        "gravity": 0.0, "colour": [255, 255, 255], "radius": 65.0,
        "ttl": 1.0, "alive": True,
    }]
    assert not encounter.validate_resume_state(invalid)

    invalid["projectiles"][0]["radius"] = 6.0
    invalid["projectiles"][0]["ttl"] = 31.0
    assert not encounter.validate_resume_state(invalid)
