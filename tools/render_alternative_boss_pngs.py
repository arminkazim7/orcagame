#!/usr/bin/env python3
"""Rasterize and verify the seven alternate boss SVG sprite sheets."""
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

import cairosvg

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = (
    "coral-warden-ascendant",
    "ruin-colossus-echo",
    "abyss-emperor-void",
    "kelp-guardian-thorn",
    "ice-leviathan-whiteout",
    "hadal-sovereign-pressure",
    "frost-jotunn-ragnarok",
)
EXPECTED_SIZE = (2048, 3072)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def verify_png(path: Path) -> None:
    """Reject missing, malformed, incorrectly sized, or opaque sprite atlases."""
    data = path.read_bytes()
    if len(data) < 33 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a valid PNG image")
    width, height = struct.unpack(">II", data[16:24])
    bit_depth, color_type = data[24], data[25]
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"{path} has unexpected dimensions: {width}x{height}")
    if bit_depth not in (8, 16) or color_type not in (4, 6):
        raise ValueError(f"{path} must preserve an alpha channel")


for variant in VARIANTS:
    folder = ROOT / "assets" / "bosses" / variant
    source = folder / "sheet.svg"
    target = folder / "sheet.png"
    if not source.is_file():
        raise FileNotFoundError(source)

    svg = ET.parse(source).getroot()
    width = float(svg.attrib.get("width", "2048").replace("px", ""))
    height = float(svg.attrib.get("height", "3072").replace("px", ""))
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"{source} has unexpected dimensions: {width}x{height}")

    cairosvg.svg2png(
        url=str(source),
        write_to=str(target),
        output_width=2048,
        output_height=3072,
    )
    verify_png(target)
    print(f"Rendered and verified {target}")
