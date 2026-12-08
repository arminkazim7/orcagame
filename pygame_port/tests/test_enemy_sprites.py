from pathlib import Path
import xml.etree.ElementTree as ET


def test_original_walker_sheet_is_present_and_contains_five_rows_of_four_frames():
    path = Path(__file__).parents[1] / "assets" / "enemies" / "walker" / "sheet.svg"
    root = ET.parse(path).getroot()

    assert root.attrib["width"] == "1024"
    assert root.attrib["height"] == "1280"
    frame_svgs = [child for child in root if child.tag.endswith("svg")]
    assert len(frame_svgs) == 20
    assert "idle, move, telegraph, attack, hurt" in "".join(root.itertext())
