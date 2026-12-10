import copy

import pytest

from orca_game.javascript_live_import import convert_javascript_live_save
from orca_game.save_data import default_save
from orca_game.resume_data import validate_resume


def javascript_live_save():
    return {
        "version": 3,
        "player": {
            "name": "Live Diver",
            "colour": "#168AAD",
            "characterType": "fox",
            "badges": [1],
            "journalSpecies": [],
        },
        "difficulty": "hard",
        "progression": {
            "currentLevel": 1,
            "unlockedLevels": [1],
            "bonusCampaignUnlocked": False,
            "completedBonusLevels": [],
        },
        "score": 1250,
        "lives": 2,
        "deathCount": 3,
        "activePowerUp": "double-shot",
        "powerUpProtectionHits": 0,
        "checkpoint": {"x": 240, "y": 390, "id": "reef-checkpoint", "level": 1},
        "gameplayState": {
            "playerCount": 1,
            "player": {
                "x": 520.5,
                "y": 275.25,
                "vx": 42.0,
                "vy": -13.5,
                "grounded": False,
                "facing": "left",
                "characterType": "fox",
                "animationState": "swim",
            },
            "world": {
                "level": 1,
                "elapsed": 37.5,
                "cameraX": 0,
                "completed": False,
                "collectibles": [],
                "puzzle": {
                    "id": "living-reef",
                    "states": {"outer-bud": False, "bubble-vent": False},
                    "objects": {},
                    "iceFloeAngles": {},
                    "waterLevels": {},
                    "kelpGrowth": {},
                    "shootableTimers": {},
                    "phases": {},
                    "plateHoldTimes": {},
                    "schools": [],
                    "companions": {},
                    "sequenceProgress": 0,
                    "completed": False,
                },
                "encounter": {
                    "schemaVersion": 3,
                    "activeBossId": None,
                    "enemies": [],
                    "projectiles": [],
                    "particles": [],
                    "bosses": [],
                },
            },
        },
    }


def test_javascript_live_snapshot_converts_shared_player_state_only_when_puzzle_is_pristine():
    source = javascript_live_save()
    progress = default_save()
    progress["badges"] = [1]

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, "")
    assert resume["level"] == 1
    assert resume["difficulty"] == "hard"
    assert resume["player"]["x"] == 520.5
    assert resume["player"]["y"] == 275.25
    assert resume["player"]["vx"] == 42.0
    assert resume["player"]["vy"] == -13.5
    assert resume["player"]["facing"] == -1
    assert resume["player"]["character_type"] == "fox"
    assert resume["lives"] == 2
    assert resume["score"] == 1250
    assert resume["deaths"] == 3
    assert resume["elapsed_seconds"] == 37.5
    assert resume["checkpoint"] == [240.0, 390.0]
    assert "Solo stage 1 imported" in note
    assert resume["puzzle_state"]["states"]["outer-bud"] is False


def test_javascript_live_import_keeps_profile_only_saves_supported():
    source = javascript_live_save()
    del source["gameplayState"]["world"]

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "No active" in note


@pytest.mark.parametrize("field,value", [
    ("x", float("nan")),
    ("y", "outside"),
])
def test_javascript_live_import_rejects_malformed_player_without_mutating_progress(field, value):
    source = javascript_live_save()
    source["gameplayState"]["player"][field] = value
    progress = default_save()
    before = copy.deepcopy(progress)

    with pytest.raises(ValueError):
        convert_javascript_live_save(source, progress)

    assert progress == before


def test_javascript_live_import_rejects_completed_or_inconsistent_world_safely():
    source = javascript_live_save()
    source["gameplayState"]["world"]["completed"] = True

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "completed stage" in note


def test_javascript_live_import_rejects_coop_instead_of_downgrading_to_solo():
    source = javascript_live_save()
    source["gameplayState"]["coop"] = True

    resume, note = convert_javascript_live_save(source, default_save())
    assert resume is None
    assert "co-op" in note
    assert "profile/progression imported only" in note


