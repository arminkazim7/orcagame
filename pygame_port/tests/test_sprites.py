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
