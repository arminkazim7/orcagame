"""Requirements: OG-PERSIST-005."""

import copy
from dataclasses import asdict

import pytest

from orca_game.bonus_runtime import EchoEncounter
from orca_game.game import Game
from orca_game.javascript_live_import import convert_javascript_live_save
from orca_game.resume_data import restore_game, snapshot_game, validate_resume
from orca_game.save_data import default_save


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
                    "schools": [{
                        "id": "reef-companion-school", "x": 620.0, "y": 326.0,
                        "lureSatisfied": False,
                    }],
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


def _prime_puzzle_from_pygame(source, game):
    puzzle = source["gameplayState"]["world"]["puzzle"]
    puzzle["states"] = dict(game.puzzle.states)
    puzzle["sequenceProgress"] = getattr(
        game.puzzle, "sequence_index",
        getattr(game.puzzle, "sequence_progress", 0),
    )
    puzzle["completed"] = bool(game.puzzle.completed)
    puzzle["schools"] = []
    school = getattr(game.puzzle, "school_actor", None)
    if school is not None:
        puzzle["schools"] = [{
            "id": school.school_id, "x": school.x, "y": school.y,
            "lureSatisfied": False,
        }]
    elif getattr(game.puzzle, "school_runtime", None) is not None:
        puzzle["schools"] = [{
            "id": "glowfish-school", "x": game.puzzle.school_x,
            "y": game.puzzle.school_y, "lureSatisfied": False,
        }]
    elif game.world.number == 11 and hasattr(game.puzzle, "school_x"):
        puzzle["schools"] = [{
            "id": "spore-glowfish", "x": game.puzzle.school_x,
            "y": game.puzzle.school_y,
            "lureSatisfied": bool(game.puzzle.school_lure_satisfied),
        }]


def _js_enemy(enemy):
    aliases = {
        "difficulty_key": "difficultyKey", "direction": "dir",
        "width": "w", "height": "h", "patrol_min": "patrolMin",
        "patrol_max": "patrolMax", "elapsed": "t",
        "hit_flash": "hitFlash", "touch_cooldown": "touchCooldown",
    }
    result = {}
    for key, value in asdict(enemy).items():
        if key == "level":
            continue
        if key == "palette":
            value = "#" + "".join(f"{channel:02x}" for channel in value)
        result[aliases.get(key, key)] = value
    return result


def _js_campaign_boss(boss):
    x, y, width, height = boss.arena
    return {
        "id": boss.id, "world": boss.definition.world,
        "arena": {"x": x, "y": y, "w": width, "h": height},
        "x": boss.x, "y": boss.y, "vx": boss.vx, "vy": 0.0,
        "dir": boss.direction, "w": boss.w, "h": boss.h,
        "health": boss.health, "maxHealth": boss.max_health,
        "attackTimer": boss.attack_timer, "dashState": copy.deepcopy(boss.dash_state),
        "teleportCooldown": 0.0, "minionsSpawned": boss.minions_spawned,
        "phase": boss.phase, "defeated": boss.defeated,
        "defeatTimer": boss.defeat_timer, "hitFlash": boss.hit_flash,
        "difficultyKey": boss.difficulty, "defeatEventSent": boss.defeat_event_sent,
        "attackCount": boss.attack_count, "bonus": None,
    }


def _js_echo_boss(stage, game):
    encounter = EchoEncounter(stage, game.boss_arena, game.difficulty)
    saved = encounter.resume_state()["boss"]
    x, y, width, height = game.boss_arena
    return {
        "id": saved["id"], "world": saved["world"],
        "arena": {"x": x, "y": y, "w": width, "h": height},
        "x": saved["x"], "y": saved["y"], "vx": saved["vx"], "vy": saved["vy"],
        "dir": saved["dir"], "w": saved["w"], "h": saved["h"],
        "health": saved["health"], "maxHealth": saved["max_health"],
        "attackTimer": saved["attack_timer"], "dashState": copy.deepcopy(saved["dash_state"]),
        "phase": saved["phase"], "defeated": saved["defeated"],
        "defeatTimer": saved["defeat_timer"], "hitFlash": saved["hit_flash"],
        "bonus": copy.deepcopy(saved["bonus"]),
    }


def test_javascript_live_snapshot_converts_supported_player_and_puzzle_state():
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


def test_javascript_live_import_restores_coop_only_with_both_actor_snapshots():
    source = javascript_live_save()
    source["gameplayState"]["playerCount"] = 2
    source["gameplayState"]["coop"] = True
    source["gameplayState"]["partner"] = {
        "x": 660.0, "y": 282.0, "vx": -12.0, "vy": 4.0,
        "grounded": True, "facing": "right",
        "characterType": "raccoon", "animationState": "swim",
    }

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, "")
    assert resume["coop"] is True
    assert resume["player"]["character_type"] == "fox"
    assert resume["partner"]["character_type"] == "raccoon"
    assert resume["partner"]["x"] == 660.0
    assert "Co-op stage 1 imported" in note


