"""Requirements referenced by this module: OG-SPRITE-001, OG-SPRITE-002, OG-SPRITE-004, OG-SPRITE-005."""

from pathlib import Path
import xml.etree.ElementTree as ET


def test_original_orca_sheet_is_present_and_contains_seven_rows_of_four_frames():
    path = Path(__file__).parents[1] / "assets" / "characters" / "orca" / "sheet-classic.svg"
    root = ET.parse(path).getroot()

    assert root.attrib["width"] == "1536"
    assert root.attrib["height"] == "1792"
    frame_svgs = [child for child in root if child.tag.endswith("svg")]
    assert len(frame_svgs) == 28
    assert "idle, swim, swimUp, swimDown, attack, hurt, victory" in "".join(root.itertext())


def test_all_four_original_playable_character_sheets_are_packaged():
    root_dir = Path(__file__).parents[1] / "assets" / "characters"
    expected = {
        "orca": (1792, 28, "idle, swim, swimUp, swimDown, attack, hurt, victory"),
        "raccoon": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
        "octopus": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
        "fox": (1536, 24, "idle, swim, jump, fall, attack, hurt"),
    }

    for character, (height, frame_count, states) in expected.items():
        path = root_dir / character / "sheet-classic.svg"
        assert path.is_file(), f"Missing original {character} sprite sheet"
        root = ET.parse(path).getroot()
        assert root.attrib["width"] == "1536"
        assert root.attrib["height"] == str(height)
        frames = [child for child in root if child.tag.endswith("svg")]
        assert len(frames) == frame_count
        assert states in "".join(root.itertext())

def test_profile_palette_tints_are_defined_and_bounded():
    from orca_game.sprites import PALETTE_TINTS
    assert set(PALETTE_TINTS) == {"classic", "arctic", "coral", "kelp", "twilight"}
    assert PALETTE_TINTS["classic"] is None
    assert all(
        isinstance(value, tuple) and len(value) == 3
        and all(type(channel) is int and 0 <= channel <= 255 for channel in value)
        for key, value in PALETTE_TINTS.items() if key != "classic"
    )
