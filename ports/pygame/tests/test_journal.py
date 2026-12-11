from dataclasses import dataclass

from orca_game.journal import (
    REALM_REWARDS,
    SPECIES_CATALOG,
    nearest_species,
    realm_progress,
    sanitize_species_ids,
)
from orca_game.save_data import SAVE_VERSION, default_save, migrate_save, validate_save


@dataclass
class Target:
    x: float
    y: float
    type: str = "walker"
    w: float = 20
    h: float = 20
    dead: bool = False


def test_catalogue_matches_seven_realms_and_stable_discovery_ids():
    assert len(REALM_REWARDS) == 7
    assert len(SPECIES_CATALOG) == 22
    assert len({entry[0] for entry in SPECIES_CATALOG}) == 22
    assert "antarctic-icefish" in sanitize_species_ids(["antarctic-icefish", "unknown", "reef-crab"])


def test_realm_progress_awards_marking_only_when_every_entry_is_logged():
    empty = realm_progress([])
    assert empty[0][1:] == (0, 5, "Coral Bloom", "✿", False)
    coral_ids = [entry[0] for entry in SPECIES_CATALOG if entry[2] == "Coral Coast"]
    complete = realm_progress(coral_ids)
    assert complete[0][1] == complete[0][2] == 5
    assert complete[0][-1] is True


def test_sonar_scan_selects_nearest_unknown_and_ignores_dead_targets():
    far = Target(500, 0, type="flyer")
    near = Target(80, 0, type="walker")
    dead = Target(5, 0, type="shooter", dead=True)
    found = nearest_species([far, near, dead], [], (0, 0), [], radius=200)
    assert found[0][0] == "reef-crab"
    found_next = nearest_species([near, far], [], (0, 0), ["reef-crab"], radius=600)
    assert found_next[0][0] == "reef-fish"


def test_journal_discoveries_are_validated_and_v7_saves_migrate():
    data = default_save()
    assert data["version"] == SAVE_VERSION
    assert data["journal_species"] == []
    data["journal_species"] = ["reef-crab", "reef-crab"]
    valid, errors = validate_save(data)
    assert not valid and any("journal_species" in error for error in errors)

    old = default_save()
    old["version"] = 7
    old.pop("journal_species")
    migrated = migrate_save(old)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["journal_species"] == []



def test_sonar_discovery_flows_into_journal_and_persists(tmp_path):
    from orca_game.game import Game
    from orca_game.presentation import Presentation
    from orca_game.save_data import SaveDataStore

    game = Game(level_number=1)
    game.walkers.enemies = [Target(game.player.x, game.player.y, type="walker")]
    game._record_journal_scan(game.player)

    assert game.journal_discovered == {"reef-crab"}
    assert game.journal_events == [{"id": "reef-crab", "name": "Reef crab", "kind": "creature"}]

    presentation = Presentation()
    presentation.mode = "playing"
    presentation.observe(game)
    assert presentation.journal_species == {"reef-crab"}
    assert game.journal_events == []

    # The profile store is the same persistence boundary used by autosave.
    presentation.journal_species.update({"coral-warden", "antarctic-icefish"})
    store = SaveDataStore(tmp_path / "journal-progress.json")
    assert store.save_if_changed(presentation.export_progress())

    restored = Presentation()
    restored.restore_progress(SaveDataStore(store.path).load())

    assert restored.journal_species == {"reef-crab", "coral-warden", "antarctic-icefish"}
    assert realm_progress(restored.journal_species)[0][-1] is False
    assert realm_progress(restored.journal_species)[4][1] == 1


def test_javascript_profile_journal_discoveries_import_with_stable_ids():
    source = {
        "version": 3,
        "player": {"name": "Diver", "characterType": "orca", "journalSpecies": ["reef-crab", "antarctic-icefish", "not-a-species"]},
        "progression": {"completedLevels": {}, "completedBonusLevels": []},
    }
    migrated = migrate_save(source)
    assert migrated["journal_species"] == ["reef-crab", "antarctic-icefish"]
