from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from orca_game.enemies import WalkerSystem
from orca_game.world import create_campaign_level


PRE_EDITOR_COMMIT = "8a7ed21f25cfa2e48e06188bcd2f4957ffb5b358"


def _spawn_snapshot() -> dict[str, list[dict[str, object]]]:
    snapshot = {}
    for difficulty in ("easy", "hard"):
        for number in range(1, 22):
            walkers = WalkerSystem(
                create_campaign_level(number), difficulty=difficulty
            )
            snapshot[f"{number}:{difficulty}"] = [
                {
                    "type": enemy.type,
                    "x": round(enemy.x, 6),
                    "y": round(enemy.y, 6),
                    "patrol_min": round(enemy.patrol_min, 6),
                    "patrol_max": round(enemy.patrol_max, 6),
                }
                for enemy in walkers.enemies
            ]
    return snapshot


def test_campaign_spawn_snapshot_matches_pre_editor_commit() -> None:
    """Compare every campaign spawn against the reviewed authored-campaign baseline."""
    root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env.setdefault("SDL_VIDEODRIVER", "dummy")
    env.setdefault("SDL_AUDIODRIVER", "dummy")
    script = r"""
import json
from orca_game.enemies import WalkerSystem
from orca_game.world import create_campaign_level
result = {}
for difficulty in ("easy", "hard"):
    for number in range(1, 22):
        system = WalkerSystem(create_campaign_level(number), difficulty=difficulty)
        result[f"{number}:{difficulty}"] = [
            {
                "type": enemy.type,
                "x": round(enemy.x, 6),
                "y": round(enemy.y, 6),
                "patrol_min": round(enemy.patrol_min, 6),
                "patrol_max": round(enemy.patrol_max, 6),
            }
            for enemy in system.enemies
        ]
print(json.dumps(result, sort_keys=True, separators=(",", ":")))
"""
    with tempfile.TemporaryDirectory(prefix="orca-pre-editor-") as directory:
        baseline = Path(directory) / "baseline"
        subprocess.run(
            ["git", "worktree", "add", "--detach", str(baseline), PRE_EDITOR_COMMIT],
            cwd=root, check=True, capture_output=True, text=True,
        )
        try:
            completed = subprocess.run(
                [sys.executable, "-c", script],
                cwd=baseline / "ports" / "pygame",
                env=env, check=True, capture_output=True, text=True,
            )
        finally:
            subprocess.run(
                ["git", "worktree", "remove", "--force", str(baseline)],
                cwd=root, check=False, capture_output=True, text=True,
            )
    assert json.loads(completed.stdout) == _spawn_snapshot()


