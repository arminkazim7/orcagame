"""Requirements referenced by this module: OG-PERSIST-001, OG-PERSIST-002, OG-PERSIST-004, OG-PERSIST-007."""

import copy

import pytest

from orca_game.import_transaction import commit_import_stores


class FakeSaveStore:
    def __init__(self, value):
        self.value = copy.deepcopy(value)
        self.last_error = None
        self.fail_next_save = False

    def load(self):
        return copy.deepcopy(self.value)

    def save(self, value):
        if self.fail_next_save:
            self.fail_next_save = False
            raise OSError("injected profile write failure")
        self.value = copy.deepcopy(value)
        self.last_error = None


class FakeResumeStore:
    def __init__(self, value):
        self.value = copy.deepcopy(value)
        self.last_error = None
        self.fail_next_save = False

    def load(self):
        return copy.deepcopy(self.value)

    def save_if_changed(self, value):
        if self.fail_next_save:
            self.fail_next_save = False
            self.last_error = "injected resume write failure"
            return False
        self.value = copy.deepcopy(value)
        self.last_error = None
        return True

    def clear(self):
        self.value = None
        self.last_error = None


def test_resume_write_failure_keeps_profile_and_resume_unchanged():
    old_profile = {"name": "old"}
    old_resume = {"level": 1}
    save = FakeSaveStore(old_profile)
    resume = FakeResumeStore(old_resume)
    resume.fail_next_save = True

    with pytest.raises(OSError, match="resume write failure"):
        commit_import_stores(save, resume, {"name": "new"}, {"level": 2})

    assert save.value == old_profile
    assert resume.value == old_resume


def test_profile_write_failure_rolls_resume_back():
    old_profile = {"name": "old"}
    old_resume = {"level": 1}
    save = FakeSaveStore(old_profile)
    resume = FakeResumeStore(old_resume)
    save.fail_next_save = True

    with pytest.raises(OSError, match="profile write failure"):
        commit_import_stores(save, resume, {"name": "new"}, {"level": 2})

    assert save.value == old_profile
    assert resume.value == old_resume


def test_profile_only_import_preserves_existing_resume():
    old_resume = {"level": 4}
    save = FakeSaveStore({"name": "old"})
    resume = FakeResumeStore(old_resume)

    commit_import_stores(save, resume, {"name": "new"}, None)

    assert save.value == {"name": "new"}
    assert resume.value == old_resume


def test_pygame_transfer_clear_is_rolled_back_if_profile_write_fails():
    old_profile = {"name": "old"}
    old_resume = {"level": 7}
    save = FakeSaveStore(old_profile)
    resume = FakeResumeStore(old_resume)
    save.fail_next_save = True

    with pytest.raises(OSError, match="profile write failure"):
        commit_import_stores(save, resume, {"name": "new"}, None, clear_resume=True)

    assert save.value == old_profile
    assert resume.value == old_resume


def test_profile_only_import_does_not_read_or_back_up_resume_store():
    class UnavailableResumeStore(FakeResumeStore):
        _browser = True

        def _local_storage(self):
            raise OSError("resume storage unavailable")

    save = FakeSaveStore({"name": "old"})
    resume = UnavailableResumeStore({"level": 9})
    commit_import_stores(save, resume, {"name": "new"}, None)
    assert save.value == {"name": "new"}
    assert resume.value == {"level": 9}


def test_desktop_backup_is_atomic_and_failure_prevents_any_store_mutation(tmp_path, monkeypatch):
    save = FakeSaveStore({"name": "old"})
    resume = FakeResumeStore({"level": 1})
    source = tmp_path / "profile.json"
    source.write_text('{"name":"old"}', encoding="utf-8")
    save.path = source

    def fail_replace(_source, _target):
        raise OSError("injected backup replacement failure")

    monkeypatch.setattr("orca_game.import_transaction.os.replace", fail_replace)
    with pytest.raises(OSError, match="backup replacement failure"):
        commit_import_stores(save, resume, {"name": "new"}, None)
    assert save.value == {"name": "old"}
    assert resume.value == {"level": 1}
    assert not (tmp_path / "profile.json.bak").exists()
    assert list(tmp_path.iterdir()) == [source]


def test_import_transaction_rejects_ambiguous_resume_action_before_store_reads():
    save = FakeSaveStore({"name": "old"})
    resume = FakeResumeStore({"level": 1})
    with pytest.raises(ValueError, match="unambiguous resume action"):
        commit_import_stores(save, resume, {"name": "new"}, {"level": 2}, clear_resume=True)
    assert save.value == {"name": "old"}
    assert resume.value == {"level": 1}



def test_resume_rollback_failure_is_reported_and_profile_is_still_rolled_back():
    class ResumeFailsDuringRollback(FakeResumeStore):
        def __init__(self, value):
            super().__init__(value)
            self.save_calls = 0

        def save_if_changed(self, value):
            self.save_calls += 1
            if self.save_calls == 2:
                self.last_error = "injected resume rollback failure"
                return False
            return super().save_if_changed(value)

    old_profile = {"name": "old"}
    old_resume = {"level": 1}
    save = FakeSaveStore(old_profile)
    resume = ResumeFailsDuringRollback(old_resume)
    save.fail_next_save = True

    with pytest.raises(OSError, match="resume rollback failed"):
        commit_import_stores(save, resume, {"name": "new"}, {"level": 2})

    assert save.value == old_profile
    assert resume.value == {"level": 2}


def test_profile_rollback_failure_is_reported_after_resume_is_restored():
    class ProfileAlwaysFails(FakeSaveStore):
        def save(self, value):
            raise OSError("injected profile rollback failure")

    old_profile = {"name": "old"}
    old_resume = {"level": 1}
    save = ProfileAlwaysFails(old_profile)
    resume = FakeResumeStore(old_resume)

    with pytest.raises(OSError, match="profile rollback failed"):
        commit_import_stores(save, resume, {"name": "new"}, {"level": 2})

    assert save.value == old_profile
    assert resume.value == old_resume
