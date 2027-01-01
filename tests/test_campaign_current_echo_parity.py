"""Campaign-to-custom adapter parity checks for authored campaign current and sonar data. Requirements referenced by this module: OG-WORLD-001, OG-CUSTOM-005, OG-CUSTOM-006."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from orca_game.custom_level import from_campaign_level, dumps_level, loads_level, to_campaign_level
from orca_game.game import Game
from orca_game.world import create_campaign_level


CURRENT_ZONE_LEVELS = frozenset({1, 2, 3, 5, 6, 8, 10, 11, 12, 14, 19, 20, 21})
OVERLAP_CURRENT_LEVELS = frozenset({10, 11, 12, 14})


def _inactive_state(expected: object) -> object:
    if type(expected) is bool:
        return not expected
    if type(expected) is int:
        return 0 if expected != 0 else 1
    return None


def _set_current_gate_states(game: Game, document: dict, active_zone: dict | None) -> None:
    """Close every imported current gate, then optionally open one zone's gate."""
    for zone in document.get("current_zones", ()):
        for requirement in zone.get("requires", ()):
            key = str(requirement["id"])
            game.puzzle.states[key] = _inactive_state(requirement.get("state", True))
    if active_zone is not None:
        for requirement in active_zone.get("requires", ()):
            game.puzzle.states[str(requirement["id"])] = requirement.get("state", True)


def _place_player_center(game: Game, x: float, y: float) -> None:
    game.player.x = float(x) - game.player.width / 2
    game.player.y = float(y) - game.player.height / 2


def _source_current_at(document: dict, level_number: int, game: Game) -> tuple[float, float, float]:
    """Evaluate the campaign's source geometry contract against exported zone data."""
    player = game.player
    cx, cy = player.center_x, player.center_y
    px, py = float(player.x), float(player.y)
    pw, ph = float(player.width), float(player.height)
    source_uses_overlap = level_number in OVERLAP_CURRENT_LEVELS
    for zone in document.get("current_zones", ()):
        if any(
            game.puzzle.states.get(str(requirement["id"])) != requirement.get("state", True)
            for requirement in zone.get("requires", ())
        ):
            continue
        x, y = float(zone["x"]), float(zone["y"])
        width, height = float(zone["w"]), float(zone["h"])
        if source_uses_overlap:
            inside = px < x + width and px + pw > x and py < y + height and py + ph > y
        else:
            inside = x <= cx <= x + width and y <= cy <= y + height
        # The Level 11 exclusion rectangle is used by the school/companion
        # entity-current simulation, not by the authored diver-current test.
        if inside:
            return (
                float(zone["flow_x"]),
                float(zone["flow_y"]),
                float(zone.get("surf_multiplier", 1.0)),
            )
    return 0.0, 0.0, 1.0


def _update_campaign_currents(game: Game) -> None:
    update = getattr(game.puzzle, "update_currents", None)
    if callable(update):
        update(game.player)
    else:
        game.player.current_flow_x = 0.0
        game.player.current_flow_y = 0.0
        game.player.current_surf_multiplier = 1.0


def _current_tuple(game: Game) -> tuple[float, float, float]:
    return (
        float(game.player.current_flow_x),
        float(game.player.current_flow_y),
        float(game.player.current_surf_multiplier),
    )


@pytest.mark.parametrize("level_number", range(1, 22))
def test_current_import_inventory_covers_all_campaign_levels(level_number: int) -> None:
    document = from_campaign_level(create_campaign_level(level_number))
    assert bool(document["current_zones"]) is (level_number in CURRENT_ZONE_LEVELS)

    if level_number in CURRENT_ZONE_LEVELS:
        return

    restored = loads_level(dumps_level(document))
    campaign = Game(level_number=level_number)
    custom = Game(
        custom_level=to_campaign_level(restored),
        custom_objective=restored["objective"],
    )
    try:
        # Levels with no exported diver-current zone must remain clear across
        # the full authored travel lane; pressure pulses/fields are separate
        # systems and are not represented as current_zones.
        for x in (120.0, 850.0, 1750.0, 2650.0, 3550.0, 4450.0):
            for y in (180.0, 350.0, 520.0):
                _place_player_center(campaign, x, y)
                _place_player_center(custom, x, y)
                _update_campaign_currents(campaign)
                custom._update_custom_currents(custom.player)
                assert _current_tuple(custom) == pytest.approx(_current_tuple(campaign))
                assert _current_tuple(custom) == pytest.approx((0.0, 0.0, 1.0))
    finally:
        campaign.stop()
        custom.stop()


