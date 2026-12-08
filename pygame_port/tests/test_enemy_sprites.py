from pathlib import Path
import xml.etree.ElementTree as ET


ENEMY_TYPES = (
    "walker",
    "flyer",
    "shooter",
    "angelfish",
    "clownfish",
    "piranha",
    "swordfish",
    "barracuda",
    "razorfin",
    "lionfish",
    "lanternfish",
    "electricRay",
    "undertowEel",
    "bubbleMine",
    "frostWisp",
)


def test_original_walker_sheet_has_five_rows_of_four_frames():
    path = Path(__file__).parents[1] / "assets" / "enemies" / "walker" / "sheet.svg"
    root = ET.parse(path).getroot()

    assert root.attrib["width"] == "1024"
    assert root.attrib["height"] == "1280"
    frame_svgs = [child for child in root if child.tag.endswith("svg")]
    assert len(frame_svgs) == 20
    assert "idle, move, telegraph, attack, hurt" in "".join(root.itertext())


def test_all_fifteen_original_enemy_sheets_are_packaged_on_the_shared_template():
    asset_root = Path(__file__).parents[1] / "assets" / "enemies"

    for enemy_type in ENEMY_TYPES:
        path = asset_root / enemy_type / "sheet.svg"
        assert path.is_file(), f"Missing original {enemy_type} sprite sheet"
        root = ET.parse(path).getroot()

        assert root.attrib["width"] == "1024"
        assert root.attrib["height"] == "1280"
        frames = [child for child in root if child.tag.endswith("svg")]
        assert len(frames) == 20
        assert "idle, move, telegraph, attack, hurt" in "".join(root.itertext())
