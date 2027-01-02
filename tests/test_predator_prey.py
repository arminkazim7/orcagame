"""Requirements referenced by this module: OG-ECOLOGY-001, OG-ECOLOGY-002, OG-ECOLOGY-003, OG-ECOLOGY-004, OG-ECOLOGY-006."""

import math
from dataclasses import replace

import pytest

from orca_game.ecosystem_fields import FieldSpec

from orca_game.predator_prey import (
    create_species_registry, create_hunt_relationships, select_prey_target,
    step_predator_prey_steering, assign_hunt_ownership, step_owned_hunt,
    step_predator_prey_frame, commit_predator_prey_frame, step_prey_lifecycle_recovery,
    step_prey_recovery_grace, resolve_hunt_outcome,
)


def species():
    return create_species_registry((
        {
            "species_id": "reef-hunter", "ecosystem_role": "predator",
            "behavior_tags": ("hunts",), "perception_radius": 300,
            "cruise_speed": 70, "pursuit_speed": 130, "escape_speed": 0,
            "turn_rate": 2.4, "capture_radius": 24, "cooldown_seconds": 3,
        },
        {
            "species_id": "silver-minnow", "ecosystem_role": "prey",
            "behavior_tags": ("evades", "schooling", "refuge_seeking"), "perception_radius": 100,
            "cruise_speed": 55, "pursuit_speed": 0, "escape_speed": 105,
            "turn_rate": 2.8, "capture_radius": 8, "cooldown_seconds": 1,
        },
        {
            "species_id": "reef-grazer", "ecosystem_role": "neutral",
            "behavior_tags": (), "perception_radius": 80,
            "cruise_speed": 40, "pursuit_speed": 0, "escape_speed": 0,
            "turn_rate": 1, "capture_radius": 0, "cooldown_seconds": 0,
        },
    ))


def relationships(registry):
    return create_hunt_relationships(({
        "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "outcome": "scatter",
        "prey_recovery": "return_to_school", "max_active_hunts": 1,
    },), registry)


def actor(actor_id, species_id, x, y, **extra):
    return {
        "id": actor_id, "species_id": species_id, "x": x, "y": y,
        "active": True, "protected": False, **extra,
    }


def test_hunt_ownership_is_exclusive_deterministic_and_preserves_valid_assignments():
    candidates = (
        {"predator_id": "p1", "relationship_id": "r", "target_id": "a", "distance_squared": 25},
        {"predator_id": "p1", "relationship_id": "r", "target_id": "b", "distance_squared": 100},
        {"predator_id": "p2", "relationship_id": "r", "target_id": "a", "distance_squared": 1},
        {"predator_id": "p2", "relationship_id": "r", "target_id": "b", "distance_squared": 36},
    )
    fresh = assign_hunt_ownership(candidates)
    assert [(item.predator_id, item.relationship_id, item.target_id) for item in fresh] == [
        ("p1", "r", "b"), ("p2", "r", "a"),
    ]
    retained = assign_hunt_ownership(
        candidates, ({"predator_id": "p1", "relationship_id": "r", "target_id": "a"},),
    )
    assert [(item.predator_id, item.target_id) for item in retained] == [
        ("p1", "a"), ("p2", "b"),
    ]
    constrained = (
        {"predator_id": "p1", "relationship_id": "r", "target_id": "a", "distance_squared": 1},
        {"predator_id": "p1", "relationship_id": "r", "target_id": "b", "distance_squared": 2},
        {"predator_id": "p2", "relationship_id": "r", "target_id": "a", "distance_squared": 1},
    )
    assert [(item.predator_id, item.target_id) for item in assign_hunt_ownership(constrained)] == [
        ("p1", "b"), ("p2", "a"),
    ]
    with pytest.raises(ValueError, match="finite non-negative distance_squared"):
        assign_hunt_ownership(({
            "predator_id": "p", "relationship_id": "r", "target_id": "a",
            "distance_squared": -1,
        },))


def test_species_records_reject_duplicates_unknown_tags_and_unbounded_capture_radius():
    valid = {
        "species_id": "minnow", "ecosystem_role": "prey", "behavior_tags": ("evades",),
        "perception_radius": 100, "cruise_speed": 40, "pursuit_speed": 0,
        "escape_speed": 80, "turn_rate": 2, "capture_radius": 8, "cooldown_seconds": 1,
    }
    with pytest.raises(ValueError, match="duplicate species_id"):
        create_species_registry((valid, valid))
    with pytest.raises(ValueError, match="known behavior tags"):
        create_species_registry(({**valid, "behavior_tags": ("hunts-anything",)},))
    with pytest.raises(ValueError, match="configured maximum"):
        create_species_registry(({**valid, "capture_radius": 129},))
    with pytest.raises(ValueError, match="finite and non-negative"):
        create_species_registry(({**valid, "pursuit_speed": float("inf")},))


def test_relationships_require_explicit_directed_permission_between_compatible_species():
    registry = species()
    with pytest.raises(ValueError, match="unknown species"):
        create_hunt_relationships(({
            "id": "unknown", "predator_species": "missing", "prey_species": "silver-minnow",
            "outcome": "scatter", "prey_recovery": "return_to_school",
        },), registry)
    with pytest.raises(ValueError, match="self-predation"):
        create_hunt_relationships(({
            "id": "self", "predator_species": "reef-hunter", "prey_species": "reef-hunter",
            "outcome": "scatter", "prey_recovery": "return_to_school",
        },), registry)
    with pytest.raises(ValueError, match="valid outcome"):
        create_hunt_relationships(({
            "id": "bad-outcome", "predator_species": "reef-hunter", "prey_species": "silver-minnow",
            "outcome": "eat", "prey_recovery": "return_to_school",
        },), registry)
    duplicate = {
        "id": "same", "predator_species": "reef-hunter", "prey_species": "silver-minnow",
        "outcome": "scatter", "prey_recovery": "return_to_school",
    }
    with pytest.raises(ValueError, match="duplicate relationship id"):
        create_hunt_relationships((duplicate, duplicate), registry)
    assert relationships(registry)[0].enabled is True


