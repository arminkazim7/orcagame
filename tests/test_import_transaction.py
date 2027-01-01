"""Requirements referenced by this module: OG-PERSIST-001, OG-PERSIST-002, OG-PERSIST-004."""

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