def test_game_level_number_branches_are_fully_audited() -> None:
    """Pin the complete set of number comparisons; a new branch requires an explicit audit."""
    game_source = (Path(__file__).resolve().parents[1] / "orca_game" / "game.py").read_text()
    actual = {}
    for owner, number in re.findall(
        r"\b(level_number|self\.world\.number)\s*==\s*(\d+)", game_source
    ):
        key = f"{owner}=={number}"
        actual[key] = actual.get(key, 0) + 1
    expected = {
        "level_number==1": 2, "level_number==2": 2, "level_number==3": 2,
        "level_number==4": 2, "level_number==5": 2, "level_number==6": 2,
        "level_number==7": 1, "level_number==8": 2, "level_number==9": 2,
        "level_number==10": 2, "level_number==11": 2, "level_number==12": 2,
        "level_number==13": 2, "level_number==14": 2, "level_number==15": 2,
        "level_number==16": 2, "level_number==17": 2, "level_number==18": 4,
        "level_number==19": 4, "level_number==20": 2, "level_number==21": 2,
        "self.world.number==1": 1, "self.world.number==2": 2,
        "self.world.number==3": 1, "self.world.number==4": 2,
        "self.world.number==5": 2, "self.world.number==6": 2,
        "self.world.number==8": 1, "self.world.number==9": 2,
        "self.world.number==10": 3, "self.world.number==11": 3,
        "self.world.number==12": 2, "self.world.number==13": 1,
        "self.world.number==14": 3, "self.world.number==15": 1,
        "self.world.number==16": 2, "self.world.number==17": 3,
        "self.world.number==18": 3, "self.world.number==19": 2,
        "self.world.number==20": 1, "self.world.number==21": 1,
    }
    assert actual == expected

    package_root = Path(__file__).resolve().parents[1] / "orca_game"
    audited_sites = {}
    for path in package_root.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        matches = re.findall(
            r"\b(?:level_number|(?:self\.)?world\.number|(?:self\.)?level\.number)\s*==\s*\d+",
            source,
        )
        if matches:
            audited_sites[path.relative_to(package_root).as_posix()] = len(matches)
    # Reviewed 2026-12-20. Custom levels use number 0, so every `== N` below is False for them.
    #   game.py / enemies.py : runtime branches audited earlier (enemies.py handles 0 explicitly).
    #   hud.py (13), renderer.py (18 x3), resume_data.py (19): campaign-only visuals/snapshots, skipped for 0.
    #   custom_level.py (53): all inside _campaign_puzzle_snapshot, which runs at import time on the AUTHORED level number.
    #   javascript_live_import.py (4): campaign-only adapters for Level 2/10/11 school and companion cursors and Level 17 phase; custom number 0 never matches.
    # Adding a new site must be reviewed the same way and recorded here.
    assert audited_sites == {
        "game.py": 83, "enemies.py": 1, "hud.py": 1, "renderer.py": 3,
        "resume_data.py": 2, "custom_level.py": 53, "javascript_live_import.py": 4,
    }

    enemy_source = (package_root / "enemies.py").read_text(encoding="utf-8")
    assert re.findall(r"\bself\.level\.number\s*==\s*0", enemy_source) == [
        "self.level.number == 0"
    ]


def test_custom_run_save_guards_block_progress_and_resume_writes() -> None:
    from orca_game.app import _save_campaign_progress, _save_campaign_resume
    from orca_game.custom_level import to_campaign_level
    from orca_game.game import Game

    class RecordingStore:
        def __init__(self):
            self.writes = []

        def save_if_changed(self, value):
            self.writes.append(value)
            return True

    class ForbiddenProgress:
        def export_progress(self):
            raise AssertionError("custom runs must not export campaign progress")

    from orca_game.custom_level import loads_level
    document = {
        "format": "orca-level", "version": 1, "name": "Isolation",
        "realm": "coral-coast", "width": 4800, "height": 840,
        "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {"terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
                  "detail": "#ffe0a8", "style": "coral"},
        "objective": {"type": "reach_exit"}, "boss": None,
        "platforms": [{"id": "floor", "x": 0, "y": 480, "w": 4800, "h": 80}],
        "hazards": [], "decorations": [], "enemies": [], "collectibles": [],
    }
    game = Game(custom_level=to_campaign_level(loads_level(json.dumps(document))))
    game.player.x, game.player.y = 4692, 400
    game._check_exit()
    assert game.level_complete is True
    progress_store = RecordingStore()
    resume_store = RecordingStore()

    assert _save_campaign_progress(progress_store, ForbiddenProgress(), True) is False
    assert _save_campaign_resume(resume_store, game, True) is False
    assert progress_store.writes == []
    assert resume_store.writes == []


def _custom_boss_document(objective):
    return {
        "format": "orca-level", "version": 1, "name": "Boss objective",
        "realm": "coral-coast", "width": 4800, "height": 840,
        "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {"terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
                  "detail": "#ffe0a8", "style": "coral"},
        "objective": objective, "boss": {"id": "coral-warden"},
        "platforms": [{"id": "floor", "x": 0, "y": 480, "w": 4800, "h": 80,
                       "one_way": False, "angle": 0}],
        "hazards": [], "decorations": [],
        "enemies": [{"id": "enemy-a", "type": "walker", "x": 300, "y": 452,
                     "platform": "floor"}],
        "collectibles": [
            {"id": "badge-a", "kind": "badge", "x": 500, "y": 400},
            {"id": "power-a", "kind": "powerup", "power_up": "sea-berry",
             "x": 600, "y": 400},
        ],
    }