def test_selection_requires_explicit_relationship_and_uses_stable_nearest_tie_break():
    registry = species()
    links = relationships(registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    near = actor("minnow-z", "silver-minnow", 160, 100)
    tied = actor("minnow-a", "silver-minnow", 100, 160)
    distant = actor("minnow-far", "silver-minnow", 350, 100)
    result = select_prey_target(hunter, (near, distant, tied), registry, links)
    assert (result.relationship_id, result.target_id, result.distance_squared) == (
        "reef-hunter-minnow", "minnow-a", 3600,
    )
    assert select_prey_target(hunter, (near,), registry, ()) is None
    assert select_prey_target(
        hunter, (actor("grazer", "reef-grazer", 120, 100),), registry, links,
    ) is None


def test_selection_excludes_protected_inactive_unhuntable_claimed_and_occluded_prey():
    registry = species()
    links = relationships(registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    prey = (
        actor("protected", "silver-minnow", 120, 100, protected=True),
        actor("inactive", "silver-minnow", 130, 100, active=False),
        actor("unhuntable", "silver-minnow", 140, 100, huntable=False),
        actor("blocked", "silver-minnow", 180, 100),
        actor("far", "silver-minnow", 450, 100),
    )
    assert select_prey_target(
        hunter, prey, registry, links, occluders=((145, 80, 10, 40),),
    ) is None
    blocked = prey[-1]
    assert select_prey_target(
        hunter, (blocked,), registry, links, claimed_prey_ids=("blocked",),
    ) is None
    assert select_prey_target(
        hunter, (blocked,), registry, links,
        active_hunts_by_relationship={"reef-hunter-minnow": 1},
    ) is None


def test_group_threshold_and_solid_geometry_gate_target_selection():
    registry = species()
    links = create_hunt_relationships(({
        "id": "group-hunt", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "min_predator_count": 2,
        "outcome": "drive_off", "prey_recovery": "respawn_at_origin",
    },), registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 180, 100)
    assert select_prey_target(hunter, (prey,), registry, links) is None
    assert select_prey_target(hunter, (prey,), registry, links, predator_count=2).target_id == "minnow-1"
    assert select_prey_target(
        hunter, (prey,), registry, links, predator_count=2,
        occluders=((130, 80, 10, 40),),
    ) is None



def test_perception_boundary_puzzle_tags_and_relationship_hunt_caps_fail_closed():
    registry = species()
    links = create_hunt_relationships(({
        "id": "gated-hunt", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "puzzle_tags": ("nursery-open",),
        "max_active_hunts": 1, "outcome": "drive_off",
        "prey_recovery": "return_to_school",
    },), registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    edge = actor("edge", "silver-minnow", 400, 100)
    outside = actor("outside", "silver-minnow", 401, 100)
    args = (hunter, (outside, edge), registry, links)
    assert select_prey_target(*args) is None
    assert select_prey_target(*args, active_puzzle_tags=("nursery-open",)).target_id == "edge"
    assert select_prey_target(
        *args, active_puzzle_tags=("nursery-open",),
        active_hunts_by_relationship={"gated-hunt": 1},
    ) is None



def test_target_selection_retains_current_target_through_bounded_release_margin():
    registry = species()
    links = relationships(registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    current = actor("current", "silver-minnow", 410, 100)
    nearer = actor("nearer", "silver-minnow", 150, 100)
    args = {
        "current_target_id": "current",
    }
    assert select_prey_target(
        hunter, (nearer, current), registry, links, **args,
    ).target_id == "current"
    outside = actor("current", "silver-minnow", 476, 100)
    assert select_prey_target(
        hunter, (nearer, outside), registry, links, **args,
    ).target_id == "nearer"
    with pytest.raises(ValueError, match="between 1 and 2"):
        select_prey_target(
            hunter, (nearer, current), registry, links,
            current_target_id="current", target_release_multiplier=0.9,
        )


def test_role_labels_alone_do_not_authorize_a_hunt():
    registry = create_species_registry((
        {
            "species_id": "role-only-hunter", "ecosystem_role": "predator",
            "behavior_tags": (), "perception_radius": 100, "cruise_speed": 50,
            "pursuit_speed": 80, "escape_speed": 0, "turn_rate": 2,
            "capture_radius": 12, "cooldown_seconds": 1,
        },
        {
            "species_id": "role-only-prey", "ecosystem_role": "prey",
            "behavior_tags": (), "perception_radius": 100, "cruise_speed": 50,
            "pursuit_speed": 0, "escape_speed": 80, "turn_rate": 2,
            "capture_radius": 8, "cooldown_seconds": 1,
        },
    ))
    with pytest.raises(ValueError, match="hunts capability"):
        create_hunt_relationships(({
            "id": "implicit", "predator_species": "role-only-hunter",
            "prey_species": "role-only-prey", "outcome": "scatter",
            "prey_recovery": "return_to_school",
        },), registry)


def test_bounded_pursuit_advances_toward_focus_and_clamps_to_world_bounds():
    registry = species()
    result = step_predator_prey_steering(
        actor("hunter-1", "reef-hunter", 100, 100, heading=0),
        registry["reef-hunter"], "pursuit", {"x": 200, "y": 100},
        (0, 0, 110, 110), 0.1,
    )
    assert 100 < result["x"] <= 110
    assert result["y"] == 100
    assert result["vy"] == 0
    assert result["state"] == "pursuit"


def test_evasion_turns_away_and_refuge_halts_movement():
    registry = species()
    fleeing = step_predator_prey_steering(
        actor("minnow-1", "silver-minnow", 100, 100, heading=math.pi),
        registry["silver-minnow"], "evade", {"x": 200, "y": 100},
        (0, 0, 500, 500), 0.1,
    )
    assert fleeing["x"] < 100
    assert fleeing["state"] == "evade"
    sheltered = step_predator_prey_steering(
        actor("minnow-1", "silver-minnow", 50, 50),
        registry["silver-minnow"], "evade", {"x": 100, "y": 50},
        (0, 0, 500, 500), 0.1, refuges=((40, 40, 20, 20),),
    )
    assert sheltered == {
        "x": 50, "y": 50, "vx": 0.0, "vy": 0.0, "heading": 0.0, "state": "in_refuge",
    }


def test_solid_geometry_blocks_steering_axis_and_invalid_dt_fails_closed():
    registry = species()
    blocked = step_predator_prey_steering(
        actor("hunter-1", "reef-hunter", 100, 100, heading=0),
        registry["reef-hunter"], "pursuit", {"x": 200, "y": 100},
        (0, 0, 500, 500), 0.1, occluders=((105, 90, 10, 20),),
    )
    assert blocked["x"] == 100
    assert blocked["vx"] == 0
    with pytest.raises(ValueError, match="invalid predator/prey steering input"):
        step_predator_prey_steering(
            actor("hunter-1", "reef-hunter", 100, 100),
            registry["reef-hunter"], "pursuit", {"x": 200, "y": 100},
            (0, 0, 500, 500), 1,
        )



def test_hunt_state_telegraphs_before_pursuit_and_signals_capture_once():
    from orca_game.predator_prey import step_hunt_state

    detected = step_hunt_state(dt=0.1, target_visible=True, target_reachable=True, capture_radius=24)
    assert detected == {
        "state": "alert", "telegraph": True, "capture_ready": False,
        "telegraph_remaining": 0.6, "unreachable_for": 0.0, "cooldown_remaining": 0.0,
    }
    pursuing = step_hunt_state(
        state="alert", dt=0.25, target_visible=True, target_reachable=True,
        capture_radius=24, telegraph_remaining=0.2,
    )
    assert pursuing["state"] == "pursuit"
    capture = step_hunt_state(
        state="pursuit", dt=0.1, target_visible=True, target_reachable=True,
        distance=12, capture_radius=24,
    )
    assert capture["state"] == "capture" and capture["capture_ready"] is True
    assert step_hunt_state(state="capture", dt=0.1, capture_radius=24)["state"] == "cooldown"


def test_hunt_state_recovers_after_bounded_target_loss_and_resets_grace_on_reacquisition():
    from orca_game.predator_prey import step_hunt_state

    waiting = step_hunt_state(
        state="pursuit", dt=0.25, target_visible=False, target_reachable=False,
        capture_radius=24, unreachable_for=1.25,
    )
    assert waiting["state"] == "recover"
    regained = step_hunt_state(
        state="pursuit", dt=0.1, target_visible=True, target_reachable=True,
        distance=80, capture_radius=24, unreachable_for=1.2,
    )
    assert regained["unreachable_for"] == 0
    assert regained["state"] == "pursuit"
    with pytest.raises(ValueError, match="invalid hunt state input"):
        step_hunt_state(dt=1, capture_radius=24)


def test_capture_outcomes_are_explicit_non_graphic_and_idempotent_by_event_id():
    from orca_game.predator_prey import resolve_hunt_outcome

    predator = {"id": "hunter-1", "species_id": "reef-hunter", "active": True}
    prey = {"id": "minnow-1", "species_id": "silver-minnow", "active": True}
    relationship = {
        "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "enabled": True,
        "outcome": "consume", "prey_recovery": "return_to_school",
    }
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship["id"],
        "target_id": prey["id"],
    }
    consumed = resolve_hunt_outcome(
        event_id="hunt-event-1", relationship=relationship, predator=predator, prey=prey,
        ownership=ownership, hunt_state="capture", predator_cooldown_seconds=2,
    )
    assert consumed["applied"] is True
    assert consumed["prey_transition"] == {
        "id": "minnow-1", "active": False, "lifecycle_state": "consumed",
        "recovery_policy": "return_to_school",
    }
    assert consumed["predator_transition"] == {
        "id": "hunter-1", "state": "cooldown", "cooldown_seconds": 2,
    }
    duplicate = resolve_hunt_outcome(
        event_id="hunt-event-1", relationship=relationship, predator=predator, prey=prey,
        ownership=ownership, hunt_state="capture", processed_event_ids=("hunt-event-1",),
    )
    assert duplicate == {
        "applied": False, "duplicate": True, "event_id": "hunt-event-1",
        "processed_event_ids": ("hunt-event-1",),
    }
    scattered = resolve_hunt_outcome(
        event_id="hunt-event-2", relationship={**relationship, "outcome": "scatter"},
        predator=predator, prey=prey, ownership=ownership, hunt_state="capture",
    )
    assert scattered["prey_transition"]["active"] is True
    assert scattered["prey_transition"]["lifecycle_state"] == "scattered"
    displaced = resolve_hunt_outcome(
        event_id="hunt-event-3", relationship={**relationship, "outcome": "drive_off"},
        predator=predator, prey=prey, ownership=ownership, hunt_state="capture",
    )
    assert displaced["prey_transition"]["lifecycle_state"] == "displaced"
    assert displaced["prey_transition"]["active"] is True


def test_lifecycle_outcomes_reject_unauthorized_protected_and_malformed_captures():
    from orca_game.predator_prey import resolve_hunt_outcome

    predator = {"id": "hunter-1", "species_id": "reef-hunter", "active": True}
    prey = {"id": "minnow-1", "species_id": "silver-minnow", "active": True}
    relationship = {
        "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "outcome": "consume",
        "prey_recovery": "return_to_school",
    }
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship["id"],
        "target_id": prey["id"],
    }
    args = dict(event_id="event-1", relationship=relationship, predator=predator,
                prey=prey, ownership=ownership, hunt_state="capture")
    with pytest.raises(ValueError, match="active authorized capture"):
        resolve_hunt_outcome(**{**args, "hunt_state": "pursuit"})
    with pytest.raises(ValueError, match="active authorized capture"):
        resolve_hunt_outcome(**{**args, "prey": {**prey, "protected": True}})
    with pytest.raises(ValueError, match="invalid authorized hunt outcome input"):
        resolve_hunt_outcome(**{**args, "ownership": {**ownership, "target_id": "other"}})
    with pytest.raises(ValueError, match="invalid authorized hunt outcome input"):
        resolve_hunt_outcome(**{**args, "processed_event_ids": ("same", "same")})
    with pytest.raises(ValueError, match="invalid authorized hunt outcome input"):
        resolve_hunt_outcome(**{**args, "relationship": {
            **relationship, "prey_species": "reef-grazer",
        }})
    with pytest.raises(ValueError, match="invalid authorized hunt outcome input"):
        resolve_hunt_outcome(**{**args, "relationship": {
            **relationship, "enabled": 1,
        }})


def test_school_scatter_holds_then_reforms_and_renews_scatter_on_threat():
    from orca_game.predator_prey import step_school_scatter_reform

    scattered = step_school_scatter_reform(dt=0.1, threat_present=True)
    assert scattered == {
        "state": "scattered", "scatter_remaining": 1.5, "reform_remaining": 0.0,
    }
    held = step_school_scatter_reform(
        state="scattered", dt=0.5, threat_present=False, scatter_remaining=0.4,
    )
    assert held == {
        "state": "reforming", "scatter_remaining": 0.0, "reform_remaining": 1.0,
    }
    interrupted = step_school_scatter_reform(
        state="reforming", dt=0.1, threat_present=True, reform_remaining=0.8,
    )
    assert interrupted == {
        "state": "scattered", "scatter_remaining": 1.5, "reform_remaining": 0.0,
    }
    regrouped = step_school_scatter_reform(
        state="reforming", dt=0.25, threat_present=False, reform_remaining=0.2,
    )
    assert regrouped == {
        "state": "schooling", "scatter_remaining": 0.0, "reform_remaining": 0.0,
    }
    with pytest.raises(ValueError, match="invalid school scatter/reform input"):
        step_school_scatter_reform(dt=1, threat_present=True)



def test_school_scatter_destinations_are_stable_and_prioritize_distance_from_threat():
    from orca_game.predator_prey import plan_school_scatter_destinations

    members = [
        {"id": "member-b", "x": 20, "y": 20},
        {"id": "member-a", "x": 10, "y": 10},
    ]
    safe_points = [
        {"id": "near", "x": 10, "y": 10},
        {"id": "far-b", "x": 90, "y": 90},
        {"id": "far-a", "x": 90, "y": -90},
    ]
    planned = plan_school_scatter_destinations(
        members=members, safe_points=safe_points, threat={"x": 0, "y": 0},
    )
    assert planned == [
        {"member_id": "member-a", "destination_id": "far-a", "x": 90, "y": -90},
        {"member_id": "member-b", "destination_id": "far-b", "x": 90, "y": 90},
    ]
    assert plan_school_scatter_destinations(
        members=list(reversed(members)), safe_points=list(reversed(safe_points)),
        threat={"x": 0, "y": 0},
    ) == planned
    with pytest.raises(ValueError, match="invalid school scatter destination input"):
        plan_school_scatter_destinations(
            members=members, safe_points=safe_points[:1], threat={"x": 0, "y": 0},
        )


def test_school_member_movement_is_bounded_collision_aware_and_reports_arrival():
    from orca_game.predator_prey import step_school_member_movement

    member = {"id": "member-a", "x": 10, "y": 10}
    moved = step_school_member_movement(
        member=member, target={"x": 100, "y": 10}, bounds=(0, 0, 40, 40),
        dt=0.1, speed=100,
    )
    assert moved == {"x": 20.0, "y": 10.0, "vx": 100.0, "vy": 0.0, "arrived": False}
    blocked = step_school_member_movement(
        member=member, target={"x": 100, "y": 10}, bounds=(0, 0, 100, 40),
        dt=0.1, speed=100, obstacles=((14, 0, 4, 20),),
    )
    assert blocked["x"] == 10
    assert blocked["vx"] == 0
    arrived = step_school_member_movement(
        member=member, target={"x": 10.2, "y": 10}, bounds=(0, 0, 40, 40),
        dt=0.1, speed=100,
    )
    assert arrived["arrived"] is True
    with pytest.raises(ValueError, match="invalid school member movement input"):
        step_school_member_movement(
            member=member, target={"x": 100, "y": 10}, bounds=(0, 0, 40, 40),
            dt=1, speed=100,
        )


def test_resolved_hunt_outcomes_apply_atomically_to_roster_and_are_idempotent():
    from orca_game.predator_prey import apply_hunt_outcome_to_roster, resolve_hunt_outcome

    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 110, 100)
    relationship = {
        "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
        "prey_species": "silver-minnow", "outcome": "consume",
        "prey_recovery": "return_to_school",
    }
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship["id"],
        "target_id": prey["id"],
    }
    resolved = resolve_hunt_outcome(
        event_id="roster-event-1", relationship=relationship, predator=predator,
        prey=prey, ownership=ownership, hunt_state="capture",
        predator_cooldown_seconds=4,
    )
    roster = [
        {"id": predator["id"], "active": True, "species_id": predator["species_id"]},
        {"id": prey["id"], "active": True, "species_id": prey["species_id"]},
    ]
    applied = apply_hunt_outcome_to_roster(roster=roster, outcome=resolved)
    assert applied["roster"][0]["hunt_state"] == "cooldown"
    assert applied["roster"][0]["cooldown_remaining"] == 4
    assert applied["roster"][1]["active"] is False
    assert applied["roster"][1]["lifecycle_state"] == "consumed"
    assert [item["active"] for item in roster] == [True, True]
    assert applied["processed_event_ids"] == ("roster-event-1",)
    duplicate = apply_hunt_outcome_to_roster(
        roster=applied["roster"], outcome=resolved,
        processed_event_ids=applied["processed_event_ids"],
    )
    assert duplicate["applied"] is False
    assert duplicate["duplicate"] is True
    assert duplicate["roster"] == applied["roster"]