def test_javascript_live_import_recreates_and_aligns_unsaved_source_coop_partner():
    source = javascript_live_save()
    source["gameplayState"]["playerCount"] = 2

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, "")
    assert resume["coop"] is True
    assert resume["partner"]["character_type"] == "raccoon"
    assert resume["partner"]["x"] == pytest.approx(resume["player"]["x"] + 82.0)
    assert resume["partner"]["y"] == pytest.approx(resume["player"]["y"])
    assert "Co-op stage 1 imported" in note

def test_javascript_live_import_rejects_malformed_active_entities():
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["enemies"].append({"id": "reef-shark"})
    with pytest.raises(ValueError, match="incomplete enemy"):
        convert_javascript_live_save(source, default_save())

    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["projectiles"].append({"x": 1, "y": 2})
    with pytest.raises(ValueError, match="incomplete encounter projectile"):
        convert_javascript_live_save(source, default_save())


def test_javascript_live_import_restores_regular_enemy_entity_by_authored_type_and_state():
    game = Game(level_number=1, difficulty="hard")
    assert game.walkers.enemies
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["enemies"] = [
        _js_enemy(game.walkers.enemies[0])
    ]

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, "")
    saved = resume["encounters"]["walkers"]["enemies"]
    assert len(saved) == 1
    assert saved[0]["id"] == game.walkers.enemies[0].id
    assert saved[0]["type"] == game.walkers.enemies[0].type
    assert saved[0]["x"] == game.walkers.enemies[0].x
    assert "validated encounter entities" in note


def test_javascript_live_import_restores_player_and_enemy_projectiles():
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["projectiles"] = [
        {
            "id": 81, "x": 450.0, "y": 240.0, "vx": 190.0, "vy": -25.0,
            "owner": "player", "damage": 2, "radius": 5.0,
            "gravity": 0.0, "color": "#ffe066", "ttl": 3.0,
        },
        {
            "id": 82, "x": 620.0, "y": 260.0, "vx": -140.0, "vy": 25.0,
            "owner": "enemy", "damage": 1, "radius": 6.0,
            "gravity": 120.0, "color": "#ff6b6b", "ttl": 4.0,
        },
    ]

    resume, _ = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, "")
    assert len(resume["projectiles"]) == 1
    assert resume["projectiles"][0]["x"] == 450.0
    assert len(resume["encounters"]["walkers"]["projectiles"]) == 1
    assert resume["encounters"]["walkers"]["projectiles"][0]["x"] == 620.0


def test_javascript_live_import_rejects_unknown_projectile_owner_identity():
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["projectiles"] = [{
        "id": 82, "x": 620.0, "y": 260.0, "vx": -140.0, "vy": 25.0,
        "owner": "enemy", "ownerId": "missing-guardian", "damage": 1, "radius": 6.0,
        "gravity": 120.0, "color": "#ff6b6b", "ttl": 4.0,
    }]

    resume, note = convert_javascript_live_save(source, default_save())

    assert "unknown firing entity" in note
    assert validate_resume(resume) == (True, "")


