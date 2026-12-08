from pathlib import Path
import xml.etree.ElementTree as ET

from orca_game.sprites import CHARACTER_MANIFESTS


def test_all_playable_character_assets_are_packaged_with_matching_frame_rows():
    asset_root = Path(__file__).parents[1] / "assets" / "characters"

    for character, manifest in CHARACTER_MANIFESTS.items():
        path = asset_root / character / "sheet-classic.svg"
        root = ET.parse(path).getroot()

        assert int(root.attrib["width"]) == 4 * 384
        assert int(root.attrib["height"]) == manifest["rows"] * 256
        frame_svgs = [child for child in root if child.tag.endswith("svg")]
        assert len(frame_svgs) == 4 * manifest["rows"]