def test_roster_lifecycle_application_rejects_partial_unknown_and_unsafe_transitions():
    from orca_game.predator_prey import apply_hunt_outcome_to_roster

    roster = [{"id": "hunter-1", "active": True}, {"id": "minnow-1", "active": True}]
    valid = {
        "applied": True, "duplicate": False, "event_id": "event-1",
        "prey_transition": {
            "id": "minnow-1", "active": False, "lifecycle_state": "consumed",
            "recovery_policy": "return_to_school",
        },
        "predator_transition": {
            "id": "hunter-1", "state": "cooldown", "cooldown_seconds": 2,
        },
    }
    with pytest.raises(ValueError, match="must exist and be active"):
        apply_hunt_outcome_to_roster(roster=roster, outcome={
            **valid, "prey_transition": {**valid["prey_transition"], "id": "unknown"},
        })
    with pytest.raises(ValueError, match="invalid resolved hunt lifecycle event"):
        apply_hunt_outcome_to_roster(roster=roster, outcome={
            **valid, "predator_transition": {**valid["predator_transition"], "cooldown_seconds": 61},
        })
    with pytest.raises(ValueError, match="invalid creature roster lifecycle input"):
        apply_hunt_outcome_to_roster(roster=roster + [roster[0]], outcome=valid)
    assert [item["active"] for item in roster] == [True, True]



