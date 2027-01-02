"""Requirements referenced by this module: OG-ECOLOGY-005, OG-ECOLOGY-006."""

from copy import deepcopy

import pytest

from orca_game.school_runtime import AuthoredSchoolRuntime, SchoolMemberRuntime


def make_school():
    return SchoolMemberRuntime(
        school_id="reef-school",
        members=[{"id": "fish-b", "x": 20, "y": 20}, {"id": "fish-a", "x": 10, "y": 20}],
        safe_points=[
            {"id": "north", "x": 20, "y": 10},
            {"id": "south", "x": 20, "y": 40},
            {"id": "east", "x": 40, "y": 20},
        ],
        bounds=(0, 0, 100, 100), anchor={"x": 50, "y": 50},
    )


def test_scatter_assignments_are_stable_and_member_order_independent():
    school = make_school()
    destinations = school.scatter_school({"x": 10, "y": 20})
    assert set(destinations) == {"fish-a", "fish-b"}
    assert destinations["fish-a"]["id"] == "east"
    assert destinations["fish-b"]["id"] == "south"


def test_scatter_moves_members_with_bounds_and_collision():
    school = make_school()
    school.scatter_school({"x": 0, "y": 20})
    school.update(0.1, obstacles=((24, 0, 8, 100),))
    for member in school.members:
        assert 0 <= member["x"] <= 100
        assert 0 <= member["y"] <= 100
    assert school.members[0]["x"] <= 24


def test_renewed_threat_resets_scatter_hold_and_reformation_is_timed():
    school = make_school()
    school.scatter_school({"x": 0, "y": 0})
    school.update(0.1)
    remaining = school.scatter_remaining
    school.update(0.1, threat_present=True)
    assert school.state == "scattered"
    assert school.scatter_remaining >= remaining
    for _ in range(30):
        school.update(0.1)
    assert school.state in ("reforming", "schooling")
    for _ in range(20):
        school.update(0.1)
    assert school.state == "schooling"


def test_snapshot_restore_is_validated_and_atomic():
    school = make_school()
    school.scatter_school({"x": 0, "y": 0})
    school.update(0.1)
    school.processed_event_ids = ["capture-1"]
    saved = school.snapshot()
    restored = make_school()
    assert restored.restore(saved)
    assert restored.snapshot() == saved

    malformed = deepcopy(saved)
    malformed["members"][0]["x"] = 1000
    before = restored.snapshot()
    with pytest.raises(ValueError):
        restored.restore(malformed)
    assert restored.snapshot() == before

    malformed_ledger = deepcopy(saved)
    malformed_ledger["processed_event_ids"] = ["capture-1", "capture-1"]
    with pytest.raises(ValueError):
        restored.restore(malformed_ledger)
    assert restored.snapshot() == before


def test_snapshot_restore_rejects_unknown_top_level_fields_atomically():
    school = make_school()
    school.scatter_school({"x": 0, "y": 0})
    saved = school.snapshot()
    restored = make_school()
    restored.restore(saved)
    before = restored.snapshot()

    malformed = deepcopy(saved)
    malformed["unreviewed_extension"] = {"enabled": True}
    with pytest.raises(ValueError, match="invalid school runtime snapshot"):
        restored.restore(malformed)

    assert restored.snapshot() == before


def test_snapshot_restore_accepts_legacy_omission_of_processed_event_ids():
    school = make_school()
    saved = school.snapshot()
    saved.pop("processed_event_ids")
    restored = make_school()

    assert restored.restore(saved)
    assert restored.processed_event_ids == []


def test_authored_roster_and_safe_points_are_bounded_and_unique():
    with pytest.raises(ValueError):
        SchoolMemberRuntime(
            school_id="bad", members=[{"id": "a", "x": 1, "y": 1}, {"id": "a", "x": 2, "y": 2}],
            safe_points=[{"id": "p", "x": 1, "y": 1}], bounds=(0, 0, 10, 10), anchor={"x": 5, "y": 5},
        )



