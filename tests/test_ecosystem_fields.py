import math
import pytest

from orca_game.ecosystem_fields import FieldSpec, FieldTarget, evaluate_fields
from orca_game.puzzle import LevelTwoPuzzle, REQUIRED_LEVEL_TWO
from orca_game.models import Player
from orca_game.world import create_campaign_level


def field(id="a", type="attract", **changes):
    data = {
        "id": id, "type": type, "center": [0, 0], "radius": 10,
        "strength": 100, "falloff": "linear", "targets": ["attractible"],
    }
    data.update(changes)
    return FieldSpec.from_mapping(data)


def target(**changes):
    values = {"id": "fish", "x": 5.0, "y": 0.0, "tags": frozenset({"attractible"})}
    values.update(changes)
    return FieldTarget(**values)


def test_linear_attraction_uses_world_distance_and_falloff():
    result = evaluate_fields([field()], [target()])
    assert result["fish"] == pytest.approx((-50.0, 0.0))


def test_smoothstep_and_constant_falloff():
    smooth = field(falloff="smoothstep")
    constant = field(falloff="constant")
    assert evaluate_fields([smooth], [target()])["fish"] == pytest.approx((-50.0, 0.0))
    assert evaluate_fields([constant], [target()])["fish"] == pytest.approx((-100.0, 0.0))


def test_exact_radius_and_field_center_have_zero_direction():
    assert evaluate_fields([field()], [target(x=10)])["fish"] == (0.0, 0.0)
    assert evaluate_fields([field()], [target(x=0)])["fish"] == (0.0, 0.0)


def test_repel_and_lure_direction_and_lure_activation():
    repel = field(type="repel", targets=["repellible"])
    repelled = target(tags=frozenset({"repellible"}))
    assert evaluate_fields([repel], [repelled])["fish"] == pytest.approx((50.0, 0.0))
    lure = field(type="lure", targets=["lureable"])
    lured = target(tags=frozenset({"lureable"}), lure_active=False)
    assert evaluate_fields([lure], [lured])["fish"] == (0.0, 0.0)
    active = FieldTarget(lured.id, lured.x, lured.y, lured.tags, True)
    assert evaluate_fields([lure], [active])["fish"] == pytest.approx((-50.0, 0.0))


def test_flee_light_requires_active_source_and_honors_occlusion():
    light = field(type="flee_light", targets=["flee_light"], source_id="lamp",
                  occlusion="solid_geometry")
    shy = target(tags=frozenset({"flee_light"}))
    assert evaluate_fields([light], [shy])["fish"] == (0.0, 0.0)
    assert evaluate_fields([light], [shy], source_states={"lamp": True},
                           occluders=[(2, -1, 1, 2)])["fish"] == (0.0, 0.0)
    assert evaluate_fields([light], [shy], source_states={"lamp": True})["fish"] == pytest.approx((50.0, 0.0))


@pytest.mark.parametrize(("field_type", "target_tag"), [
    ("attract", "attractible"),
    ("repel", "repellible"),
    ("lure", "lureable"),
])
def test_solid_geometry_occlusion_is_rejected_for_non_light_fields(field_type, target_tag):
    with pytest.raises(ValueError, match="only supported for flee_light"):
        field(type=field_type, targets=[target_tag], occlusion="solid_geometry")


def test_field_immunity_empty_targets_and_disabled_sources_are_inert():
    immune = target(tags=frozenset({"attractible", "field_immune"}))
    assert evaluate_fields([field()], [immune])["fish"] == (0.0, 0.0)
    assert evaluate_fields([field(targets=["repellible"])], [target()])["fish"] == (0.0, 0.0)
    disabled = field(enabled=False)
    assert evaluate_fields([disabled], [target()])["fish"] == (0.0, 0.0)


def test_multiple_fields_sum_deterministically_and_clamp_total():
    left = field("a", strength=100)
    right = field("b", center=[10, 5], strength=100)
    a = evaluate_fields([left, right], [target()], max_total_acceleration=30)
    b = evaluate_fields([right, left], [target()], max_total_acceleration=30)
    assert a == b
    assert math.hypot(*a["fish"]) == pytest.approx(30)