def test_roster_lifecycle_state_is_validated_using_the_persisted_field_name():
    from orca_game.predator_prey import apply_hunt_outcome_to_roster

    roster = [
        {"id": "hunter-1", "active": True, "lifecycle_state": "active"},
        {"id": "minnow-1", "active": True, "lifecycle_state": "active"},
    ]
    with pytest.raises(ValueError, match="invalid creature roster lifecycle input"):
        apply_hunt_outcome_to_roster(
            roster=[{**roster[0], "lifecycle_state": "teleporting"}, roster[1]],
            outcome={"event_id": "event-1"},
        )



def test_owned_hunt_tick_composes_visibility_intent_and_movement_without_mutation():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 300, 100)
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship.id,
        "target_id": prey["id"],
    }
    first = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        hunt={"telegraph_seconds": 0.1},
    )
    assert first["target_visible"] is True
    assert first["hunt"]["state"] == "alert"
    assert first["predator_movement"] is None
    # Feed the complete returned state into the next tick, as the runtime does.
    assert first["hunt"]["telegraph"] is True
    second = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        hunt=first["hunt"],
    )
    for _ in range(5):
        if second["hunt"]["state"] == "pursuit":
            break
        second = step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship, ownership=ownership,
            species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
            hunt=second["hunt"],
        )
    assert second["hunt"]["state"] == "pursuit"
    assert second["predator_movement"] is not None
    assert predator == actor("hunter-1", "reef-hunter", 100, 100)
    assert prey == actor("minnow-1", "silver-minnow", 300, 100)
    with pytest.raises(ValueError, match="ownership must match"):
        step_owned_hunt(
            predator=predator, prey=prey, relationship=relationship,
            ownership={**ownership, "target_id": "other"}, species_registry=registry,
            bounds=(0, 0, 500, 500), dt=0.1,
        )
    occluded = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        occluders=((180, 0, 20, 200),),
    )
    assert occluded["target_visible"] is False
    assert occluded["hunt"]["state"] == "idle"



def test_predator_prey_frame_dispatch_acquires_targets_and_enforces_exclusive_ownership_and_caps():
    registry = species()
    relationship = replace(relationships(registry)[0], max_active_hunts=2)
    predators = [
        actor("hunter-a", "reef-hunter", 100, 100),
        actor("hunter-b", "reef-hunter", 120, 100),
    ]
    prey = [
        actor("minnow-a", "silver-minnow", 140, 100),
        actor("minnow-b", "silver-minnow", 280, 100),
    ]
    frame = step_predator_prey_frame(
        predators=predators, creatures=prey, species_registry=registry,
        relationships=(relationship,), bounds=(0, 0, 500, 500), dt=0.1,
    )
    assert len(frame["assignments"]) == 2
    assert len({item.target_id for item in frame["assignments"]}) == 2
    assert [item["hunt"]["state"] for item in frame["encounters"]] == ["alert", "alert"]
    assert [item["x"] for item in predators] == [100, 120]
    assert [item["x"] for item in prey] == [140, 280]

    capped = step_predator_prey_frame(
        predators=predators, creatures=prey, species_registry=registry,
        relationships=(replace(relationship, max_active_hunts=1),),
        bounds=(0, 0, 500, 500), dt=0.1,
    )
    assert len(capped["assignments"]) == 1
    assert len(capped["encounters"]) == 1


def test_owned_hunt_uses_predator_species_cooldown_when_relationship_omits_override():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 300, 100)
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship.id,
        "target_id": prey["id"],
    }
    result = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        hunt={"state": "capture"},
    )
    assert result["hunt"]["state"] == "cooldown"
    assert result["hunt"]["cooldown_remaining"] == 3



def test_frame_commit_atomically_applies_movement_lifecycle_and_cooldown_to_copied_roster():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 110, 100)
    roster = [predator, prey]
    frame = {
        "assignments": assign_hunt_ownership(({
            "predator_id": predator["id"], "relationship_id": relationship.id,
            "target_id": prey["id"], "distance_squared": 100,
        },)),
        "encounters": [{
            "ownership": {
                "predator_id": predator["id"], "relationship_id": relationship.id,
                "target_id": prey["id"],
            },
            "hunt": {"state": "capture", "capture_ready": True},
            "predator_movement": {"x": 104, "y": 100, "vx": 40, "vy": 0, "heading": 0},
            "prey_movement": {"x": 112, "y": 100, "vx": 20, "vy": 0, "heading": 0},
        }],
    }
    committed = commit_predator_prey_frame(
        frame=frame, roster=roster, relationships=(relationship,),
        species_registry=registry, event_prefix="puzzle-test", tick_id=7,
    )
    assert committed["roster"][0]["x"] == 104
    assert committed["roster"][0]["hunt_state"] == "cooldown"
    assert committed["roster"][0]["cooldown_remaining"] == 3
    assert committed["roster"][1]["lifecycle_state"] == "scattered"
    assert committed["roster"][1]["active"] is True
    assert len(committed["outcomes"]) == 1
    assert committed["processed_event_ids"] == ("puzzle-test:7:hunter-1:minnow-1",)
    assert committed["assignments"] == ()
    assert roster[0]["x"] == 100
    assert roster[1]["x"] == 110



