"""Requirements referenced by this module: OG-APP-001, OG-APP-002, OG-APP-003, OG-APP-004, OG-APP-005, OG-APP-006, OG-APP-008."""

from __future__ import annotations

from types import SimpleNamespace

from orca_game.app import AppController
from orca_game.presentation import Presentation


class FakeStore:
    last_error = None

    def load(self):
        return None


def test_controller_rejects_invalid_custom_run_without_replacing_game(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    presentation.custom_level_entries = [
        {"path": "broken.orcalevel.json", "valid": True, "status": "Ready"}
    ]
    controller = AppController(presentation, FakeStore(), tmp_path)
    current = SimpleNamespace(stopped=False)

    def fail_load(_path):
        raise ValueError("invalid level")

    monkeypatch.setattr(app, "create_custom_level_game", fail_load)

    result = controller.start_custom_run("broken.orcalevel.json", current)

    assert result is None
    assert controller.custom_mode is False
    assert controller.game is None
    assert current.stopped is False
    assert presentation.custom_level_entries[0]["valid"] is False
    assert "invalid level" in presentation.save_notice


def test_controller_enters_and_leaves_custom_run(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    controller = AppController(presentation, FakeStore(), tmp_path)
    previous = SimpleNamespace(stopped=False)
    previous.stop = lambda: setattr(previous, "stopped", True)
    candidate = SimpleNamespace(
        custom_resume_path=tmp_path / "level.resume.json",
        custom_resume_id="level-id",
        deaths=2,
        level_complete=False,
        stopped=False,
    )
    candidate.stop = lambda: setattr(candidate, "stopped", True)
    custom_store = FakeStore()

    monkeypatch.setattr(app, "create_custom_level_game", lambda _path: candidate)
    monkeypatch.setattr(app, "CustomResumeDataStore", lambda *_args: custom_store)
    monkeypatch.setattr(app, "_save_campaign_resume", lambda *_args: False)
    monkeypatch.setattr(app, "_save_custom_resume", lambda *_args: True)
    monkeypatch.setattr(app, "scan_custom_levels", lambda _path: [])

    result = controller.start_custom_run("level.orcalevel.json", previous)

    assert result is candidate
    assert previous.stopped is True
    assert controller.game is candidate
    assert controller.custom_mode is True
    assert controller.custom_resume_store is custom_store
    assert presentation.mode == "playing"
    assert presentation.custom_run_active is True

    controller.leave_custom_run(candidate)

    assert candidate.stopped is True
    assert controller.game is None
    assert controller.custom_mode is False
    assert controller.custom_resume_store is None
    assert presentation.custom_run_active is False



def test_controller_preserves_campaign_checkpoint_when_entering_custom_run(
    monkeypatch, tmp_path,
):
    import orca_game.app as app

    presentation = Presentation()
    controller = AppController(presentation, FakeStore(), tmp_path)
    previous = SimpleNamespace(stopped=False)
    previous.stop = lambda: setattr(previous, "stopped", True)
    candidate = SimpleNamespace(
        custom_resume_path=tmp_path / "level.resume.json",
        custom_resume_id="level-id",
        deaths=0,
        level_complete=False,
    )
    candidate.stop = lambda: None
    custom_store = FakeStore()
    campaign_snapshot = {"level": 4, "score": 120}

    monkeypatch.setattr(app, "create_custom_level_game", lambda _path: candidate)
    monkeypatch.setattr(app, "CustomResumeDataStore", lambda *_args: custom_store)
    monkeypatch.setattr(app, "_save_campaign_resume", lambda *_args: True)
    monkeypatch.setattr(app, "snapshot_game", lambda _game: campaign_snapshot)

    result = controller.start_custom_run("level.orcalevel.json", previous, None)

    assert result is candidate
    assert controller.resume_snapshot == campaign_snapshot
    assert presentation.resume_available is True
    assert controller.custom_mode is True
    assert previous.stopped is True


def test_controller_does_not_replace_campaign_checkpoint_when_save_is_skipped(
    monkeypatch, tmp_path,
):
    import orca_game.app as app

    presentation = Presentation()
    controller = AppController(presentation, FakeStore(), tmp_path)
    previous = SimpleNamespace(stopped=False)
    previous.stop = lambda: setattr(previous, "stopped", True)
    candidate = SimpleNamespace(
        custom_resume_path=tmp_path / "level.resume.json",
        custom_resume_id="level-id",
        deaths=0,
        level_complete=False,
    )
    candidate.stop = lambda: None
    monkeypatch.setattr(app, "create_custom_level_game", lambda _path: candidate)
    monkeypatch.setattr(app, "CustomResumeDataStore", lambda *_args: FakeStore())
    monkeypatch.setattr(app, "_save_campaign_resume", lambda *_args: False)

    existing_snapshot = {"level": 2, "score": 80}
    result = controller.start_custom_run(
        "level.orcalevel.json", previous, existing_snapshot,
    )

    assert result is candidate
    assert controller.resume_snapshot == existing_snapshot
    assert controller.custom_mode is True



def test_controller_applies_valid_import_and_updates_campaign_state(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    presentation.restore_progress = lambda _progress: None
    controller = AppController(presentation, FakeStore(), tmp_path)
    current = SimpleNamespace(stopped=False)
    current.stop = lambda: setattr(current, "stopped", True)
    imported_game = SimpleNamespace(deaths=3)
    imported_game.stop = lambda: None
    snapshot = {"level": 3}

    monkeypatch.setattr(
        app, "parse_portable_save",
        lambda _source: ({"profile": "imported"}, snapshot, "Pygame transfer"),
    )
    monkeypatch.setattr(app, "_build_campaign_game", lambda _snapshot: imported_game)
    monkeypatch.setattr(app, "_commit_campaign_import_stores", lambda *_args, **_kwargs: True)
    monkeypatch.setattr(app, "_apply_presentation_profile", lambda *_args: None)

    game, resume = controller.apply_import("valid save", current, {"level": 1}, FakeStore())

    assert current.stopped is True
    assert game is imported_game
    assert resume is None
    assert controller.game is imported_game
    assert controller.resume_snapshot is None
    assert presentation.resume_available is False
    assert presentation.save_notice == "Save imported."


def test_controller_rejects_failing_import_without_touching_stores(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    controller = AppController(presentation, FakeStore(), tmp_path)
    current = SimpleNamespace(stopped=False)
    calls = []

    def fail_parse(_source):
        raise ValueError("malformed save")

    monkeypatch.setattr(app, "parse_portable_save", fail_parse)
    monkeypatch.setattr(
        app, "_commit_campaign_import_stores",
        lambda *_args, **_kwargs: calls.append("commit") or True,
    )

    game, resume = controller.apply_import(
        "broken save", current, {"level": 2}, FakeStore(),
    )

    assert game is current
    assert resume == {"level": 2}
    assert current.stopped is False
    assert calls == []
    assert "malformed save" in presentation.save_notice



def test_controller_campaign_autosave_uses_configured_interval(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    presentation.mode = "playing"
    presentation.observe_calls = 0
    presentation.observe = lambda _game: setattr(
        presentation, "observe_calls", presentation.observe_calls + 1
    )
    controller = AppController(presentation, FakeStore(), tmp_path)
    game = SimpleNamespace(level_complete=False, is_boss_mode=False)
    saves = []
    monkeypatch.setattr(
        app, "_save_campaign_resume",
        lambda *_args: saves.append("save") or True,
    )
    save_store = FakeStore()

    controller.update_frame(game, app.AUTOSAVE_INTERVAL_SECONDS / 2, save_store)

    assert saves == []
    assert controller.resume_save_elapsed == app.AUTOSAVE_INTERVAL_SECONDS / 2

    controller.update_frame(game, app.AUTOSAVE_INTERVAL_SECONDS / 2, save_store)

    assert saves == ["save"]
    assert controller.resume_save_elapsed == 0.0
    assert presentation.observe_calls == 2


def test_controller_custom_autosave_uses_configured_interval(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    presentation.mode = "playing"
    controller = AppController(presentation, FakeStore(), tmp_path)
    controller.custom_mode = True
    controller.custom_resume_store = FakeStore()
    game = SimpleNamespace(level_complete=False)
    saves = []
    monkeypatch.setattr(
        app, "_save_custom_resume",
        lambda *_args: saves.append("save") or True,
    )

    controller.update_frame(game, app.AUTOSAVE_INTERVAL_SECONDS / 2, FakeStore())
    assert saves == []

    controller.update_frame(game, app.AUTOSAVE_INTERVAL_SECONDS / 2, FakeStore())

    assert saves == ["save"]
    assert controller.resume_save_elapsed == 0.0



def test_controller_routes_shade_shortcut_through_event_handler(monkeypatch, tmp_path):
    import pygame
    import orca_game.app as app

    presentation = Presentation()
    presentation.mode = "playing"
    controller = AppController(presentation, FakeStore(), tmp_path)
    game = SimpleNamespace(
        partner=None,
        input=SimpleNamespace(bindings={}),
        partner_input=SimpleNamespace(accepts_key=lambda _key: False),
        handle_shade_key=lambda key: key == "r",
    )
    game.input.release_key = lambda _key: None
    game.partner_input.release_key = lambda _key: None
    monkeypatch.setattr(app, "_configure_game_bindings", lambda *_args: None)

    event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r, mod=0)
    result, resume = controller.handle_event(event, game, None, FakeStore())

    assert result is game
    assert resume is None


def test_controller_routes_character_shortcut_through_event_handler(monkeypatch, tmp_path):
    import pygame
    import orca_game.app as app
    from orca_game.presentation import CHARACTERS

    presentation = Presentation()
    presentation.mode = "playing"
    controller = AppController(presentation, FakeStore(), tmp_path)
    game = SimpleNamespace(
        partner=None,
        input=SimpleNamespace(bindings={}),
        selected=None,
        select_character=lambda character: setattr(game, "selected", character),
    )
    monkeypatch.setattr(app, "_configure_game_bindings", lambda *_args: None)

    event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1, mod=0)
    result, resume = controller.handle_event(event, game, None, FakeStore())

    assert result is game
    assert resume is None
    assert game.selected == CHARACTERS[0]


def test_controller_queues_only_valid_browser_upload_text(tmp_path):
    presentation = Presentation()
    controller = AppController(presentation, FakeStore(), tmp_path)
    controller.browser_import_pending = True

    controller.receive_browser_upload(SimpleNamespace(
        mimetype="application/json", text='{"format":"orca"}',
    ))

    assert controller.browser_import_pending is False
    assert controller.pending_import_source == '{"format":"orca"}'
    assert presentation.mode == "import_confirm"

    controller.browser_import_pending = True
    controller.receive_browser_upload(SimpleNamespace(
        mimetype="image/png", text="not json",
    ))

    assert controller.browser_import_pending is False
    assert controller.pending_import_source == '{"format":"orca"}'
    assert "choose a JSON" in presentation.save_notice



def test_controller_uses_injected_desktop_import_picker(tmp_path):
    import pygame

    presentation = Presentation()
    controller = AppController(
        presentation, FakeStore(), tmp_path,
        file_picker={"pick_desktop_import_text": lambda: '{"portable":"save"}'},
    )
    event = pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_i, mod=pygame.KMOD_CTRL,
    )

    game, resume = controller.handle_event(event, None, None, FakeStore())

    assert game is None
    assert resume is None
    assert controller.pending_import_source == '{"portable":"save"}'
    assert presentation.mode == "import_confirm"


def test_controller_update_owns_clock_audio_and_autosave_tick(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    presentation.mode = "playing"
    controller = AppController(presentation, FakeStore(), tmp_path)
    calls = []
    game = SimpleNamespace(
        update=lambda dt: calls.append(("game", dt)),
    )
    audio = SimpleNamespace(
        start_stage=lambda _game: calls.append(("start",)),
        stop_music=lambda: calls.append(("stop",)),
        set_music_enabled=lambda value: calls.append(("music", value)),
        set_sound_enabled=lambda value: calls.append(("sound", value)),
        set_paused=lambda value: calls.append(("paused", value)),
        update=lambda dt, _game: calls.append(("audio", dt)),
    )
    clock = SimpleNamespace(tick=lambda _fps: 100)
    monkeypatch.setattr(
        controller, "update_frame",
        lambda _game, dt, _store: calls.append(("autosave", dt)),
    )

    dt = controller.update(game, clock, audio, FakeStore())

    assert dt == app.MAX_FRAME_DELTA_SECONDS
    assert ("game", dt) in calls
    assert ("audio", dt) in calls
    assert ("autosave", dt) in calls
    assert calls[0] == ("start",)

def test_controller_export_preserves_campaign_checkpoint_during_boss_mode(monkeypatch, tmp_path):
    import orca_game.app as app

    presentation = Presentation()
    captured = {}
    controller = AppController(
        presentation, FakeStore(), tmp_path,
        file_picker={
            "is_browser": lambda: True,
            "download_browser_text": lambda _text: "campaign-save.json",
        },
    )
    monkeypatch.setattr(
        app, "snapshot_game",
        lambda _game: (_ for _ in ()).throw(AssertionError("boss mode is not a resumable campaign run")),
    )
    monkeypatch.setattr(
        app, "create_portable_save",
        lambda progress, resume: captured.update(progress=progress, resume=resume) or {"format": "test"},
    )
    boss_mode = SimpleNamespace(
        level_complete=False, is_tide_trial=False, is_boss_mode=True,
    )
    previous_campaign_checkpoint = {"level": 4, "score": 120}

    controller.export_save(boss_mode, previous_campaign_checkpoint)

    assert captured["resume"] == previous_campaign_checkpoint
    assert presentation.save_notice == "Save exported: campaign-save.json"
