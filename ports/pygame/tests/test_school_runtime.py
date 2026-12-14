from copy import deepcopy

import pytest

from orca_game.school_runtime import SchoolMemberRuntime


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


def test_authored_roster_and_safe_points_are_bounded_and_unique():
    with pytest.raises(ValueError):
        SchoolMemberRuntime(
            school_id="bad", members=[{"id": "a", "x": 1, "y": 1}, {"id": "a", "x": 2, "y": 2}],
            safe_points=[{"id": "p", "x": 1, "y": 1}], bounds=(0, 0, 10, 10), anchor={"x": 5, "y": 5},
        )