def test_refuge_seeking_prey_uses_nearest_reachable_refuge_and_evades_if_blocked():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 160, 100)
    ownership = {
        "predator_id": predator["id"], "relationship_id": relationship.id,
        "target_id": prey["id"],
    }
    safe = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 300), dt=0.1,
        hunt={"state": "pursuit"}, refuges=((240, 70, 40, 60),),
    )
    assert safe["prey_movement"]["state"] == "refuge"
    assert safe["prey_movement"]["x"] > prey["x"]

    blocked = step_owned_hunt(
        predator=predator, prey=prey, relationship=relationship, ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 300), dt=0.1,
        hunt={"state": "pursuit"}, refuges=((240, 70, 40, 60),),
        occluders=((190, 70, 20, 60),),
    )
    assert blocked["prey_movement"]["state"] == "evade"
    assert blocked["prey_movement"]["x"] > prey["x"]
    assert prey["x"] == 160


def test_scattered_prey_and_cooling_predators_are_excluded_from_new_hunts():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    scattered = actor("minnow-1", "silver-minnow", 120, 100, lifecycle_state="scattered")
    assert select_prey_target(predator, [scattered], registry, [relationship]) is None

    stale = step_predator_prey_frame(
        predators=[predator], creatures=[scattered], species_registry=registry,
        relationships=[relationship], bounds=(0, 0, 500, 300), dt=0.1,
        existing_assignments=({
            "predator_id": predator["id"], "relationship_id": relationship.id,
            "target_id": scattered["id"],
        },),
    )
    assert stale["assignments"] == ()

    cooling = step_predator_prey_frame(
        predators=[predator], creatures=[actor("minnow-2", "silver-minnow", 120, 100)],
        species_registry=registry, relationships=[relationship],
        bounds=(0, 0, 500, 300), dt=0.1,
        hunt_states={predator["id"]: {"state": "cooldown", "cooldown_remaining": 2}},
    )
    assert cooling["assignments"] == ()
    with pytest.raises(ValueError, match="eligible actors"):
        step_owned_hunt(
            predator=predator, prey=scattered, relationship=relationship,
            ownership={
                "predator_id": predator["id"], "relationship_id": relationship.id,
                "target_id": scattered["id"],
            },
            species_registry=registry, bounds=(0, 0, 500, 300), dt=0.1,
        )



def test_species_field_tags_and_prey_lifecycle_reject_unhashable_values_cleanly():
    valid = {
        "species_id": "minnow", "ecosystem_role": "prey", "behavior_tags": ("evades",),
        "perception_radius": 100, "cruise_speed": 40, "pursuit_speed": 0,
        "escape_speed": 80, "turn_rate": 2, "capture_radius": 8, "cooldown_seconds": 1,
    }
    with pytest.raises(ValueError, match="field_response_tags"):
        create_species_registry(({**valid, "field_response_tags": ([],)},))

    registry = species()
    prey = actor("minnow-1", "silver-minnow", 120, 100, lifecycle_state=[])
    assert select_prey_target(
        actor("hunter-1", "reef-hunter", 100, 100), (prey,), registry,
        relationships(registry),
    ) is None


def test_frame_rejects_unhashable_active_puzzle_tags_as_value_error():
    registry = species()
    with pytest.raises(ValueError, match="active puzzle tags"):
        step_predator_prey_frame(
            predators=(actor("hunter-1", "reef-hunter", 100, 100),),
            creatures=(actor("minnow-1", "silver-minnow", 120, 100),),
            species_registry=registry, relationships=relationships(registry),
            bounds=(0, 0, 500, 300), dt=0.1, active_puzzle_tags=([],),
        )


def test_capture_respects_remain_absent_policy_and_rejects_malformed_enum_values():
    registry = species()
    relationship = replace(relationships(registry)[0], prey_recovery="remain_absent")
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 120, 100)
    outcome = resolve_hunt_outcome(
        event_id="test:1:hunter-1:minnow-1",
        relationship={
            "id": relationship.id, "predator_species": relationship.predator_species,
            "prey_species": relationship.prey_species, "enabled": True,
            "outcome": relationship.outcome, "prey_recovery": relationship.prey_recovery,
        },
        predator=predator, prey=prey,
        ownership={"predator_id": predator["id"], "relationship_id": relationship.id,
                   "target_id": prey["id"]},
        hunt_state="capture",
    )
    assert outcome["prey_transition"]["active"] is False
    assert outcome["prey_transition"]["recovery_policy"] == "remain_absent"

    malformed_species = {
        "species_id": "bad", "ecosystem_role": [], "behavior_tags": (),
        "perception_radius": 1, "cruise_speed": 1, "pursuit_speed": 1,
        "escape_speed": 1, "turn_rate": 1, "capture_radius": 1, "cooldown_seconds": 1,
    }
    with pytest.raises(ValueError, match="ecosystem_role"):
        create_species_registry((malformed_species,))
    with pytest.raises(ValueError, match="valid outcome"):
        create_hunt_relationships(({
            "id": "bad", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": [],
            "prey_recovery": "remain_absent",
        },), registry)


def test_frame_commit_rejects_incomplete_or_non_finite_movement_proposals():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 120, 100)
    frame = {"assignments": (), "encounters": ({
        "ownership": {"predator_id": predator["id"], "relationship_id": relationship.id,
                      "target_id": prey["id"]},
        "hunt": {"capture_ready": False},
        "predator_movement": {"x": 101, "y": 100, "vx": 1, "vy": 0},
    },)}
    with pytest.raises(ValueError, match="finite x, y, vx, vy and heading"):
        commit_predator_prey_frame(
            frame=frame, roster=(predator, prey), relationships=(relationship,),
            species_registry=registry, event_prefix="test", tick_id=1,
        )


def test_prey_recovery_rejects_unhashable_lifecycle_and_policy_values():
    malformed = actor(
        "minnow-1", "silver-minnow", 180, 100,
        active=False, lifecycle_state=[], recovery_policy="remain_absent",
    )
    with pytest.raises(ValueError, match="invalid prey lifecycle recovery actor"):
        step_prey_lifecycle_recovery(
            actor=malformed, target=None, bounds=(0, 0, 500, 300), dt=0.1,
        )
    malformed["lifecycle_state"] = "consumed"
    malformed["recovery_policy"] = []
    with pytest.raises(ValueError, match="invalid prey lifecycle recovery actor"):
        step_prey_lifecycle_recovery(
            actor=malformed, target=None, bounds=(0, 0, 500, 300), dt=0.1,
        )


