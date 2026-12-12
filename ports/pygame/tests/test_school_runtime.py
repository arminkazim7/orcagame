from __future__ import annotations

import pytest

from orca_game.school_runtime import SchoolMemberRuntime


def runtime():
    return SchoolMemberRuntime(
        school_id="reef-school",
        members=[
            {"id": "fish-a", "x": 20, "y": 20},
            {"id": "fish-b", "x": 30, "y": 20},
        ],
        safe_points=[
            {"id": "safe-east", "x": 90, "y": 20},
            {"id": "safe-west", "x": 10, "y": 80},
        ],
        bounds=(0, 0, 100, 100),
        home_positions={
            "fish-a": {"x": 20, "y": 20},
            "fish-b": {"x": 30, "y": 20},
        },
        scatter_seconds=0.5,
        reform_seconds=0.5,
        move_speed=100,
    )


def test_scatter_assignments_are_stable_and_members_move_toward_safe_points():
    school = runtime()
    assignments = school.scatter({"x": 50, "y": 50})
    assert assignments["fish-a"]["destination_id"] == "safe-east"
    assert assignments["fish-b"]["destination_id"] == "safe-west"

    before = {member["id"]: member["x"] for member in school.members}
    school.update(0.1, threat_present=True)
    after = {member["id"]: member["x"] for member in school.members}
    assert after["fish-a"] > before["fish-a"]
    assert after["fish-b"] < before["fish-b"]


def test_scatter_hold_renews_and_reformation_returns_members_home():
    school = runtime()
    school.scatter({"x": 50, "y": 50})
    school.update(0.25, threat_present=True)
    school.update(0.25, threat_present=True)
    assert school.state == "scattered"
    assert school.scatter_remaining == pytest.approx(0.5)

    school.update(0.25, threat_present=False)
    school.update(0.25, threat_present=False)
    assert school.state == "reforming"
    for _ in range(12):
        school.update(0.1, threat_present=False)
    assert school.state == "schooling"
    assert school.assignments == {}
    assert school.members[0]["x"] == pytest.approx(20)
    assert school.members[1]["x"] == pytest.approx(30)


def test_solid_obstacle_blocks_member_motion_without_leaving_bounds():
    school = runtime()
    school.scatter({"x": 50, "y": 50})
    school.update(0.1, threat_present=True, obstacles=[(40, 0, 10, 100)])
    assert all(0 <= member["x"] <= 100 for member in school.members)
    # The eastbound member cannot cross the full-height obstacle.
    assert school.members[0]["x"] == pytest.approx(20)


def test_school_snapshot_round_trip_and_legacy_authored_roster_defaults():
    school = runtime()
    school.scatter({"x": 50, "y": 50})
    school.update(0.1, threat_present=True)
    snapshot = school.snapshot()

    restored = runtime()
    assert restored.restore(snapshot)
    assert restored.snapshot() == snapshot

    with pytest.raises(ValueError, match="destination"):
        restored.validate_snapshot({**snapshot, "assignments": {}})


def test_school_snapshot_rejects_unknown_member_and_unbounded_coordinates():
    school = runtime()
    snapshot = school.snapshot()
    bad_roster = {**snapshot, "members": [{"id": "intruder", "x": 1, "y": 1}]}
    with pytest.raises(ValueError, match="members"):
        school.validate_snapshot(bad_roster)

    bad_position = {**snapshot, "members": [
        {"id": "fish-a", "x": 101, "y": 20},
        {"id": "fish-b", "x": 30, "y": 20},
    ]}
    with pytest.raises(ValueError, match="bounds"):
        school.validate_snapshot(bad_position)


def test_authored_school_definition_rejects_duplicate_ids_and_out_of_bounds_points():
    with pytest.raises(ValueError, match="unique"):
        SchoolMemberRuntime(
            school_id="reef-school",
            members=[{"id": "fish-a", "x": 20, "y": 20},
                     {"id": "fish-a", "x": 30, "y": 20}],
            safe_points=[{"id": "a", "x": 10, "y": 10},
                         {"id": "b", "x": 90, "y": 90}],
            bounds=(0, 0, 100, 100),
        )
    with pytest.raises(ValueError, match="inside bounds"):
        SchoolMemberRuntime(
            school_id="reef-school",
            members=[{"id": "fish-a", "x": 20, "y": 20}],
            safe_points=[{"id": "a", "x": 110, "y": 10}],
            bounds=(0, 0, 100, 100),
        )
