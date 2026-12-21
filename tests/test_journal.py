from dataclasses import dataclass

from orca_game.bosses import BOSS_DEFINITIONS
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
    assert len(SPECIES_CATALOG) == 85
    assert len({entry[0] for entry in SPECIES_CATALOG}) == 85
    assert "antarctic-icefish" in sanitize_species_ids(["antarctic-icefish", "unknown", "reef-crab"])


def test_realm_progress_awards_marking_only_when_every_entry_is_logged():
    empty = realm_progress([])
    assert empty[0][1:] == (0, 14, "Coral Bloom", "✿", False)
    coral_ids = [entry[0] for entry in SPECIES_CATALOG if entry[2] == "Coral Coast"]
    complete = realm_progress(coral_ids)
    assert complete[0][1] == complete[0][2] == 14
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
    presentation.journal_species.update({"coral-warden", "antarctic-icefish", "sea-fan"})
    store = SaveDataStore(tmp_path / "journal-progress.json")
    assert store.save_if_changed(presentation.export_progress())

    restored = Presentation()
    restored.restore_progress(SaveDataStore(store.path).load())

    assert restored.journal_species == {"reef-crab", "coral-warden", "antarctic-icefish", "sea-fan"}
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


def test_friendly_ambient_creatures_have_stable_journal_entries_in_every_realm():
    from orca_game.journal import SPECIES_BY_TYPE
    from orca_game.world import create_campaign_level

    expected = {
        "coral-coast": {"friendly-reef-seahorse", "friendly-bubble-ray"},
        "sunken-ruins": {"friendly-ruin-shrimp", "friendly-ruin-turtle"},
        "deep-sea-trench": {"friendly-abyss-jelly", "friendly-echo-squid"},
        "kelp-forest": {"friendly-kelp-seahorse", "friendly-leaf-ray"},
        "arctic-ice-shelf": {"friendly-ice-seal", "friendly-snow-jelly"},
        "hadal-depths": {"friendly-vent-crab", "friendly-glow-squid"},
        "nordic-realms": {"friendly-rune-fox", "friendly-aurora-ray"},
    }
    for level_number in range(2, 22):
        level = create_campaign_level(level_number)
        kinds = {item.kind for item in level.decorations}
        assert expected[level.world_id] <= kinds
        assert all(kind in SPECIES_BY_TYPE for kind in expected[level.world_id])
        entries = [SPECIES_BY_TYPE[kind] for kind in expected[level.world_id]]
        assert all(entry[2] == level.world_name and entry[3] == "creature" for entry in entries)


def test_sonar_journals_nearest_friendly_ambient_creature():
    from orca_game.journal import nearest_species
    from orca_game.world import Decoration

    ambient = [
        Decoration("friendly-reef-seahorse", 100, 100),
        Decoration("friendly-bubble-ray", 500, 100),
    ]
    found = nearest_species([], [], (100, 100), [], radius=200, ambient=ambient)
    assert found[0][0] == "reef-seahorse"
    assert found[0][3] == "creature"
    next_found = nearest_species([], [], (100, 100), ["reef-seahorse"], radius=600, ambient=ambient)
    assert next_found[0][0] == "bubble-ray"


def test_extra_friendly_creatures_are_spread_across_world_levels():
    from orca_game.journal import SPECIES_BY_TYPE
    from orca_game.world import create_campaign_level

    expected = {
        2: "friendly-reef-octopus",
        4: "friendly-ruin-seahorse",
        7: "friendly-glass-eel",
        10: "friendly-kelp-otter",
        13: "friendly-ice-penguin",
        16: "friendly-vent-shrimp",
        19: "friendly-fjord-whale",
    }
    for level_number, kind in expected.items():
        level = create_campaign_level(level_number)
        assert kind in {item.kind for item in level.decorations}
        entry = SPECIES_BY_TYPE[kind]
        assert entry[2] == level.world_name and entry[3] == "creature"

    for level_number in set(range(1, 22)) - set(expected):
        level = create_campaign_level(level_number)
        kinds = {item.kind for item in level.decorations}
        assert not any(kind in kinds for kind in expected.values())