@pytest.mark.parametrize("objective", [
    {"type": "reach_exit"},
    {"type": "collect_all_badges"},
    {"type": "collect_n", "count": 1, "target": "powerup"},
    {"type": "defeat_boss"},
    {"type": "defeat_all_enemies"},
])
def test_custom_boss_trigger_and_completion_for_every_objective(objective):
    from orca_game.custom_level import to_campaign_level
    from orca_game.game import Game

    game = Game(
        custom_level=to_campaign_level(_custom_boss_document(objective)),
        custom_objective=objective,
    )
    game.player.x = 0
    kind = objective["type"]

    if kind in {"collect_all_badges", "collect_n", "defeat_all_enemies"}:
        assert not game.puzzle.completed
        game._start_boss_if_ready()
        assert game.boss_started is False
    if kind == "collect_all_badges":
        game.puzzle.collect(game.world.collectibles[0])
    elif kind == "collect_n":
        game.puzzle.collect(game.world.collectibles[1])
    elif kind == "defeat_all_enemies":
        game.puzzle.set_enemies_remaining(0)
    elif kind == "defeat_boss":
        assert not game.puzzle.completed

    game._start_boss_if_ready()
    assert game.boss_started is True
    assert game.bosses.boss is not None

    if kind == "defeat_boss":
        assert not game.puzzle.completed

    # The objective alone is not enough to leave a boss level.
    exit_x, exit_y, _, _ = game.world.exit_bounds
    game.player.x = exit_x
    game.player.y = exit_y
    game._check_exit()
    assert game.level_complete is False

    game.bosses.boss.defeated = True
    game.bosses.boss.defeat_event_sent = True
    if kind == "defeat_all_enemies":
        game.walkers.enemies.clear()
    game._check_exit()

    assert game.puzzle.completed is True
    assert game.level_complete is True


def test_editor_playtest_runs_custom_game_without_campaign_persistence(monkeypatch):
    import pygame
    from orca_game.editor.app import Editor
    import orca_game.game as game_module

    example = Path(__file__).resolve().parents[1] / "examples" / "tutorial_reef.orcalevel.json"
    real_game = game_module.Game
    constructed = []

    def recording_game(*args, **kwargs):
        constructed.append(kwargs)
        return real_game(*args, **kwargs)

    monkeypatch.setattr(game_module, "Game", recording_game)
    quit_event = pygame.event.Event(pygame.QUIT)
    monkeypatch.setattr(pygame.event, "get", lambda: [quit_event])
    editor = Editor(str(example))
    try:
        editor.playtest()
        assert constructed
        assert constructed[0]["custom_level"].number == 0
        assert "Returned from play-test" in editor.message
    finally:
        editor.running = False
        pygame.quit()


def test_custom_mode_blocks_portable_import_from_writing_campaign_stores():
    from orca_game.app import _commit_campaign_import_stores

    class RecordingStore:
        def __init__(self):
            self.writes = []

        def __getattr__(self, name):
            def record(*args, **kwargs):
                self.writes.append((name, args, kwargs))
            return record

    progress_store = RecordingStore()
    resume_store = RecordingStore()
    assert _commit_campaign_import_stores(
        progress_store, resume_store, {"progress": True}, {"level": 1},
        clear_resume=False, custom_mode=True,
    ) is False
    assert progress_store.writes == []
    assert resume_store.writes == []