@pytest.mark.parametrize("data", [
    {"id": "bad", "type": "attract", "center": [0, 0], "radius": 0,
     "strength": 1, "targets": ["attractible"]},
    {"id": "bad", "type": "attract", "center": [0, 0], "radius": 2,
     "strength": float("nan"), "targets": ["attractible"]},
    {"id": "bad", "type": "unknown", "center": [0, 0], "radius": 2,
     "strength": 1, "targets": ["attractible"]},
    {"id": "bad", "type": "attract", "center": [0, 0], "radius": 2,
     "strength": 1, "targets": ["not-a-tag"]},
])
def test_invalid_authored_fields_fail_closed(data):
    with pytest.raises(ValueError):
        FieldSpec.from_mapping(data)


def test_duplicate_ids_and_non_boolean_source_states_are_rejected():
    spec = field()
    with pytest.raises(ValueError):
        evaluate_fields([spec, spec], [target()])
    light = field(type="flee_light", targets=["flee_light"], source_id="lamp")
    with pytest.raises(ValueError):
        evaluate_fields([light], [target(tags=frozenset({"flee_light"}))],
                        source_states={"lamp": 1})


def test_malformed_numeric_types_target_tags_and_occluders_are_rejected():
    with pytest.raises(ValueError):
        FieldSpec.from_mapping({
            "id": "bad", "type": "attract", "center": [0, 0],
            "radius": "10", "strength": 1, "targets": ["attractible"]
        })
    with pytest.raises(ValueError):
        FieldSpec.from_mapping({
            "id": "bad", "type": "attract", "center": [0, 0],
            "radius": 10, "strength": 1, "targets": ["attractible"], "enabled": 1
        })
    with pytest.raises(ValueError):
        evaluate_fields([field()], [target(tags=frozenset({"not-a-response-tag"}))])
    with pytest.raises(ValueError):
        evaluate_fields([field()], [target()], occluders=[(0, 0, float("inf"), 2)])

    with pytest.raises(ValueError):
        FieldSpec.from_mapping({
            "id": "bad", "type": "attract", "center": [0, 0],
            "radius": 10, "strength": 1, "targets": ["attractible", "attractible"]
        })


def test_flee_light_puzzle_fixture_switch_occlusion_recovery_and_solo_plate():
    light = FieldSpec.from_mapping({
        "id": "fixture-lamp", "type": "flee_light", "center": [100, 100],
        "radius": 300, "strength": 80, "falloff": "constant",
        "targets": ["flee_light"], "source_id": "lamp_switch",
        "occlusion": "solid_geometry",
    })
    creature = FieldTarget("light-shy-creature", 250, 100, frozenset({"flee_light"}))

    def influence(x, y, lamp_on, walls=()):
        target_at = FieldTarget(creature.id, x, y, creature.tags)
        return evaluate_fields([light], [target_at],
                               source_states={"lamp_switch": lamp_on},
                               occluders=walls)[creature.id]

    wall = [(180, 60, 24, 80)]
    assert influence(250, 100, False) == (0.0, 0.0)
    assert influence(250, 100, True, wall) == (0.0, 0.0)
    assert influence(250, 100, True) == pytest.approx((80.0, 0.0))

    # Recovery restores the authored creature start; field influence is
    # recomputed from current switch/geometry state, never serialized.
    assert influence(150, 100, True) == pytest.approx((80.0, 0.0))

    plate = (430.0, 100.0, 28.0)
    def creature_latches(x, y, tags):
        return "flee_light" in tags and math.hypot(x - plate[0], y - plate[1]) <= plate[2]

    assert creature_latches(430, 100, {"flee_light"})
    assert not creature_latches(430, 100, {"player"})