def test_each_realm_has_six_background_flora_species_and_journal_entries():
    from orca_game.journal import SPECIES_BY_TYPE
    from orca_game.world import create_campaign_level

    expected = {
        "coral-coast": (
            ("flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge"),
            ("flora-sea-fan", "flora-tube-sponge", "flora-pearl-anemone"),
        ),
        "sunken-ruins": (
            ("flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge"),
            ("flora-urn-kelp", "flora-relic-fan", "flora-mosaic-coral"),
        ),
        "deep-sea-trench": (
            ("flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge"),
            ("flora-abyssal-ribbon", "flora-ghost-tube-coral", "flora-lantern-sponge"),
        ),
        "kelp-forest": (
            ("flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom"),
            ("flora-spiral-kelp", "flora-bladderwrack", "flora-seagrass-plume"),
        ),
        "arctic-ice-shelf": (
            ("flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone"),
            ("flora-brinicle-algae", "flora-glacier-ribbon", "flora-frost-star"),
        ),
        "hadal-depths": (
            ("flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss"),
            ("flora-vent-plume", "flora-sulfur-lace", "flora-glass-tubeweed"),
        ),
        "nordic-realms": (
            ("flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom"),
            ("flora-rune-fan", "flora-aurora-lily", "flora-fjord-sea-lace"),
        ),
    }
    seen_by_world = {world_id: set() for world_id in expected}
    for level_number in range(1, 22):
        level = create_campaign_level(level_number)
        primary, secondary = expected[level.world_id]
        species_index = (level_number - 1) % 3
        expected_kinds = {primary[species_index], secondary[species_index]}
        flora = [item for item in level.decorations if item.kind.startswith("flora-")]
        assert {item.kind for item in flora} == expected_kinds
        assert len(flora) == 2
        assert all(item.y <= 255 for item in flora)
        for kind in expected_kinds:
            entry = SPECIES_BY_TYPE[kind]
            assert entry[2] == level.world_name and entry[3] == "flora"
            seen_by_world[level.world_id].add(kind)

    assert seen_by_world == {
        world_id: set(primary + secondary)
        for world_id, (primary, secondary) in expected.items()
    }


def test_sonar_can_discover_primary_and_secondary_background_flora():
    from orca_game.journal import nearest_species
    from orca_game.world import Decoration

    ambient = [
        Decoration("flora-fan-coral", 100, 100),
        Decoration("flora-sea-fan", 500, 100),
    ]
    found = nearest_species([], [], (100, 100), [], radius=200, ambient=ambient)
    assert found[0][0] == "fan-coral"
    assert found[0][3] == "flora"

    next_found = nearest_species(
        [], [], (100, 100), ["fan-coral"], radius=600, ambient=ambient
    )
    assert next_found[0][0] == "sea-fan"
    assert next_found[0][3] == "flora"


def test_guardian_journal_notes_describe_implemented_boss_patterns():
    guardians = {
        entry[4]: entry[5]
        for entry in SPECIES_CATALOG
        if entry[3] == "guardian"
    }
    expected = {
        "coral-warden": ("fire-lob", ("arcing fire lobs", "two shots", "three")),
        "ruin-colossus": ("ice-spread", ("five-shard ice fan", "shortens the interval")),
        "abyss-emperor": ("dash-charge", ("telegraphs a charge", "dashes across the arena")),
        "kelp-guardian": ("radial-summon", ("three minions", "eight shards", "ten")),
        "ice-leviathan": ("teleport-barrage", ("12-projectile radial barrage", "second teleport")),
        "hadal-sovereign": ("dash-charge", ("directed projectile", "telegraphs a charge", "dashes")),
        "frost-jotunn": ("ice-spread", ("five-shard ice fan", "shortens the interval")),
    }

    assert set(guardians) == set(expected) == set(BOSS_DEFINITIONS)
    for guardian_id, (pattern, phrases) in expected.items():
        note = guardians[guardian_id].lower()
        assert BOSS_DEFINITIONS[guardian_id].pattern == pattern
        assert "guardian record" not in note
        assert all(phrase in note for phrase in phrases)

    # The current campaign boss runtime does not implement a pressure-countermeasure
    # interruption, so the Journal must not claim that the Hadal Sovereign has one.
    assert "pressure" not in guardians["hadal-sovereign"].lower()



def test_runtime_enemy_guardian_and_campaign_flora_types_have_journal_entries():
    from orca_game.bosses import BOSS_DEFINITIONS
    from orca_game.enemies import ENEMY_PALETTES
    from orca_game.journal import SPECIES_BY_GUARDIAN, SPECIES_BY_TYPE
    from orca_game.world import create_campaign_level

    enemy_types = set(ENEMY_PALETTES)
    missing_enemies = enemy_types - set(SPECIES_BY_TYPE)
    assert not missing_enemies, f"Enemy types missing Journal entries: {sorted(missing_enemies)}"

    guardian_ids = set(BOSS_DEFINITIONS)
    missing_guardians = guardian_ids - set(SPECIES_BY_GUARDIAN)
    assert not missing_guardians, f"Guardian IDs missing Journal entries: {sorted(missing_guardians)}"

    campaign_flora = {
        decoration.kind
        for level_number in range(1, 22)
        for decoration in create_campaign_level(level_number).decorations
        if decoration.kind.startswith("flora-")
    }
    missing_flora = campaign_flora - set(SPECIES_BY_TYPE)
    assert not missing_flora, f"Campaign flora missing Journal entries: {sorted(missing_flora)}"
    assert all(SPECIES_BY_TYPE[kind][3] == "flora" for kind in campaign_flora)
