#!/usr/bin/env python3
"""Requirements: OG-TOOL-003."""

"""Rasterize only alternate boss SVGs that are authoritative for their atlas."""

from __future__ import annotations

from pathlib import Path
import struct
import xml.etree.ElementTree as ET
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
ROWS = 6
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# (width, height, columns, SVG-authoritative). The two custom Echo PNGs are
# deliberately authoritative: their SVG siblings are legacy 4x6 templates.
VARIANTS = {
    "coral-warden-ascendant": (2048, 3072, 6, False),
    "ruin-colossus-echo": (2048, 1536, 6, False),
    "abyss-emperor-void": (2048, 3072, 4, True),
    "kelp-guardian-thorn": (2048, 3072, 4, True),
    "ice-leviathan-whiteout": (2048, 3072, 4, True),
    "hadal-sovereign-pressure": (2048, 3072, 4, True),
    "frost-jotunn-ragnarok": (2048, 3072, 4, True),
}


def _svg_dimension(value: str | None, fallback: int) -> float:
    """Parse an SVG pixel dimension while allowing a px suffix."""
    if value is None:
        return float(fallback)
    return float(value.strip().removesuffix("px"))


def verify_png(
    path: Path,
    expected_size: tuple[int, int],
    columns: int,
    rows: int = ROWS,
) -> None:
    """Reject malformed, incorrectly sized, opaque, or unusable sprite atlases."""
    data = path.read_bytes()
    if len(data) < 33 or data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a valid PNG image")
    width, height = struct.unpack(">II", data[16:24])
    bit_depth, color_type = data[24], data[25]
    if (width, height) != expected_size:
        raise ValueError(
            f"{path} has unexpected dimensions: {width}x{height}; "
            f"expected {expected_size[0]}x{expected_size[1]}"
        )
    if bit_depth not in (8, 16) or color_type not in (4, 6):
        raise ValueError(f"{path} must preserve an alpha channel")
    if width < columns or height < rows:
        raise ValueError(f"{path} is too small for the {columns}x{rows} frame grid")


def render_variant(
    root: Path,
    variant: str,
    renderer: Callable[..., object],
) -> str:
    """Validate and render one SVG-authoritative variant, or verify its custom PNG."""
    if variant not in VARIANTS:
        raise KeyError(f"Unknown alternate boss variant: {variant}")
    width, height, columns, svg_authoritative = VARIANTS[variant]
    folder = root / "assets" / "bosses" / variant
    source = folder / "sheet.svg"
    target = folder / "sheet.png"
    expected_size = (width, height)

    if not svg_authoritative:
        candidates = sorted(folder.glob("*.png"))
        if target.is_file():
            authoritative_png = target
        elif len(candidates) == 1:
            authoritative_png = candidates[0]
        elif not candidates:
            raise FileNotFoundError(
                f"{variant} has an authoritative custom PNG but none exists in {folder}"
            )
        else:
            names = ", ".join(candidate.name for candidate in candidates)
            raise ValueError(
                f"Ambiguous custom PNG atlases for {variant}: {names}; "
                "select the intended atlas as sheet.png"
            )
        verify_png(authoritative_png, expected_size, columns)
        return f"Kept authoritative custom atlas {authoritative_png}"

    if not source.is_file():
        raise FileNotFoundError(source)

    svg = ET.parse(source).getroot()
    svg_size = (
        _svg_dimension(svg.attrib.get("width"), width),
        _svg_dimension(svg.attrib.get("height"), height),
    )
    if svg_size != expected_size:
        raise ValueError(
            f"{source} has unexpected dimensions: {svg_size[0]}x{svg_size[1]}; "
            f"expected {width}x{height}"
        )

    renderer(
        url=str(source),
        write_to=str(target),
        output_width=width,
        output_height=height,
    )
    verify_png(target, expected_size, columns)
    return f"Rendered and verified {target} ({columns}x{ROWS})"


def main(root: Path = ROOT, renderer: Callable[..., object] | None = None) -> None:
    if renderer is None:
        import cairosvg

        renderer = cairosvg.svg2png
    for variant in VARIANTS:
        print(render_variant(root, variant, renderer))


if __name__ == "__main__":
    main()