def test_javascript_live_import_routes_explicit_hostile_projectile_owners():
    game = Game(level_number=3, difficulty="easy")
    source = javascript_live_save()
    source["difficulty"] = "easy"
    world = source["gameplayState"]["world"]
    world["level"] = 3
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[2]
    _prime_puzzle_from_pygame(source, game)
    source.pop("checkpoint", None)
    enemy = _js_enemy(game.walkers.enemies[0])
    enemy.update({"id": 73, "type": "shooter", "fireCooldown": 2.0, "fireTimer": 1.0, "range": 360.0})
    world["encounter"]["enemies"] = [enemy]
    boss = game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
    world["encounter"]["bosses"] = [_js_campaign_boss(boss)]
    world["encounter"]["activeBossId"] = boss.id
    world["encounter"]["projectiles"] = [
        {"id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
         "owner": "enemy", "ownerId": 73, "damage": 1, "radius": 5.0,
         "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0},
        {"id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
         "owner": "enemy", "ownerId": boss.id, "damage": 1, "radius": 6.0,
         "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0},
    ]
    source["progression"]["unlockedLevels"] = [3]

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert len(resume["encounters"]["walkers"]["projectiles"]) == 1
    assert resume["encounters"]["walkers"]["projectiles"][0]["x"] == 410.0
    assert len(resume["encounters"]["bosses"]["projectiles"]) == 1
    assert resume["encounters"]["bosses"]["projectiles"][0]["x"] == 620.0

    legacy = copy.deepcopy(source)
    for projectile in legacy["gameplayState"]["world"]["encounter"]["projectiles"]:
        projectile.pop("ownerId")
    _, legacy_note = convert_javascript_live_save(legacy, default_save())
    assert "do not identify whether they belong" in legacy_note


def test_javascript_live_import_restores_regular_guardian_snapshot():
    game = Game(level_number=3, difficulty="easy")
    game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
    source = javascript_live_save()
    source["difficulty"] = "easy"
    source["progression"]["unlockedLevels"] = [3]
    source.pop("checkpoint", None)
    world = source["gameplayState"]["world"]
    world["level"] = 3
    world["puzzle"]["id"] = "heart-of-the-reef"
    _prime_puzzle_from_pygame(source, game)
    world["encounter"]["bosses"] = [_js_campaign_boss(game.bosses.boss)]
    world["encounter"]["activeBossId"] = game.bosses.boss.id

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["encounters"]["bosses"]["boss"]["id"] == game.world.boss_id
    assert resume["encounters"]["boss_started"] is True


@pytest.mark.parametrize(("save_version", "encounter_version"), [(1, 1), (2, 2)])
def test_javascript_live_import_normalizes_legacy_encounters_and_boss_ids(save_version, encounter_version):
    game = Game(level_number=3, difficulty="easy")
    game.bosses.spawn(game.world.boss_id, game.difficulty, game.boss_arena)
    source = javascript_live_save()
    source["version"] = save_version
    source["difficulty"] = "easy"
    source["progression"]["unlockedLevels"] = [3]
    source.pop("checkpoint", None)
    world = source["gameplayState"]["world"]
    world["level"] = 3
    world["puzzle"]["id"] = "heart-of-the-reef"
    _prime_puzzle_from_pygame(source, game)
    boss_state = _js_campaign_boss(game.bosses.boss)
    boss_state["id"] = "boss-w1"
    boss_state.pop("bonus", None)
    encounter = world["encounter"]
    encounter["schemaVersion"] = encounter_version
    encounter["bosses"] = [boss_state]
    encounter.pop("activeBossId", None)
    encounter["activeBossWorld"] = 1

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["encounters"]["bosses"]["boss"]["id"] == "coral-warden"
    assert resume["encounters"]["boss_started"] is True


def test_javascript_live_import_falls_back_for_unknown_encounter_schema():
    source = javascript_live_save()
    source["gameplayState"]["world"]["encounter"]["schemaVersion"] = 4

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "encounter schema is unsupported" in note
    assert "profile/progression imported only" in note


def test_javascript_live_import_restores_progressed_puzzle_states_by_device_id():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["states"]["outer-bud"] = True

    resume, _ = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, "")
    assert resume["puzzle_state"]["states"]["outer-bud"] is True


def test_javascript_live_import_rejects_unknown_puzzle_device_ids():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["states"]["unmapped-device"] = True

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "unmapped-device" in note
    assert "profile/progression imported only" in note

def test_javascript_live_import_rejects_unmapped_dynamic_puzzle_objects():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["objects"] = {"pearl-shell": {"x": 2, "y": 3}}

    resume, note = convert_javascript_live_save(source, default_save())
    assert resume is None
    assert "objects" in note


def test_javascript_live_import_does_not_infer_second_actor_from_saved_local_coop_preference():
    source = javascript_live_save()
    source["gameplayState"].pop("playerCount")
    source["settings"] = {"localCoopEnabled": True}

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "does not record whether this run was solo or local co-op" in note


def test_javascript_live_import_refuses_unknown_player_count():
    source = javascript_live_save()
    del source["gameplayState"]["playerCount"]

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "does not record whether this run was solo or local co-op" in note


def test_javascript_live_import_refuses_explicit_two_player_count_with_conflicting_solo_metadata():
    source = javascript_live_save()
    source["gameplayState"]["playerCount"] = 2
    source["gameplayState"]["players"] = [
        {"x": 400, "y": 260, "vx": 0, "vy": 0, "grounded": False, "facing": "right"},
    ]

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "conflicting solo/co-op metadata" in note
    assert "profile/progression imported only" in note

def test_javascript_live_import_rejects_mismatched_puzzle_identity():
    source = javascript_live_save()
    source["gameplayState"]["world"]["puzzle"]["id"] = "anemone-gardens"

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "puzzle identity" in note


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
    target_game = Game(level_number=level, difficulty="hard")
    _prime_puzzle_from_pygame(source, target_game)
    # Supply the extra live actor records required by stages whose JS save
    # snapshots carry an ecosystem school or a companion actor.
    if level == 2:
        world["puzzle"]["schools"] = [{
            "id": "glowfish-school", "x": 460.0, "y": 340.0,
            "lureSatisfied": False,
        }]
    if level in (10, 11, 12):
        companion_ids = {
            10: "kelp-sprite", 11: "spore-sprite", 12: "cathedral-sprite",
        }
        world["puzzle"]["companions"] = {
            companion_ids[level]: {
                "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 0,
                "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
            }
        }
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)
    if level == 13:
        world["breath"] = {"version": 1, "players": []}
    if level in (16, 17, 18):
        # The source survival snapshot is versioned even when no diver has
        # accumulated pressure exposure yet.
        world["pressureDepth"] = {"version": 1, "players": []}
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
    target_game = Game(bonus_stage=stage, difficulty="hard")
    _prime_puzzle_from_pygame(source, target_game)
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
    target_game = Game(bonus_stage=8, difficulty="hard")
    assert target_game.walkers.level.number == 21
    _prime_puzzle_from_pygame(source, target_game)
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