def test_level_two_flee_light_changes_school_steering_and_solid_geometry_casts_shadow():
    def step(lamp_on, walls=(), school_y=420.0):
        puzzle = LevelTwoPuzzle()
        for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate", "hollow-anemone"):
            puzzle.states[device_id] = True
        puzzle.states["garden-flee-lamp"] = lamp_on
        puzzle.school_x, puzzle.school_y = 3400.0, school_y
        puzzle.update(0.1, collision_rects=walls)
        return puzzle.school_x

    lamp_off = step(False)
    lamp_on = step(True)
    baffle = next(
        platform for platform in create_campaign_level(2).platforms
        if platform.id == "garden-flee-light-baffle"
    )
    lamp_off_in_shadow_lane = step(False, (), 300.0)
    shadowed = step(True, ((baffle.x, baffle.y, baffle.width, baffle.height),), 300.0)
    assert lamp_on > lamp_off, "an exposed school receives flee-light acceleration away from the lamp"
    assert shadowed == pytest.approx(lamp_off_in_shadow_lane), (
        "a solid wall blocks the light field without blocking the school movement path"
    )

def test_level_two_creature_only_plate_requires_half_second_of_school_dwell():
    player = Player(x=3685, y=398)

    # A diver standing on the hidden plate cannot activate its creature-only sensor.
    player_only = LevelTwoPuzzle()
    player_only.school_x, player_only.school_y = 3400.0, 420.0
    player_only.update(0.1, player)
    assert player_only.states["garden-ecosystem-plate"] is False

    # The school can be held over the plate by its existing whistle-follow behavior.
    puzzle = LevelTwoPuzzle()
    puzzle.school_x, puzzle.school_y = 3650.0, 420.0
    puzzle.school_follow_seconds = 1.0
    for _ in range(4):
        puzzle.update(0.1, player)
    assert puzzle.states["garden-ecosystem-plate"] is False
    assert puzzle.school_plate_seconds == pytest.approx(0.4)

    puzzle.update(0.1, player)
    assert puzzle.states["garden-ecosystem-plate"] is True
    assert puzzle.school_plate_seconds >= 0.5


def test_level_two_authors_optional_switch_gated_flee_light_field():
    puzzle = LevelTwoPuzzle()
    lamp = next(device for device in puzzle.devices if device.id == "garden-flee-lamp")
    light = next(field for field in puzzle.ecosystem_fields if field.id == "garden-flee-lamp-field")
    assert lamp.label == "Switch the garden flee-light lamp"
    assert puzzle.states["garden-flee-lamp"] is False
    assert light.type == "flee_light"
    assert light.source_id == "garden-flee-lamp"
    assert light.occlusion == "solid_geometry"
    assert "flee_light" in puzzle.school_response_tags
    assert "garden-flee-lamp" not in REQUIRED_LEVEL_TWO
    player = Player(x=3087, y=278)
    puzzle.interact(player)
    assert puzzle.states["garden-flee-lamp"] is True
    puzzle.interact(player)
    assert puzzle.states["garden-flee-lamp"] is False


def test_level_two_authors_solid_flee_light_occluder_in_world_geometry():
    baffle = next(
        platform for platform in create_campaign_level(2).platforms
        if platform.id == "garden-flee-light-baffle"
    )
    assert (baffle.x, baffle.y, baffle.width, baffle.height) == (3350, 330, 20, 26)
    assert baffle.one_way is False



def test_generic_movable_objects_receive_source_gated_ecosystem_field_acceleration():
    from orca_game.ecosystem_fields import FieldSpec
    from orca_game.movable_objects import MovableObjectSet, ObjectSpec

    shell = ObjectSpec(
        "field-shell", 30, 24, (40, 300, 70, 130), ((260, 100),),
        field_response_tags=frozenset({"attractible"}),
    )
    field = FieldSpec.from_mapping({
        "id": "shell-attractor", "type": "attract", "center": (100, 100),
        "radius": 220, "strength": 180, "falloff": "linear",
        "targets": ("attractible",), "source_id": "field-switch",
        "max_acceleration": 180,
    })
    inactive = MovableObjectSet((shell,))
    active = MovableObjectSet((shell,))
    inactive.step(0.05, (), {}, ecosystem_fields=(field,), source_states={"field-switch": False})
    active.step(0.05, (), {}, ecosystem_fields=(field,), source_states={"field-switch": True})
    assert inactive.x("field-shell") == 260
    assert active.x("field-shell") < 260
    assert active.x("field-shell") >= 40