@pytest.mark.parametrize("encounter_field,entry", [
    ("enemies", {"id": "reef-shark"}),
    ("projectiles", {"x": 1, "y": 2}),
    ("bosses", {"id": "coral-warden"}),
])
def test_javascript_live_import_rejects_unmapped_active_encounters(encounter_field, entry):
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"][encounter_field].append(entry)

    resume, note = convert_javascript_live_save(source, default_save())
    assert resume is None
    assert "active enemies, projectiles, or a boss" in note


def test_javascript_live_import_rejects_progressed_puzzle_instead_of_copying_by_type():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["states"]["outer-bud"] = True

    resume, note = convert_javascript_live_save(source, default_save())
    assert resume is None
    assert "puzzle devices have progressed" in note


def test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["objects"] = {"pearl-shell": {"x": 2, "y": 3}}

    resume, note = convert_javascript_live_save(source, default_save())
    assert resume is None
    assert "objects" in note


def test_javascript_live_import_refuses_unknown_player_count():
    source = javascript_live_save()
    del source["gameplayState"]["playerCount"]

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "does not record whether this run was solo or local co-op" in note


def test_javascript_live_import_refuses_explicit_two_player_count():
    source = javascript_live_save()
    source["gameplayState"]["playerCount"] = 2

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "co-op" in note


def test_javascript_live_import_rejects_mismatched_puzzle_identity():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["id"] = "anemone-gardens"

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "puzzle ID does not match stage 1" in note


CAMPAIGN_PUZZLE_IDS = [
    "living-reef", "anemone-gardens", "heart-of-the-reef", "forgotten-entrance",
    "flooded-archives", "colossus-sanctuary", "echo-caverns", "vent-labyrinth",
    "rift-below", "tangled-forest", "spore-gardens", "kelp-cathedral",
    "frozen-labyrinth", "drifting-ice-fields", "aurora-vault", "pressure-stations",
    "black-smoker-fields", "abyssal-engine", "rune-fjords", "roots-of-yggdrasil",
    "ragnarok-sanctum",
]
ECHO_PUZZLE_IDS = [
    "echo-tidal-chorus", "echo-colossus-foundry", "echo-void-hunt",
    "echo-thorn-circuit", "echo-whiteout-prisms", "echo-pressure-cycle",
    "echo-ragnarok-seal",
]


@pytest.mark.parametrize("level", range(1, 22))
def test_campaign_stage_identity_mapping(level):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = level
    world.pop("bonusIndex", None)
    world.pop("finalStage", None)
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[level - 1]
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)
    if level == 13:
        world["breath"] = {}
    if level in (16, 17, 18):
        world["pressureDepth"] = {}
    if level == 19:
        world["shadeTraces"] = [None, None]
    progress = default_save()
    progress["badges"] = [1]

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, "")
    assert resume["bonus_stage"] is None
    assert resume["level"] == level


@pytest.mark.parametrize("stage", range(1, 8))
def test_echo_stage_identity_mapping(stage):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = stage * 3
    world["bonusIndex"] = stage
    world.pop("finalStage", None)
    world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
    source.pop("checkpoint", None)
    progress = default_save()
    progress["badges"] = list(range(1, 22))
    source["player"]["badges"] = list(range(1, 22))
    source["progression"]["bonusCampaignUnlocked"] = True

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, "")
    assert resume["bonus_stage"] == stage


def test_convergence_finale_identity_mapping():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 21
    world["finalStage"] = True
    world.pop("bonusIndex", None)
    world["puzzle"]["id"] = "final-convergence-heart"
    source.pop("checkpoint", None)
    progress = default_save()
    progress["badges"] = list(range(1, 22))
    progress["echo_cleared"] = list(range(1, 8))
    source["player"]["badges"] = list(range(1, 22))
    source["progression"]["bonusCampaignUnlocked"] = True
    source["progression"]["completedBonusLevels"] = list(range(1, 8))

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, "")
    assert resume["bonus_stage"] == 8