@pytest.mark.parametrize("stage", range(1, 9))
def test_javascript_live_import_restores_echo_and_convergence_guardians(stage):
    game = Game(bonus_stage=stage, difficulty="hard")
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = stage * 3 if stage < 8 else 21
    # The fixture starts at campaign level 1; an Echo snapshot must not carry
    # its level-1 checkpoint into a different stage.
    source.pop("checkpoint", None)
    world["bonusIndex"] = stage if stage < 8 else None
    if stage == 8:
        world["finalStage"] = True
        world.pop("bonusIndex", None)
        source["progression"]["completedBonusLevels"] = list(range(1, 8))
        source["progression"]["bonusCampaignUnlocked"] = True
        source["progression"]["unlockedLevels"] = list(range(1, 22))
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        progress["echo_cleared"] = list(range(1, 8))
        source["player"]["badges"] = list(range(1, 22))
    else:
        world.pop("finalStage", None)
        source["progression"]["bonusCampaignUnlocked"] = True
        source["player"]["badges"] = list(range(1, 22))
        progress = default_save()
        progress["badges"] = list(range(1, 22))
    world["puzzle"]["id"] = (
        "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
    )
    _prime_puzzle_from_pygame(source, game)
    boss_state = _js_echo_boss(stage, game)
    world["encounter"]["bosses"] = [boss_state]
    world["encounter"]["activeBossId"] = boss_state["id"]

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, ""), note
    assert resume["bonus_stage"] == stage
    assert resume["echo_encounter"]["boss"]["id"] == boss_state["id"]
    assert "deterministic snapshot-derived seed" in note

@pytest.mark.parametrize("stage", range(1, 9))
def test_javascript_live_import_restores_echo_regular_enemies_and_owned_projectiles(stage):
    game = Game(bonus_stage=stage, difficulty="hard")
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = stage * 3 if stage < 8 else 21
    world["bonusIndex"] = stage if stage < 8 else None
    if stage == 8:
        world["finalStage"] = True
        world.pop("bonusIndex", None)
        source["progression"]["completedBonusLevels"] = list(range(1, 8))
        source["progression"]["unlockedLevels"] = list(range(1, 22))
        progress = default_save()
        progress["badges"] = list(range(1, 22))
        progress["echo_cleared"] = list(range(1, 8))
    else:
        world.pop("finalStage", None)
        progress = default_save()
        progress["badges"] = list(range(1, 22))
    world["puzzle"]["id"] = (
        "final-convergence-heart" if stage == 8 else ECHO_PUZZLE_IDS[stage - 1]
    )
    source.pop("checkpoint", None)
    source["progression"]["bonusCampaignUnlocked"] = True
    source["player"]["badges"] = list(range(1, 22))
    _prime_puzzle_from_pygame(source, game)

    enemy = game.walkers.enemies[0]
    source_enemy = _js_enemy(enemy)
    world["encounter"]["enemies"] = [source_enemy]
    boss_state = _js_echo_boss(stage, game)
    world["encounter"]["bosses"] = [boss_state]
    world["encounter"]["activeBossId"] = boss_state["id"]
    world["encounter"]["projectiles"] = [
        {
            "id": 80, "x": 410.0, "y": 220.0, "vx": 20.0, "vy": 0.0,
            "owner": "enemy", "ownerId": enemy.id, "damage": 1, "radius": 5.0,
            "gravity": 0.0, "color": "#8ef08e", "ttl": 2.0,
        },
        {
            "id": 81, "x": 620.0, "y": 260.0, "vx": -20.0, "vy": 0.0,
            "owner": "enemy", "ownerId": boss_state["id"], "damage": 1, "radius": 6.0,
            "gravity": 0.0, "color": "#ff6b6b", "ttl": 2.0,
        },
    ]

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, ""), note
    assert len(resume["echo_walkers"]["enemies"]) == 1
    expected_source_level = stage * 3 if stage < 8 else 21
    assert resume["echo_walkers"]["level"] == expected_source_level
    assert len(resume["echo_walkers"]["projectiles"]) == 1
    assert len(resume["echo_encounter"]["projectiles"]) == 1

    restored = Game(bonus_stage=stage, difficulty="hard")
    restore_game(restored, resume)
    assert restored.walkers.resume_state() == resume["echo_walkers"]
    checkpoint = snapshot_game(restored)
    assert validate_resume(checkpoint) == (True, "")
    assert checkpoint["echo_walkers"] == resume["echo_walkers"]