def test_custom_app_loop_never_writes_campaign_progress_badges_journal_or_resume(
    monkeypatch,
):
    """Exercise the real App loop with recording persistence stores in custom mode."""
    import asyncio
    import pygame
    import orca_game.app as app_module

    example = Path(__file__).resolve().parents[1] / "examples" / "tutorial_reef.orcalevel.json"

    class RecordingStore:
        instances = []

        def __init__(self):
            self.writes = []
            self.reads = 0
            self.last_error = None
            self.__class__.instances.append(self)

        def load(self):
            self.reads += 1
            return {}

        def save_if_changed(self, value):
            self.writes.append(("save_if_changed", value))
            return True

        def clear(self):
            self.writes.append(("clear", None))

    class FakePresentation:
        def __init__(self):
            self.mode = "title"
            self.options = {
                "music_enabled": False, "sound_enabled": False,
                "screen_reader": False,
            }
            from orca_game.save_data import DEFAULT_CONTROL_BINDINGS
            self.control_bindings = {p: dict(v) for p, v in DEFAULT_CONTROL_BINDINGS.items()}
            self.profile_name = "Test"
            self.profile_title = "Ocean Explorer"
            self.profile_palette = "classic"
            self.trail_style = "none"
            self.victory_effect = "bubbles"
            self.palette = "ocean"
            self.custom_run_active = False
            self.save_notice = ""
            self.resume_available = False

        def set_custom_level_entries(self, entries):
            self.entries = entries

        def restore_progress(self, progress):
            self.restored = progress

        def draw(self, screen, game):
            pass

    class FakeAudio:
        def __init__(self, **kwargs):
            pass
        def start_stage(self, game): pass
        def stop_music(self): pass
        def set_music_enabled(self, enabled): pass
        def set_sound_enabled(self, enabled): pass
        def set_paused(self, paused): pass
        def update(self, dt, game): pass
        def dispose(self): pass

    class FakeNarrator:
        available = False
        def __init__(self, enabled): pass
        def set_enabled(self, enabled): pass
        def close(self): pass

    class FakeRenderer:
        def __init__(self): pass
        def draw(self, screen, game): pass

    RecordingStore.instances.clear()
    monkeypatch.setattr(app_module, "SaveDataStore", RecordingStore)
    monkeypatch.setattr(app_module, "ResumeDataStore", RecordingStore)
    monkeypatch.setattr(app_module, "Presentation", FakePresentation)
    monkeypatch.setattr(app_module, "AudioManager", FakeAudio)
    monkeypatch.setattr(app_module, "Narrator", FakeNarrator)
    monkeypatch.setattr(app_module, "Renderer", FakeRenderer)

    pygame.init()
    events = [
        pygame.event.Event(
            pygame.KEYDOWN, {"key": pygame.K_i, "mod": pygame.KMOD_CTRL}
        ),
        pygame.event.Event(
            pygame.KEYDOWN, {"key": pygame.K_e, "mod": pygame.KMOD_CTRL}
        ),
        pygame.event.Event(pygame.QUIT),
    ]
    monkeypatch.setattr(pygame.event, "get", lambda: events)
    try:
        asyncio.run(app_module.main(level_path=str(example)))
    finally:
        pygame.quit()

    assert len(RecordingStore.instances) == 2
    assert all(store.writes == [] for store in RecordingStore.instances)
    assert RecordingStore.instances[0].reads == 1  # Progress is read, never written.
    assert RecordingStore.instances[1].reads == 0  # Resume is not even loaded in custom mode.


def test_custom_boss_waits_for_arena_entry_for_reach_exit_and_defeat_boss():
    from orca_game.custom_level import to_campaign_level
    from orca_game.game import Game

    for objective in ({"type": "reach_exit"}, {"type": "defeat_boss"}):
        document = _custom_boss_document(objective)
        document["enemies"][0]["platform"] = "start-floor"
        document["platforms"] = [{
            "id": "start-floor", "x": 0, "y": 480, "w": 600, "h": 80,
            "one_way": False, "angle": 0,
        }, {
            "id": "boss-floor", "x": 1200, "y": 480, "w": 3600, "h": 80,
            "one_way": False, "angle": 0,
        }]
        game = Game(
            custom_level=to_campaign_level(document),
            custom_objective=objective,
        )
        game.player.x = 80
        game._start_boss_if_ready()
        assert game.boss_started is False
        game.player.x = game.boss_arena[0]
        game._start_boss_if_ready()
        assert game.boss_started is True
