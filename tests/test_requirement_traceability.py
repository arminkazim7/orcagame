"""Tests for the requirements traceability guard. Requirements: OG-TOOL-006, OG-TEST-MOD-106."""

from pathlib import Path

from tools.validate_requirement_traceability import owner_document, validate_python_file


def _write(root: Path, path: str, text: str) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def _documents():
    return {
        "orca_game/REQUIREMENTS.md": "**OG-GAME-001 — Game initialization**",
        "tests/REQUIREMENTS.md": "| OG-TEST-MOD-001 | `tests/test_game.py` | Feature assertions |",
        "tools/REQUIREMENTS.md": "| OG-TOOL-006 | tools/validate_requirement_traceability.py | Guard |",
    }


def test_changed_source_requires_a_feature_id_from_its_owner(tmp_path):
    _write(tmp_path, "orca_game/game.py", '"""Requirements: OG-GAME-001."""\n')
    assert validate_python_file(
        "orca_game/game.py", _documents(), tmp_path
    ) == []


def test_source_module_locator_does_not_authorize_feature(tmp_path):
    _write(tmp_path, "orca_game/game.py", '"""Requirements: OG-CORE-MOD-001."""\n')
    errors = validate_python_file("orca_game/game.py", _documents(), tmp_path)
    assert any("module locator IDs do not authorize a feature" in item for item in errors)


def test_changed_test_requires_its_feature_id_and_file_ownership_row(tmp_path):
    _write(
        tmp_path,
        "tests/test_game.py",
        '"""Requirements referenced: OG-TEST-MOD-001, OG-GAME-001."""\n',
    )
    assert validate_python_file(
        "tests/test_game.py", _documents(), tmp_path
    ) == []


def test_changed_test_cannot_use_only_its_module_locator(tmp_path):
    _write(tmp_path, "tests/test_game.py", '"""Requirements: OG-TEST-MOD-001."""\n')
    errors = validate_python_file("tests/test_game.py", _documents(), tmp_path)
    assert any("at least one feature/tool/asset requirement ID" in item for item in errors)


def test_unknown_requirement_id_is_rejected(tmp_path):
    _write(tmp_path, "orca_game/game.py", '"""Requirements: OG-GAME-999."""\n')
    errors = validate_python_file("orca_game/game.py", _documents(), tmp_path)
    assert any("requirement IDs not defined in owning document" in item for item in errors)


def test_root_python_artifacts_resolve_to_their_owning_documents():
    assert owner_document("main.py") == "AGENTS.md"
    assert owner_document("conftest.py") == "tests/REQUIREMENTS.md"
    assert owner_document("review_004_orca_game_world_map.py") == "tools/REQUIREMENTS.md"