def test_javascript_live_import_derives_repeatable_rng_from_echo_snapshot():
    game = Game(bonus_stage=1, difficulty="hard")
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 3
    world["bonusIndex"] = 1
    world["puzzle"]["id"] = ECHO_PUZZLE_IDS[0]
    source["progression"]["bonusCampaignUnlocked"] = True
    source["player"]["badges"] = list(range(1, 22))
    source.pop("checkpoint", None)
    _prime_puzzle_from_pygame(source, game)
    boss_state = _js_echo_boss(1, game)
    world["encounter"]["bosses"] = [boss_state]
    world["encounter"]["activeBossId"] = boss_state["id"]

    first, first_note = convert_javascript_live_save(copy.deepcopy(source), default_save())
    repeated, repeated_note = convert_javascript_live_save(copy.deepcopy(source), default_save())

    assert validate_resume(first) == (True, ""), first_note
    assert validate_resume(repeated) == (True, ""), repeated_note
    assert first["echo_encounter"]["rng_state"] == repeated["echo_encounter"]["rng_state"]
    assert "deterministic snapshot-derived seed" in first_note

    changed = copy.deepcopy(source)
    changed["gameplayState"]["world"]["encounter"]["bosses"][0]["attackTimer"] += 0.25
    changed_resume, changed_note = convert_javascript_live_save(changed, default_save())

    assert validate_resume(changed_resume) == (True, ""), changed_note
    assert changed_resume["echo_encounter"]["rng_state"] != first["echo_encounter"]["rng_state"]


def test_javascript_live_import_maps_arctic_breath_timers_for_each_diver():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 13
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[12]
    world["breath"] = {
        "version": 1,
        "players": [
            {"playerIndex": 0, "air": 42.0, "graceRemainingMs": 0.0,
             "damageCooldownMs": 1250.0, "warning": True},
        ],
    }
    source["progression"]["unlockedLevels"] = [13]
    source.pop("checkpoint", None)
    game = Game(13)
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["breath_state"]["states"]["0"] == {
        "air": 42.0, "grace_remaining": 0.0,
        "damage_remaining": 1.25, "warning_shown": True,
    }


def test_javascript_live_import_maps_norn_shade_recordings():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 19
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[18]
    world["shadeTraces"] = [
        {"version": 1, "frames": [
            {"t": 0.0, "x": 1000.0, "y": 220.0, "w": 42.0, "h": 42.0,
             "interactDeviceId": None},
            {"t": 50.0, "x": 1050.0, "y": 225.0, "w": 42.0, "h": 42.0,
             "interactDeviceId": "shade-memory-sigil"},
        ]},
        None,
    ]
    source["progression"]["unlockedLevels"] = [19]
    source.pop("checkpoint", None)
    game = Game(19)
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["shade_traces"][0]["frames"][1]["interactDeviceId"] == "shade-memory-sigil"
    assert resume["shade_traces"][1] is None


def test_javascript_live_import_rejects_invalid_norn_shade_recording_safely():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 19
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[18]
    world["shadeTraces"] = [
        {"version": 1, "frames": [
            {"t": 0.0, "x": 1000.0, "y": 220.0, "w": 42.0, "h": 42.0,
             "interactDeviceId": "not-an-authored-device"},
            {"t": 50.0, "x": 1050.0, "y": 225.0, "w": 42.0, "h": 42.0,
             "interactDeviceId": None},
        ]},
        None,
    ]
    source["progression"]["unlockedLevels"] = [19]
    source.pop("checkpoint", None)
    game = Game(19)
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "Norn shade trace is invalid" in note
    assert "profile/progression imported only" in note


def test_javascript_live_import_maps_level_eighteen_pressure_depth_for_each_diver():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 18
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
    world["pressureDepth"] = {
        "version": 1,
        "players": [
            {"playerIndex": 0, "exposure": 100.0, "graceRemainingMs": 0.0,
             "damageCooldownMs": 1250.0, "warning": True},
            {"playerIndex": 1, "exposure": 100.0, "graceRemainingMs": 2500.0,
             "damageCooldownMs": 0.0, "warning": True},
        ],
    }
    source["progression"]["unlockedLevels"] = [18]
    source.pop("checkpoint", None)
    source["gameplayState"]["playerCount"] = 2
    game = Game(18, coop=True)
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["pressure_state"]["player"] == {
        "exposure": 100.0, "grace_remaining": 0.0,
        "damage_cooldown": 1.25, "warning": True,
    }
    assert resume["pressure_state"]["partner"] == {
        "exposure": 100.0, "grace_remaining": 2.5,
        "damage_cooldown": 0.0, "warning": True,
    }