def test_numeric_polarity_and_cradle_condition_gate_shared_movable_object_fields():
    from orca_game.movable_objects import MovableObjectSet, ObjectSpec

    core = ObjectSpec(
        "magnetic-core", 54, 42, (1750, 2350, 300, 420), ((2200, 350),),
        field_response_tags=frozenset({"attractible", "repellible"}),
    )
    attract = FieldSpec.from_mapping({
        "id": "west-attractor", "type": "attract", "center": (1800, 350),
        "radius": 650, "strength": 900, "falloff": "linear",
        "targets": ("attractible",), "source_id": "west-coil", "source_value": 1,
        "when": {"deviceId": "west-cradle", "value": False},
    })
    repel = FieldSpec.from_mapping({
        "id": "east-repeller", "type": "repel", "center": (1450, 350),
        "radius": 1200, "strength": 900, "falloff": "linear",
        "targets": ("repellible",), "source_id": "east-coil", "source_value": 2,
        "when": {"deviceId": "west-cradle", "value": True},
    })

    attracted = MovableObjectSet((core,))
    attracted.step(0.05, (), {}, ecosystem_fields=(attract,),
                   source_states={"west-coil": 1, "west-cradle": False})
    assert attracted.x("magnetic-core") < 2200

    repelled = MovableObjectSet((core,))
    repelled.step(0.05, (), {}, ecosystem_fields=(repel,),
                  source_states={"east-coil": 2, "west-cradle": True})
    assert repelled.x("magnetic-core") > 2200

    inert = MovableObjectSet((core,))
    inert.step(0.05, (), {}, ecosystem_fields=(repel,),
               source_states={"east-coil": 1, "west-cradle": True})
    assert inert.x("magnetic-core") == 2200



def test_tagged_movable_object_combines_competing_fields_independent_of_order():
    from orca_game.movable_objects import MovableObjectSet, ObjectSpec

    core = ObjectSpec(
        "field-core", 30, 24, (40, 300, 70, 130), ((260, 100),),
        field_response_tags=frozenset({"attractible"}),
    )
    west = field(
        "west-well", center=[100, 100], radius=300, strength=180,
        targets=["attractible"],
    )
    east = field(
        "east-well", center=[420, 100], radius=300, strength=180,
        targets=["attractible"],
    )
    forward = MovableObjectSet((core,))
    reverse = MovableObjectSet((core,))

    forward.apply_ecosystem_fields(0.05, (west, east), {})
    reverse.apply_ecosystem_fields(0.05, (east, west), {})

    assert forward.x("field-core") == pytest.approx(260)
    assert reverse.x("field-core") == pytest.approx(forward.x("field-core"))

    single = MovableObjectSet((core,))
    single.apply_ecosystem_fields(0.05, (west,), {})
    assert single.x("field-core") < 260


def test_tagged_movable_object_flee_light_is_occluded_by_solid_geometry():
    from orca_game.movable_objects import MovableObjectSet, ObjectSpec

    shell = ObjectSpec(
        "light-shy-shell", 30, 24, (40, 340, 70, 130), ((260, 100),),
        field_response_tags=frozenset({"flee_light"}),
    )
    light = field(
        "garden-light", type="flee_light", center=[100, 100],
        radius=300, strength=180, targets=["flee_light"],
        source_id="garden-lamp", occlusion="solid_geometry",
    )
    exposed = MovableObjectSet((shell,))
    shadowed = MovableObjectSet((shell,))
    source = {"garden-lamp": True}

    exposed.apply_ecosystem_fields(0.05, (light,), source)
    shadowed.apply_ecosystem_fields(
        0.05, (light,), source, solids=((180, 60, 24, 80, False),),
    )

    assert exposed.x("light-shy-shell") > 260
    assert shadowed.x("light-shy-shell") == pytest.approx(260)


