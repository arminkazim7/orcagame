#!/usr/bin/env python3
"""Rasterize the seven alternate boss SVG sprite sheets without changing their artwork."""
from pathlib import Path
import cairosvg
import xml.etree.ElementTree as ET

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

for variant in VARIANTS:
    folder = ROOT / "assets" / "bosses" / variant
    source = folder / "sheet.svg"
    target = folder / "sheet.png"
    if not source.is_file():
        raise FileNotFoundError(source)

    svg = ET.parse(source).getroot()
    width = float(svg.attrib.get("width", "2048").replace("px", ""))
    height = float(svg.attrib.get("height", "3072").replace("px", ""))
    if (width, height) != (2048.0, 3072.0):
        raise ValueError(f"{source} has unexpected dimensions: {width}x{height}")

    cairosvg.svg2png(url=str(source), write_to=str(target),
                     output_width=2048, output_height=3072)
    print(f"Rendered {target}")