@pytest.mark.parametrize(("factory", "first_target"), [
    (lambda: AuthoredSchoolRuntime.for_campaign_level(1), (620.0, 326.0)),
    (lambda: AuthoredSchoolRuntime.for_campaign_level(3), (820.0, 205.0)),
    (lambda: AuthoredSchoolRuntime.for_echo_stage(1), (650.0, 345.0)),
    (lambda: AuthoredSchoolRuntime.for_echo_stage(4), (620.0, 340.0)),
])
def test_authored_school_actors_follow_their_source_device_or_route(factory, first_target):
    school = factory()
    assert school is not None
    if school.follow_device:
        states = {school.follow_device: False}
        school.update(0.1, states, ())
        assert (school.x, school.y) == pytest.approx((first_target[0], first_target[1]))
        states[school.follow_device] = True
        diver = type("Diver", (), {
            "x": 500.0, "y": 260.0, "width": 66.0, "height": 43.0, "facing": 1,
        })()
        school.update(0.1, states, (diver,))
        assert school.x < first_target[0]
    else:
        start = (school.x, school.y)
        school.update(0.1, {}, ())
        assert school.x > start[0]
        assert school.y > start[1]


@pytest.mark.parametrize("factory", [
    lambda: AuthoredSchoolRuntime.for_campaign_level(1),
    lambda: AuthoredSchoolRuntime.for_campaign_level(3),
    lambda: AuthoredSchoolRuntime.for_echo_stage(1),
    lambda: AuthoredSchoolRuntime.for_echo_stage(4),
])
def test_authored_school_resume_validation_and_restore_are_bounded(factory):
    source = factory()
    assert source is not None
    source.x += 12.5
    source.y += 8.0
    saved = source.resume_state()
    restored = factory()
    assert restored.validate_resume_state(saved)
    assert restored.restore_resume_state(saved)
    assert restored.resume_state() == saved

    malformed = deepcopy(saved)
    malformed["school_id"] = "wrong-school"
    assert not restored.validate_resume_state(malformed)
    malformed = deepcopy(saved)
    malformed["x"] = 9000.0
    assert not restored.validate_resume_state(malformed)


@pytest.mark.parametrize("delta", [0.5, 1.0, 13.9])
def test_authored_school_clamps_large_update_deltas_instead_of_rejecting_them(delta):
    large_step = AuthoredSchoolRuntime.for_echo_stage(1)
    bounded_step = AuthoredSchoolRuntime.for_echo_stage(1)
    assert large_step is not None and bounded_step is not None

    large_step.update(delta, {}, ())
    bounded_step.update(0.1, {}, ())

    assert large_step.resume_state() == bounded_step.resume_state()


@pytest.mark.parametrize("delta", [-0.01, float("nan"), float("inf")])
def test_authored_school_rejects_negative_or_non_finite_update_deltas(delta):
    school = AuthoredSchoolRuntime.for_campaign_level(1)
    assert school is not None
    with pytest.raises(ValueError, match="invalid authored school timestep"):
        school.update(delta, {}, ())


def test_scatter_destinations_exclude_blocked_points_and_routes():
    school = make_school()
    destinations = school.scatter_school(
        {"x": 0, "y": 20}, obstacles=((24, 0, 8, 100),),
    )
    assert {item["id"] for item in destinations.values()} == {"north", "south"}
    assert all(item["x"] < 24 for item in destinations.values())


def test_scatter_rejects_too_few_unobstructed_destinations_atomically():
    school = make_school()
    before = school.snapshot()
    with pytest.raises(ValueError, match="unobstructed safe points"):
        school.scatter_school(
            {"x": 0, "y": 20},
            obstacles=((0, 0, 100, 100),),
        )
    assert school.snapshot() == before


def test_scatter_routes_are_matched_per_member_across_separating_obstacles():
    from orca_game.predator_prey import plan_school_scatter_destinations

    members = [
        {"id": "left-fish", "x": 1, "y": 1},
        {"id": "right-fish", "x": 9, "y": 9},
    ]
    safe_points = [
        {"id": "left-safe", "x": 2, "y": 2},
        {"id": "right-safe", "x": 8, "y": 8},
    ]
    result = plan_school_scatter_destinations(
        members=members,
        safe_points=safe_points,
        threat={"x": 0, "y": 0},
        obstacles=((5, 0, 1, 10),),
    )
    assert [(item["member_id"], item["destination_id"]) for item in result] == [
        ("left-fish", "left-safe"),
        ("right-fish", "right-safe"),
    ]