@pytest.mark.parametrize("field,value", [
    ("exposure", 101.0),
    ("graceRemainingMs", 6000.0),
    ("damageCooldownMs", 3000.0),
    ("warning", False),
])
def test_javascript_live_import_rejects_invalid_pressure_depth_without_resume(field, value):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 18
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[17]
    world["pressureDepth"] = {
        "version": 1,
        "players": [
            {"playerIndex": 0, "exposure": 100.0, "graceRemainingMs": 0.0,
             "damageCooldownMs": 1250.0, "warning": True},
        ],
    }
    world["pressureDepth"]["players"][0][field] = value
    source["progression"]["unlockedLevels"] = [18]
    source.pop("checkpoint", None)
    game = Game(18)
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "pressure-depth" in note
    assert "profile/progression imported only" in note





@pytest.mark.parametrize(("school", "expected"), [
    ({"id": "missing-school", "x": 620.0, "y": 326.0, "lureSatisfied": False}, "identity"),
    ({"id": "reef-companion-school", "x": 9000.0, "y": 326.0, "lureSatisfied": False}, "position"),
    ({"id": "reef-companion-school", "x": 620.0, "y": 326.0, "lureSatisfied": True}, "lure"),
    ({"id": "reef-companion-school", "x": 620.0, "y": 326.0, "lureSatisfied": False,
      "members": [{"id": "fish-1", "x": 620.0, "y": 326.0}]}, "member/scatter"),
])
def test_javascript_live_import_rejects_unsupported_authored_school_state(school, expected):
    game = Game(1)
    source = javascript_live_save()
    _prime_puzzle_from_pygame(source, game)
    source["gameplayState"]["world"]["puzzle"]["schools"] = [school]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert expected in note.lower()
    assert "profile/progression imported only" in note


@pytest.mark.parametrize(("level", "bonus_stage", "school_id", "x", "y"), [
    (1, None, "reef-companion-school", 740.0, 318.0),
    (3, None, "reef-heart-companion-school", 910.0, 210.0),
    (None, 1, "tidal-chorus-school", 390.0, 290.0),
    (None, 4, "thornheart-glowfish", 330.0, 275.0),
])
def test_javascript_live_import_maps_authored_anchor_school_and_checkpoint(
    level, bonus_stage, school_id, x, y
):
    if bonus_stage is None:
        game = Game(level)
        source_level = level
        puzzle_id = CAMPAIGN_PUZZLE_IDS[level - 1]
    else:
        game = Game(bonus_stage=bonus_stage)
        source_level = bonus_stage * 3
        puzzle_id = ECHO_PUZZLE_IDS[bonus_stage - 1]
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = source_level
    world["puzzle"]["id"] = puzzle_id
    if bonus_stage is not None:
        world["bonusIndex"] = bonus_stage
        source["progression"]["bonusCampaignUnlocked"] = True
        source["progression"]["unlockedLevels"] = list(range(1, 22))
        source["player"]["badges"] = list(range(1, 22))
        source["progression"]["completedBonusLevels"] = list(range(1, bonus_stage))
    else:
        world.pop("bonusIndex", None)
        source["progression"]["currentLevel"] = level
        source["progression"]["unlockedLevels"] = [level]
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["schools"] = [{
        "id": school_id, "x": x, "y": y, "lureSatisfied": False,
    }]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["authored_school_state"] == {
        "school_id": school_id, "x": x, "y": y,
    }
    restored = (Game(level, difficulty="hard") if bonus_stage is None
                else Game(bonus_stage=bonus_stage, difficulty="hard"))
    restore_game(restored, resume)
    assert restored.puzzle.school_actor.resume_state() == resume["authored_school_state"]


def test_javascript_live_import_maps_level_two_school_anchor():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 2
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
    game = Game(2)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["schools"] = [{
        "id": "glowfish-school", "x": 460.0, "y": 340.0,
        "lureSatisfied": False,
    }]
    source["progression"]["unlockedLevels"] = [2]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    imported = resume["ecosystem_resume"]["school"]
    assert imported["anchor"] == {"x": 460.0, "y": 340.0}
    assert imported["members"][0]["x"] == pytest.approx(442.0)
    assert imported["members"][0]["y"] == pytest.approx(340.0)
    assert imported["state"] == "schooling"