@pytest.mark.parametrize("level_number", sorted(CURRENT_ZONE_LEVELS))
def test_every_imported_current_gate_and_boundary_matches_campaign(
    level_number: int,
) -> None:
    document = loads_level(dumps_level(from_campaign_level(create_campaign_level(level_number))))
    expected_mode = "overlap" if level_number in OVERLAP_CURRENT_LEVELS else "center"
    for zone in document["current_zones"]:
        assert zone.get("mode", "center") == expected_mode, (level_number, zone["id"])
    if level_number == 11:
        # Entity-group exclusion geometry must not suppress the diver current.
        assert all(not zone.get("exclusions", []) for zone in document["current_zones"])

    campaign = Game(level_number=level_number)
    custom = Game(
        custom_level=to_campaign_level(document),
        custom_objective=document["objective"],
    )
    try:
        for zone in document["current_zones"]:
            assert zone.get("requires"), (level_number, zone["id"])
            for game in (campaign, custom):
                _set_current_gate_states(game, document, zone)

            x, y = float(zone["x"]), float(zone["y"])
            width, height = float(zone["w"]), float(zone["h"])
            cases = (
                ("inside", x + width / 2, y + height / 2),
                # The player's body overlaps the zone by one pixel, while its
                # centre remains one pixel outside the left boundary.
                ("body-overlap-edge", x - campaign.player.width / 2 + 1.0, y + height / 2),
                # A strict AABB overlap must not count when the body only
                # touches the zone boundary.
                ("body-touch-edge", x - campaign.player.width / 2, y + height / 2),
            )
            for case, cx, cy in cases:
                _place_player_center(campaign, cx, cy)
                _place_player_center(custom, cx, cy)
                campaign.puzzle.update_currents(campaign.player)
                custom._update_custom_currents(custom.player)
                expected = _source_current_at(document, level_number, campaign)
                assert _current_tuple(campaign) == pytest.approx(expected), (
                    level_number, zone["id"], case,
                )
                assert _current_tuple(custom) == pytest.approx(expected), (
                    level_number, zone["id"], case,
                )

            # Opening no prerequisite must remove every current at the same
            # in-zone position.
            for game in (campaign, custom):
                _set_current_gate_states(game, document, None)
            _place_player_center(campaign, x + width / 2, y + height / 2)
            _place_player_center(custom, x + width / 2, y + height / 2)
            campaign.puzzle.update_currents(campaign.player)
            custom._update_custom_currents(custom.player)
            assert _current_tuple(campaign) == pytest.approx((0.0, 0.0, 1.0))
            assert _current_tuple(custom) == pytest.approx((0.0, 0.0, 1.0))

        if level_number == 11:
            zone = document["current_zones"][0]
            exclusion = (2180.0, 300.0, 95.0, 90.0)
            for game in (campaign, custom):
                _set_current_gate_states(game, document, zone)
            _place_player_center(
                campaign, exclusion[0] + exclusion[2] / 2,
                exclusion[1] + exclusion[3] / 2,
            )
            _place_player_center(
                custom, exclusion[0] + exclusion[2] / 2,
                exclusion[1] + exclusion[3] / 2,
            )
            campaign.puzzle.update_currents(campaign.player)
            custom._update_custom_currents(custom.player)
            expected = _source_current_at(document, level_number, campaign)
            assert expected[0] != 0.0 or expected[1] != 0.0
            assert _current_tuple(campaign) == pytest.approx(expected)
            assert _current_tuple(custom) == pytest.approx(expected)
    finally:
        campaign.stop()
        custom.stop()


@pytest.mark.parametrize(
    ("origin", "expected_ids", "expected_intensity"),
    [
        ((1900.0, 320.0), {"sound-absorbing-wall"}, {"sound-absorbing-wall": 0.52}),
        (
            (2070.0, 210.0),
            {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
            {
                "sound-absorbing-wall": 0.52,
                "memory-west-stone": 0.90,
                "memory-east-hollow": 1.00,
            },
        ),
        (
            (2070.0, 320.0),
            {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
            {
                "sound-absorbing-wall": 0.52,
                "memory-west-stone": 0.90,
                "memory-east-hollow": 0.92,
            },
        ),
        (
            (2450.0, 320.0),
            {"sound-absorbing-wall", "memory-west-stone", "memory-east-hollow"},
            {
                "sound-absorbing-wall": 0.52 * (1.0 - 0.08),
                "memory-west-stone": 0.90,
                "memory-east-hollow": 1.00,
            },
        ),
    ],
)
def test_level_seven_material_and_absorber_obstruction_matrix_matches_campaign(
    origin: tuple[float, float],
    expected_ids: set[str],
    expected_intensity: dict[str, float],
) -> None:
    document = from_campaign_level(create_campaign_level(7))
    restored = loads_level(dumps_level(document))
    campaign = Game(level_number=7)
    custom = Game(
        custom_level=to_campaign_level(restored),
        custom_objective=restored["objective"],
    )
    try:
        # Widen only the test chamber so the source wall and both memory
        # surfaces can be exercised from both sides of the absorber.
        campaign.puzzle.chamber_bounds = (1800.0, 200.0, 900.0, 230.0)
        custom.puzzle.acoustic_memory_config["bounds"] = {
            "x": 1800.0, "y": 200.0, "w": 900.0, "h": 230.0,
        }
        _place_player_center(campaign, *origin)
        _place_player_center(custom, *origin)

        campaign.puzzle.sonar(campaign.player)
        custom.puzzle.sonar(custom.player)

        campaign_echoes = {
            item["surface_id"]: item
            for item in campaign.puzzle.recordings[-1]["echoes"]
        }
        custom_echoes = {
            item["surface_id"]: item
            for item in custom.puzzle.acoustic_recordings[-1]["echoes"]
        }
        assert set(campaign_echoes) == expected_ids
        assert set(custom_echoes) == expected_ids
        assert set(custom_echoes) == set(campaign_echoes)

        for surface_id, campaign_echo in campaign_echoes.items():
            custom_echo = custom_echoes[surface_id]
            assert custom_echo["material"] == campaign_echo["material"]
            assert custom_echo["signature"] == campaign_echo["signature"]
            assert custom_echo["intensity"] == pytest.approx(campaign_echo["intensity"])
            assert campaign_echo["intensity"] == pytest.approx(expected_intensity[surface_id])
    finally:
        campaign.stop()
        custom.stop()