def test_prey_lifecycle_recovery_returns_to_authored_anchor_and_keeps_remain_absent_inactive():
    base = actor(
        "minnow-1", "silver-minnow", 180, 100,
        active=False, lifecycle_state="consumed", recovery_policy="respawn_at_origin",
    )
    first = step_prey_lifecycle_recovery(
        actor=base, target={"x": 100, "y": 100}, bounds=(0, 0, 500, 300),
        dt=0.25, speed=80,
    )
    assert first["actor"]["lifecycle_state"] == "recovering"
    assert first["actor"]["active"] is False
    assert first["actor"]["x"] < base["x"]
    current = first["actor"]
    for _ in range(20):
        if current["active"]:
            break
        current = step_prey_lifecycle_recovery(
            actor=current, target={"x": 100, "y": 100}, bounds=(0, 0, 500, 300),
            dt=0.25, speed=80,
        )["actor"]
    assert current["active"] is True
    assert current["lifecycle_state"] == "returned"
    assert current["x"] == 100

    absent = step_prey_lifecycle_recovery(
        actor={**base, "recovery_policy": "remain_absent"},
        target=None, bounds=(0, 0, 500, 300), dt=0.1,
    )
    assert absent["absent"] is True
    assert absent["actor"]["active"] is False
    assert absent["actor"]["lifecycle_state"] == "consumed"
    already_active = step_prey_lifecycle_recovery(
        actor={**base, "active": True, "recovery_policy": "remain_absent"},
        target=None, bounds=(0, 0, 500, 300), dt=0.1,
    )
    assert already_active["actor"]["active"] is False
    with pytest.raises(ValueError, match="authored target"):
        step_prey_lifecycle_recovery(
            actor=base, target=None, bounds=(0, 0, 500, 300), dt=0.1,
        )

def test_predators_in_cooldown_release_retained_prey_assignments():
    registry = species()
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 120, 100)
    frame = step_predator_prey_frame(
        predators=(predator,), creatures=(prey,), species_registry=registry,
        relationships=relationships(registry), bounds=(0, 0, 500, 300), dt=0.1,
        existing_assignments=({
            "predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow",
            "target_id": "minnow-1",
        },),
        hunt_states={"hunter-1": {"state": "cooldown", "cooldown_remaining": 1}},
    )
    assert frame["assignments"] == ()
    assert frame["encounters"] == ()

def test_returned_prey_remains_unhuntable_for_bounded_recovery_grace():
    returned = actor(
        "minnow-1", "silver-minnow", 100, 100,
        lifecycle_state="returned", huntable=False, recovery_grace_remaining=1.5,
    )
    first = step_prey_recovery_grace(actor=returned, dt=0.5)
    assert first["huntable"] is False
    assert first["recovery_grace_remaining"] == 1.0
    assert returned["recovery_grace_remaining"] == 1.5
    second = step_prey_recovery_grace(actor=first, dt=1.0)
    assert second["huntable"] is True
    assert "recovery_grace_remaining" not in second
    with pytest.raises(ValueError, match="grace timer"):
        step_prey_recovery_grace(
            actor={**returned, "recovery_grace_remaining": 2.0}, dt=0.1,
        )


def test_authored_ecosystem_fields_steer_eligible_hunt_movement():
    registry = create_species_registry((
        {
            "species_id": "reef-hunter", "ecosystem_role": "predator",
            "behavior_tags": ("hunts",), "perception_radius": 300,
            "cruise_speed": 70, "pursuit_speed": 130, "escape_speed": 0,
            "turn_rate": 2.4, "capture_radius": 24, "cooldown_seconds": 3,
        },
        {
            "species_id": "silver-minnow", "ecosystem_role": "prey",
            "behavior_tags": ("evades",), "perception_radius": 100,
            "cruise_speed": 55, "pursuit_speed": 0, "escape_speed": 105,
            "turn_rate": 2.8, "capture_radius": 8, "cooldown_seconds": 1,
            "field_response_tags": ("attractible",),
        },
    ))
    links = relationships(registry)
    hunter = actor("hunter-1", "reef-hunter", 100, 100)
    minnow = actor("minnow-1", "silver-minnow", 160, 100)
    ownership = {
        "predator_id": hunter["id"], "relationship_id": links[0].id,
        "target_id": minnow["id"],
    }
    field = FieldSpec.from_mapping({
        "id": "reef-lure", "type": "attract", "center": [160, 0],
        "radius": 220, "strength": 180, "falloff": "linear",
        "targets": ["attractible"],
    })
    without = step_owned_hunt(
        predator=hunter, prey=minnow, relationship=links[0], ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        hunt={"state": "pursuit"},
    )
    with_field = step_owned_hunt(
        predator=hunter, prey=minnow, relationship=links[0], ownership=ownership,
        species_registry=registry, bounds=(0, 0, 500, 500), dt=0.1,
        hunt={"state": "pursuit"}, ecosystem_fields=(field,),
    )
    assert without["prey_movement"]["y"] == pytest.approx(100)
    assert with_field["prey_movement"]["y"] < without["prey_movement"]["y"]
    assert with_field["prey_movement"]["state"] == "evade"


def test_species_field_response_tags_are_opt_in_and_field_immunity_is_exclusive():
    valid = {
        "species_id": "minnow", "ecosystem_role": "prey", "behavior_tags": ("evades",),
        "perception_radius": 100, "cruise_speed": 40, "pursuit_speed": 0,
        "escape_speed": 80, "turn_rate": 2, "capture_radius": 8, "cooldown_seconds": 1,
    }
    assert not species()["silver-minnow"].field_response_tags
    with pytest.raises(ValueError, match="unique compatible ecosystem field tags"):
        create_species_registry(({**valid, "field_response_tags": ("field_immune", "attractible")},))
    with pytest.raises(ValueError, match="unique compatible ecosystem field tags"):
        create_species_registry(({**valid, "field_response_tags": ("unknown",)},))



def test_level_two_predator_prey_runtime_receives_authored_ecosystem_fields():
    from orca_game.puzzle import LevelTwoPuzzle

    definition = {
        "species": (
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 300,
                "cruise_speed": 70, "pursuit_speed": 130, "escape_speed": 0,
                "turn_rate": 2.4, "capture_radius": 24, "cooldown_seconds": 3,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 55, "pursuit_speed": 0, "escape_speed": 105,
                "turn_rate": 2.8, "capture_radius": 8, "cooldown_seconds": 1,
                "field_response_tags": ("flee_light",),
            },
        ),
        "relationships": ({
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "enabled": True,
            "outcome": "drive_off", "prey_recovery": "remain_absent",
        },),
        "roster": (
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 160, "y": 100, "active": True},
        ),
        "bounds": (0, 0, 4500, 720),
    }
    field = {
        "id": "reef-flee-lamp", "type": "flee_light", "center": [160, 0],
        "radius": 220, "strength": 180, "falloff": "linear",
        "targets": ["flee_light"], "source_id": "garden-flee-lamp",
        "when": {"deviceId": "garden-ecosystem-plate", "value": True},
    }
    puzzle = LevelTwoPuzzle(ecosystem_fields=(field,), predator_prey=definition)

    puzzle._step_predator_prey(0.1)
    prey = next(actor for actor in puzzle.predator_prey_runtime["roster"]
                if actor["id"] == "minnow-1")
    assert prey["y"] == pytest.approx(100)

    puzzle.states["garden-flee-lamp"] = True
    puzzle._step_predator_prey(0.1)
    prey = next(actor for actor in puzzle.predator_prey_runtime["roster"]
                if actor["id"] == "minnow-1")
    assert prey["y"] == pytest.approx(100)

    puzzle.states["garden-ecosystem-plate"] = True
    puzzle._step_predator_prey(0.1)
    prey = next(actor for actor in puzzle.predator_prey_runtime["roster"]
                if actor["id"] == "minnow-1")
    assert prey["y"] > 100