def test_lure_and_flee_light_combine_with_response_tags_and_occlusion():
    lure = field(
        "whistle-lure", type="lure", center=[0, 0], radius=20,
        strength=100, targets=["lureable"],
    )
    light = field(
        "garden-light", type="flee_light", center=[0, 0], radius=20,
        strength=100, targets=["flee_light"], source_id="lamp",
        occlusion="solid_geometry",
    )
    responsive = target(
        x=10, tags=frozenset({"lureable", "flee_light"}), lure_active=True,
    )
    source_states = {"lamp": True}

    # Equal, opposing influences cancel when the creature can see the lamp.
    combined = evaluate_fields(
        (lure, light), (responsive,), source_states=source_states,
    )
    assert combined["fish"] == pytest.approx((0.0, 0.0))

    # A wall removes only the light influence; the active lure still applies.
    shadowed = evaluate_fields(
        (lure, light), (responsive,), source_states=source_states,
        occluders=((4, -2, 2, 4),),
    )
    assert shadowed["fish"] == pytest.approx((-50.0, 0.0))

    # A creature without the flee-light response tag is unaffected by the lamp.
    lure_only = target(
        x=10, tags=frozenset({"lureable"}), lure_active=True,
    )
    filtered = evaluate_fields(
        (lure, light), (lure_only,), source_states=source_states,
    )
    assert filtered["fish"] == pytest.approx((-50.0, 0.0))

    # The whistle/call response is transient: without it, the lure is inert.
    not_following = FieldTarget(
        responsive.id, responsive.x, responsive.y, responsive.tags, False,
    )
    inactive_lure = evaluate_fields(
        (lure, light), (not_following,), source_states=source_states,
    )
    assert inactive_lure["fish"] == pytest.approx((50.0, 0.0))


def test_tagged_movable_object_combines_attraction_and_occluded_flee_light():
    from orca_game.movable_objects import MovableObjectSet, ObjectSpec

    core = ObjectSpec(
        "field-core", 30, 24, (40, 340, 70, 130), ((260, 100),),
        field_response_tags=frozenset({"attractible", "flee_light"}),
    )
    attractor = field(
        "core-attractor", type="attract", center=[100, 100],
        radius=300, strength=180, targets=["attractible"],
    )
    light = field(
        "core-light", type="flee_light", center=[100, 100],
        radius=300, strength=180, targets=["flee_light"],
        source_id="core-lamp", occlusion="solid_geometry",
    )
    source_states = {"core-lamp": True}

    exposed = MovableObjectSet((core,))
    exposed.apply_ecosystem_fields(
        0.05, (attractor, light), source_states,
    )
    assert exposed.x("field-core") == pytest.approx(260.0)

    shadowed = MovableObjectSet((core,))
    shadowed.apply_ecosystem_fields(
        0.05, (attractor, light), source_states,
        solids=((180, 60, 24, 80, False),),
    )
    assert shadowed.x("field-core") < 260.0


def test_lure_and_attraction_compose_deterministically_and_filter_response_tags():
    attraction = field(
        "garden-attractor", center=[430, 540], radius=500, strength=900,
        falloff="linear", targets=["attractible"],
    )
    lure = field(
        "garden-whistle-lure", type="lure", center=[430, 100],
        radius=500, strength=900, falloff="linear", targets=["lureable"],
    )
    combined = evaluate_fields(
        [lure, attraction],
        [target(x=430, y=320, tags=frozenset({"attractible", "lureable"}),
                lure_active=True)],
    )["fish"]
    reversed_order = evaluate_fields(
        [attraction, lure],
        [target(x=430, y=320, tags=frozenset({"attractible", "lureable"}),
                lure_active=True)],
    )["fish"]
    without_lure_tag = evaluate_fields(
        [lure, attraction],
        [target(x=430, y=320, tags=frozenset({"attractible"}), lure_active=True)],
    )["fish"]
    inactive_lure = evaluate_fields(
        [lure, attraction],
        [target(x=430, y=320, tags=frozenset({"attractible", "lureable"}),
                lure_active=False)],
    )["fish"]

    assert combined == pytest.approx((0.0, 0.0))
    assert reversed_order == pytest.approx(combined)
    assert without_lure_tag == pytest.approx((0.0, 504.0))
    assert inactive_lure == pytest.approx((0.0, 504.0))
