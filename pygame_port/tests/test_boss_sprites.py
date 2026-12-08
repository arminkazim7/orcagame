from pathlib import Path
import xml.etree.ElementTree as ET


def test_original_coral_warden_sheet_uses_the_shared_four_by_six_grid():
    path = Path(__file__).parents[1] / "assets" / "bosses" / "coral-warden" / "sheet.svg"
    root = ET.parse(path).getroot()

    assert root.attrib["width"] == "2048"
    assert root.attrib["height"] == "3072"
    frames = [child for child in root if child.tag.endswith("svg")]
    assert len(frames) == 24
    assert "idle, move, telegraph, attack, hurt, defeat" in "".join(root.itertext())