def _runtime_profile():
    return {
        "schema_version": 1,
        "bounds": [0, 0, 500, 500],
        "species": [
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ["hunts"], "perception_radius": 240,
                "cruise_speed": 60, "pursuit_speed": 100, "escape_speed": 0,
                "turn_rate": 2, "capture_radius": 16, "cooldown_seconds": 2,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ["evades"], "perception_radius": 120,
                "cruise_speed": 45, "pursuit_speed": 0, "escape_speed": 80,
                "turn_rate": 2, "capture_radius": 8, "cooldown_seconds": 1,
            },
        ],
        "relationships": [{
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": "scatter",
            "prey_recovery": "return_to_school",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 160, "y": 100, "active": True},
        ],
        "recovery_targets": {"minnow-1": {"x": 220, "y": 100}},
    }


def test_predator_prey_runtime_initializes_and_validates_lifecycle_state():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    profile = _runtime_profile()
    runtime = PredatorPreyRuntime(profile)
    assert [actor["lifecycle_state"] for actor in runtime.roster] == ["active", "active"]

    invalid = deepcopy(profile)
    invalid["roster"][1]["lifecycle_state"] = "teleporting"
    with pytest.raises(ValueError, match="invalid lifecycle_state"):
        PredatorPreyRuntime(invalid)


def test_predator_prey_runtime_snapshot_round_trips_live_encounter_state():
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    runtime.roster[0].update({"x": 125.0, "vx": 12.0, "heading": 0.4})
    runtime.assignments = ({
        "predator_id": "hunter-1",
        "relationship_id": "reef-hunter-minnow",
        "target_id": "minnow-1",
    },)
    runtime.hunt_states = {"hunter-1": {"state": "pursuit", "cooldown_remaining": 0.0}}
    runtime.processed_event_ids = ("hunt-event-1",)
    runtime.tick_id = 42

    checkpoint = runtime.snapshot_state()
    restored = PredatorPreyRuntime(_runtime_profile())
    restored.restore_state(checkpoint)

    assert restored.snapshot_state() == checkpoint


def test_predator_prey_runtime_restore_rejects_invalid_checkpoint_atomically():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    before = runtime.snapshot_state()
    invalid = deepcopy(before)
    invalid["roster"][0]["x"] = float("inf")

    with pytest.raises(ValueError, match="invalid actor"):
        runtime.restore_state(invalid)

    assert runtime.snapshot_state() == before


def test_predator_prey_runtime_restore_rejects_conflicting_hunt_ownership():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    invalid = runtime.snapshot_state()
    invalid["assignments"] = [
        {"predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow", "target_id": "minnow-1"},
        {"predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow", "target_id": "minnow-1"},
    ]

    with pytest.raises(ValueError, match="invalid hunt ownership"):
        runtime.restore_state(invalid)

    assert runtime.snapshot_state()["assignments"] == []


def test_custom_puzzle_exposes_predator_prey_checkpoint_hooks():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    puzzle = CustomLevelPuzzle(
        {"type": "reach_exit"},
        predator_prey=_runtime_profile(),
    )
    checkpoint = puzzle.snapshot_predator_prey_state()
    assert checkpoint is not None
    puzzle.predator_prey_runtime.roster[0]["x"] = 130.0
    puzzle.restore_predator_prey_state(checkpoint)
    assert puzzle.predator_prey_runtime.roster[0]["x"] == 100


def test_custom_puzzle_ecosystem_checkpoint_round_trips_school_companion_and_hunts():
    from orca_game.custom_puzzle import CustomLevelPuzzle

    profile = _runtime_profile()
    objective = {
        "type": "reach_exit",
        "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
        "companion": {
            "enabled": True, "start": {"x": 140, "y": 120},
            "bounds": [0, 500, 0, 500],
        },
    }
    source = CustomLevelPuzzle(objective, predator_prey=profile)
    player = type("Player", (), {})()
    source.school_x, source.school_y = 180.0, 190.0
    source.school_follow_remaining = 0.6
    source.school_lure_satisfied = True
    source.school_elapsed_ms = 250.0
    source.school_plate_seconds = 0.4
    source.companion_x, source.companion_y = 220.0, 210.0
    source.companion_mode = "wait"
    source.companion_wait_position = (230.0, 215.0)
    source.companion_owner = player
    checkpoint = source.snapshot_ecosystem_state((player,))

    restored = CustomLevelPuzzle(objective, predator_prey=profile)
    restored.restore_ecosystem_state(checkpoint, (player,))
    assert restored.snapshot_ecosystem_state((player,)) == checkpoint


def test_custom_puzzle_ecosystem_restore_rejects_bad_state_atomically():
    from copy import deepcopy
    from orca_game.custom_puzzle import CustomLevelPuzzle

    profile = _runtime_profile()
    objective = {
        "type": "reach_exit",
        "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
        "companion": {
            "enabled": True, "start": {"x": 140, "y": 120},
            "bounds": [0, 500, 0, 500],
        },
    }
    puzzle = CustomLevelPuzzle(objective, predator_prey=profile)
    before = puzzle.snapshot_ecosystem_state()
    invalid = deepcopy(before)
    invalid["companion"]["x"] = 900.0

    with pytest.raises(ValueError, match="companion position is outside bounds"):
        puzzle.restore_ecosystem_state(invalid)

    assert puzzle.snapshot_ecosystem_state() == before


def test_game_exposes_custom_ecosystem_checkpoint_api():
    from dataclasses import replace
    from orca_game.game import Game
    from orca_game.world import create_campaign_level

    profile = _runtime_profile()
    level = replace(create_campaign_level(1), predator_prey=profile)
    objective = {
        "type": "reach_exit",
        "school": {"start": [100, 120], "bounds": [0, 0, 500, 500]},
        "companion": {
            "enabled": True, "start": {"x": 140, "y": 120},
            "bounds": [0, 500, 0, 500],
        },
    }
    game = Game(custom_level=level, custom_objective=objective)
    saved = game.snapshot_custom_ecosystem_state()
    game.puzzle.school_x = 175.0
    game.restore_custom_ecosystem_state(saved)
    assert game.puzzle.school_x == 100.0


def test_predator_prey_runtime_routes_prey_to_reachable_refuge_and_respects_occlusion():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    profile = _runtime_profile()
    profile["species"][1]["behavior_tags"] = ["evades", "refuge_seeking"]
    profile["roster"][0]["x"] = 300.0
    profile["roster"][1].update({"x": 200.0, "heading": math.pi / 2})
    profile["refuges"] = [{"x": 440.0, "y": 70.0, "w": 40.0, "h": 60.0}]

    reachable = PredatorPreyRuntime(deepcopy(profile))
    reachable.update(0.1, {})
    reachable_prey = next(item for item in reachable.roster if item["id"] == "minnow-1")
    assert reachable_prey["x"] > 200.0

    blocked_profile = deepcopy(profile)
    blocked_profile["occluders"] = [{"x": 320.0, "y": 70.0, "w": 20.0, "h": 60.0}]
    blocked = PredatorPreyRuntime(blocked_profile)
    blocked.update(0.1, {})
    blocked_prey = next(item for item in blocked.roster if item["id"] == "minnow-1")
    assert blocked_prey["x"] < 200.0