@pytest.mark.parametrize("school,expected", [
    ({"id": "not-the-glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False}, "identity"),
    ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": True}, "lure-arrival"),
    ({"id": "glowfish-school", "x": 9000.0, "y": 340.0, "lureSatisfied": False}, "position"),
    ({"id": "glowfish-school", "x": 460.0, "y": 340.0, "lureSatisfied": False,
      "members": [{"id": "fish-1", "x": 460.0, "y": 340.0}]}, "member/scatter"),
])
def test_javascript_live_import_rejects_unmapped_level_two_school_state(school, expected):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 2
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
    game = Game(2)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["schools"] = [school]
    source["progression"]["unlockedLevels"] = [2]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert expected in note.lower()
    assert "profile/progression imported only" in note



@pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
    (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
    (11, "spore-gardens", "spore-sprite", "central-bloom",
     {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
    (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
])
def test_javascript_live_import_maps_campaign_companion_runtime(
    level, puzzle_id, companion_id, task_device, school
):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = level
    world["puzzle"]["id"] = puzzle_id
    game = Game(level)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["companions"] = {
        companion_id: {
            "x": 510.0, "y": 260.0, "mode": "wait", "taskIndex": 0,
            "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
        }
    }
    if school is not None:
        world["puzzle"]["schools"] = [school]
    source["progression"]["currentLevel"] = level
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["companion_state"] == {
        "id": companion_id, "x": 510.0, "y": 260.0, "mode": "wait",
        "task_index": 0, "owner_index": 0, "wait_x": 520.0, "wait_y": 270.0,
    }
    assert resume["puzzle_state"]["companion_wait_position"] == [520.0, 270.0]
    if school is not None:
        assert resume["puzzle_state"]["school_x"] == school["x"]

    restored_game = Game(level, difficulty="hard")
    restore_game(restored_game, resume)
    assert restored_game.puzzle.companion_position == (510.0, 260.0)
    assert restored_game.puzzle.companion_mode == "wait"
    assert restored_game.puzzle.companion_wait_position == (520.0, 270.0)
    assert restored_game.puzzle.companion_owner is restored_game.player


@pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device"), [
    (10, "tangled-forest", "kelp-sprite", "heart-root-gate"),
    (11, "spore-gardens", "spore-sprite", "central-bloom"),
    (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch"),
])
def test_javascript_live_import_rejects_invalid_campaign_companion_checkpoint(
    level, puzzle_id, companion_id, task_device
):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = level
    world["puzzle"]["id"] = puzzle_id
    game = Game(level)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["companions"] = {
        companion_id: {
            "x": 510.0, "y": 260.0, "mode": "teleport", "taskIndex": 0,
            "ownerIndex": 0, "waitX": 520.0, "waitY": 270.0,
        }
    }
    if level == 11:
        world["puzzle"]["schools"] = [{
            "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
        }]
    source["progression"]["currentLevel"] = level
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "companion mode" in note.lower()
    assert "profile/progression imported only" in note



def test_javascript_live_import_preserves_companion_player_two_ownership():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 10
    world["puzzle"]["id"] = "tangled-forest"
    source["gameplayState"]["playerCount"] = 2
    game = Game(10, coop=True)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["companions"] = {
        "kelp-sprite": {
            "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 0,
            "ownerIndex": 1, "waitX": 510.0, "waitY": 260.0,
        }
    }
    source["progression"]["currentLevel"] = 10
    source["progression"]["unlockedLevels"] = [10]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["coop"] is True
    assert resume["companion_state"]["owner_index"] == 1



@pytest.mark.parametrize(("level", "puzzle_id"), [
    (10, "tangled-forest"),
    (11, "spore-gardens"),
    (12, "kelp-cathedral"),
])
def test_javascript_live_import_rejects_missing_campaign_companion_checkpoint(level, puzzle_id):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = level
    world["puzzle"]["id"] = puzzle_id
    game = Game(level)
    _prime_puzzle_from_pygame(source, game)
    if level == 11:
        world["puzzle"]["schools"] = [{
            "id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False,
        }]
    source["progression"]["currentLevel"] = level
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "companion checkpoint is missing" in note.lower()
    assert "profile/progression imported only" in note



@pytest.mark.parametrize(("level", "puzzle_id", "companion_id", "task_device", "school"), [
    (10, "tangled-forest", "kelp-sprite", "heart-root-gate", None),
    (11, "spore-gardens", "spore-sprite", "central-bloom",
     {"id": "spore-glowfish", "x": 410.0, "y": 285.0, "lureSatisfied": False}),
    (12, "kelp-cathedral", "cathedral-sprite", "root-current-switch", None),
])
def test_javascript_live_import_maps_completed_companion_task_cursor(
    level, puzzle_id, companion_id, task_device, school
):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = level
    world["puzzle"]["id"] = puzzle_id
    game = Game(level)
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["states"][task_device] = True
    world["puzzle"]["companions"] = {
        companion_id: {
            "x": 510.0, "y": 260.0, "mode": "follow", "taskIndex": 1,
            "ownerIndex": 0, "waitX": 510.0, "waitY": 260.0,
        }
    }
    if school is not None:
        world["puzzle"]["schools"] = [school]
    source["progression"]["currentLevel"] = level
    source["progression"]["unlockedLevels"] = [level]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["companion_state"]["task_index"] == 1
    assert resume["puzzle_state"]["states"][task_device] is True


def test_javascript_live_import_falls_back_for_unauthored_campaign_predator_prey_state():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 2
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[1]
    game = Game(2)
    assert game.puzzle.predator_prey_runtime is None
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["schools"] = [{
        "id": "glowfish-school", "x": 460.0, "y": 340.0,
        "lureSatisfied": False,
    }]

    # The JavaScript campaign does not author a Level 2 predator/prey roster.
    # Do not invent a target runtime just to resume an unsupported extension.
    world["puzzle"]["predatorPrey"] = {
        "roster": [], "assignments": [], "huntStates": [], "tickId": 17,
    }
    world["puzzle"]["processedHuntEventIds"] = ["hunt-event-1"]
    source["progression"]["unlockedLevels"] = [2]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert resume is None
    assert "no matching authored Pygame runtime" in note
    assert "profile/progression imported only" in note

@pytest.mark.parametrize(("phase_ms", "expected_active"), [
    (0.0, True),
    (1799.0, True),
    (1800.0, False),
    (4199.0, False),
])
def test_javascript_live_import_maps_level_seventeen_smoker_phase(phase_ms, expected_active):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 17
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
    world["puzzle"]["phases"] = {"smoker-pulse": phase_ms}
    game = Game(17)
    _prime_puzzle_from_pygame(source, game)
    world["pressureDepth"] = {"version": 1, "players": []}
    source["progression"]["unlockedLevels"] = [17]
    source.pop("checkpoint", None)

    resume, note = convert_javascript_live_save(source, default_save())

    assert validate_resume(resume) == (True, ""), note
    assert resume["puzzle_state"]["elapsed_phase_seconds"] == pytest.approx(phase_ms / 1000.0)
    assert resume["puzzle_state"]["phase_active"] is expected_active


@pytest.mark.parametrize(("stage", "phase_id"), [
    (3, "void-tide"),
    (6, "deep-pressure-pulse"),
])
@pytest.mark.parametrize(("phase_ms", "expected_active"), [
    (0.0, True),
    (1399.0, True),
    (1450.0, False),
    (3599.0, False),
])
def test_javascript_live_import_maps_echo_puzzle_phase(stage, phase_id, phase_ms, expected_active):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = stage * 3
    world["bonusIndex"] = stage
    world.pop("finalStage", None)
    world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
    world["puzzle"]["phases"] = {phase_id: phase_ms}
    source.pop("checkpoint", None)
    source["player"]["badges"] = list(range(1, 22))
    source["progression"]["bonusCampaignUnlocked"] = True
    progress = default_save()
    progress["badges"] = list(range(1, 22))
    game = Game(bonus_stage=stage, difficulty="hard")
    _prime_puzzle_from_pygame(source, game)

    resume, note = convert_javascript_live_save(source, progress)

    assert validate_resume(resume) == (True, ""), note
    assert resume["puzzle_state"]["elapsed"] == pytest.approx(phase_ms / 1000.0)
    assert resume["puzzle_state"]["phase_active"] is expected_active
    restored = Game(bonus_stage=stage, difficulty="hard")
    restore_game(restored, resume)
    restored.puzzle.update(0.0)
    assert restored.puzzle.phase_active is expected_active


@pytest.mark.parametrize(("stage", "phase_id"), [
    (3, "void-tide"),
    (6, "deep-pressure-pulse"),
])
def test_javascript_live_import_rejects_echo_phase_outside_period(stage, phase_id):
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = stage * 3
    world["bonusIndex"] = stage
    world.pop("finalStage", None)
    world["puzzle"]["id"] = ECHO_PUZZLE_IDS[stage - 1]
    game = Game(bonus_stage=stage, difficulty="hard")
    _prime_puzzle_from_pygame(source, game)
    world["puzzle"]["phases"] = {phase_id: 3600.0}
    source.pop("checkpoint", None)
    source["player"]["badges"] = list(range(1, 22))
    source["progression"]["bonusCampaignUnlocked"] = True
    progress = default_save()
    progress["badges"] = list(range(1, 22))

    with pytest.raises(ValueError, match="outside its authored period"):
        convert_javascript_live_save(source, progress)


def test_javascript_live_import_rejects_level_seventeen_phase_outside_period():
    source = javascript_live_save()
    world = source["gameplayState"]["world"]
    world["level"] = 17
    world["puzzle"]["id"] = CAMPAIGN_PUZZLE_IDS[16]
    world["puzzle"]["phases"] = {"smoker-pulse": 4200.0}
    game = Game(17)
    _prime_puzzle_from_pygame(source, game)
    source["progression"]["unlockedLevels"] = [17]
    source.pop("checkpoint", None)

    with pytest.raises(ValueError, match="outside its authored period"):
        convert_javascript_live_save(source, default_save())
