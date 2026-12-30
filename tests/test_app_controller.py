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