def test_frame_commit_keeps_processed_event_ledger_within_snapshot_limit():
    registry = species()
    relationship = relationships(registry)[0]
    predator = actor("hunter-1", "reef-hunter", 100, 100)
    prey = actor("minnow-1", "silver-minnow", 110, 100)
    frame = {
        "assignments": assign_hunt_ownership(({
            "predator_id": predator["id"],
            "relationship_id": relationship.id,
            "target_id": prey["id"],
            "distance_squared": 100,
        },)),
        "encounters": [{
            "ownership": {
                "predator_id": predator["id"],
                "relationship_id": relationship.id,
                "target_id": prey["id"],
            },
            "hunt": {"state": "capture", "capture_ready": True},
            "predator_movement": None,
            "prey_movement": None,
        }],
    }
    prior_events = tuple(f"historic-hunt-{index}" for index in range(512))

    committed = commit_predator_prey_frame(
        frame=frame,
        roster=[predator, prey],
        relationships=(relationship,),
        species_registry=registry,
        processed_event_ids=prior_events,
        event_prefix="puzzle-test",
        tick_id=7,
    )

    ledger = committed["processed_event_ids"]
    assert len(ledger) == 512
    assert ledger[0] == "historic-hunt-1"
    assert ledger[-1] == "puzzle-test:7:hunter-1:minnow-1"


def test_predator_prey_runtime_rejects_bool_schema_and_invalid_initial_movement_state():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    invalid_schema = _runtime_profile()
    invalid_schema["schema_version"] = True
    with pytest.raises(ValueError, match="schema_version 1"):
        PredatorPreyRuntime(invalid_schema)

    invalid_movement = deepcopy(_runtime_profile())
    invalid_movement["roster"][0]["vx"] = float("nan")
    with pytest.raises(ValueError, match="invalid movement state"):
        PredatorPreyRuntime(invalid_movement)

    invalid_species = deepcopy(_runtime_profile())
    invalid_species["roster"][0]["species_id"] = []
    with pytest.raises(ValueError, match="invalid actor"):
        PredatorPreyRuntime(invalid_species)


def test_predator_prey_runtime_restore_rejects_bad_lifecycle_hunt_state_and_extra_keys():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    before = runtime.snapshot_state()

    invalid = deepcopy(before)
    invalid["roster"][1]["lifecycle_state"] = []
    with pytest.raises(ValueError, match="invalid actor"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before

    invalid = deepcopy(before)
    invalid["hunt_states"] = {"hunter-1": {"state": "not-a-hunt-state"}}
    with pytest.raises(ValueError, match="hunt states"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before

    invalid = deepcopy(before)
    invalid["extra"] = True
    with pytest.raises(ValueError, match="schema_version 1"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before

    invalid = deepcopy(before)
    invalid["assignments"] = [{
        "predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow",
        "target_id": "minnow-1", "unexpected": True,
    }]
    with pytest.raises(ValueError, match="exact ownership schema"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before


def test_predator_prey_runtime_restore_enforces_relationship_hunt_capacity():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    profile = deepcopy(_runtime_profile())
    profile["species"][0]["perception_radius"] = 300
    profile["relationships"][0]["max_active_hunts"] = 1
    profile["roster"].extend((
        {"id": "hunter-2", "species_id": "reef-hunter", "x": 110, "y": 100, "active": True},
        {"id": "minnow-2", "species_id": "silver-minnow", "x": 170, "y": 100, "active": True},
    ))
    profile["recovery_targets"]["minnow-2"] = {"x": 260, "y": 100}
    runtime = PredatorPreyRuntime(profile)
    invalid = runtime.snapshot_state()
    invalid["assignments"] = [
        {"predator_id": "hunter-1", "relationship_id": "reef-hunter-minnow", "target_id": "minnow-1"},
        {"predator_id": "hunter-2", "relationship_id": "reef-hunter-minnow", "target_id": "minnow-2"},
    ]
    with pytest.raises(ValueError, match="ownership conflicts"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state()["assignments"] == []


def test_predator_prey_runtime_update_rejects_non_numeric_delta_time():
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    with pytest.raises(ValueError, match="delta_time"):
        runtime.update(True, {})
    with pytest.raises(ValueError, match="delta_time"):
        runtime.update(float("nan"), {})


def test_predator_prey_runtime_rejects_non_finite_and_boolean_update_deltas():
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    before = runtime.snapshot_state()
    for delta in (True, float("nan"), float("inf"), -0.1):
        with pytest.raises(ValueError, match="finite non-negative delta"):
            runtime.update(delta, {})
    assert runtime.snapshot_state() == before


def test_predator_prey_runtime_rejects_unbounded_or_malformed_dynamic_geometry():
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    for walls in (((0, 0, float("nan"), 10),), ((0, 0, 10),), tuple((0, 0, 1, 1) for _ in range(33))):
        with pytest.raises(ValueError, match="runtime occluders"):
            runtime.update(0.1, {}, occluders=walls)


def test_predator_prey_runtime_restore_rejects_extra_schema_and_invalid_lifecycle_atomically():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    before = runtime.snapshot_state()
    extra = deepcopy(before)
    extra["unexpected"] = True
    with pytest.raises(ValueError, match="schema_version 1"):
        runtime.restore_state(extra)

    invalid = deepcopy(before)
    invalid["roster"][1]["lifecycle_state"] = "teleporting"
    with pytest.raises(ValueError, match="invalid actor"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before


def test_predator_prey_runtime_restore_rejects_malformed_hunt_state_atomically():
    from copy import deepcopy
    from orca_game.predator_prey_runtime import PredatorPreyRuntime

    runtime = PredatorPreyRuntime(_runtime_profile())
    before = runtime.snapshot_state()
    invalid = deepcopy(before)
    invalid["hunt_states"] = {"hunter-1": {
        "state": "teleporting", "cooldown_remaining": float("nan"),
    }}
    with pytest.raises(ValueError, match="hunt states"):
        runtime.restore_state(invalid)
    assert runtime.snapshot_state() == before

@pytest.mark.parametrize("delta", [True, 0, -0.01, 0.26, float("nan"), float("inf")])
def test_predator_prey_frame_validates_timestep_even_without_encounters(delta):
    registry = species()
    with pytest.raises(ValueError, match="frame timestep"):
        step_predator_prey_frame(
            predators=(), creatures=(), species_registry=registry,
            relationships=relationships(registry), bounds=(0, 0, 500, 300),
            dt=delta,
        )


def test_predator_prey_frame_validates_bounds_and_optional_state_shapes_without_encounters():
    registry = species()
    common = {
        "predators": (), "creatures": (), "species_registry": registry,
        "relationships": relationships(registry), "bounds": (0, 0, 500, 300),
        "dt": 0.1,
    }
    with pytest.raises(ValueError, match="frame bounds"):
        step_predator_prey_frame(**{**common, "bounds": (0, 0, float("inf"), 300)})
    with pytest.raises(ValueError, match="state inputs"):
        step_predator_prey_frame(**{**common, "hunt_states": []})
    with pytest.raises(ValueError, match="occluders"):
        step_predator_prey_frame(**{**common, "occluders": ((0, 0, float("nan"), 10),)})
    with pytest.raises(ValueError, match="refuges"):
        step_predator_prey_frame(**{**common, "refuges": ((0, 0, 10),)})

