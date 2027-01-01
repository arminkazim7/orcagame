"""Rasterize sprite atlases whose animation cells are nested SVG viewports.

SDL_image's SVG loader can interpret a nested frame's viewport as the outer
sheet viewport. Rendering each nested frame as a standalone SVG keeps every
authored animation row available and preserves vector quality.


Requirements: OG-SPRITE-002, OG-SPRITE-004.
"""

from __future__ import annotations

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

import pygame

SVG_NAMESPACE = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NAMESPACE)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _rasterize_svg(data: bytes, size: tuple[int, int]) -> pygame.Surface:
    try:
        load_sized_svg = getattr(pygame.image, "load_sized_svg", None)
        if load_sized_svg is not None:
            surface = load_sized_svg(BytesIO(data), size)
        else:
            # pygame (rather than pygame-ce) and older SDL_image builds do not
            # expose load_sized_svg. CairoSVG provides the same SVG-to-raster
            # path without requiring a platform-specific SDL_image plugin.
            import cairosvg

            png = cairosvg.svg2png(bytestring=data, output_width=size[0])
            surface = pygame.image.load(BytesIO(png))

        # convert_alpha() requires an active display mode. Sprite sheets are
        # also loaded by off-screen UI rendering and headless tests, where no
        # display surface exists. A copy retains the source alpha channel in
        # those contexts without imposing a display dependency.
        if pygame.display.get_surface() is not None:
            surface = surface.convert_alpha()
        else:
            surface = surface.copy()
    except Exception as error:
        raise pygame.error(f"Could not rasterize SVG sprite frame: {error}") from error

    if surface.get_size() == size:
        return surface

    # Both rasterizers preserve the source aspect ratio. Centre the artwork
    # inside the fixed animation-cell surface when the ratios differ.
    frame = pygame.Surface(size, pygame.SRCALPHA)
    frame.blit(
        surface,
        ((size[0] - surface.get_width()) // 2, (size[1] - surface.get_height()) // 2),
    )
    return frame


def load_svg_sprite_frames(
    path: Path,
    *,
    columns: int,
    rows: int,
    frame_size: tuple[int, int],
) -> tuple[pygame.Surface, ...]:
    """Load an SVG sprite atlas as row-major, independent frame surfaces."""
    path = Path(path)
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        raise pygame.error(f"Could not parse SVG sprite sheet {path}: {error}") from error

    expected_frames = columns * rows
    nested_frames = [
        child for child in root
        if _local_name(child.tag) == "svg"
    ]

    if not nested_frames:
        # Support a conventional flat SVG atlas as well as nested-frame sheets.
        sheet_size = (columns * frame_size[0], rows * frame_size[1])
        sheet = _rasterize_svg(ET.tostring(root, encoding="utf-8"), sheet_size)
        return tuple(
            sheet.subsurface(
                pygame.Rect(
                    column * frame_size[0],
                    row * frame_size[1],
                    frame_size[0],
                    frame_size[1],
                )
            ).copy()
            for row in range(rows)
            for column in range(columns)
        )

    if len(nested_frames) != expected_frames:
        raise pygame.error(
            f"{path} contains {len(nested_frames)} nested frames; "
            f"expected {expected_frames} ({columns} columns × {rows} rows)"
        )

    # Keep parent-level title/description/defs/style nodes. In particular,
    # gradients and other paint servers referenced by individual frames live
    # in the parent <defs> section and must travel with every standalone frame.
    shared_children = [
        child for child in list(root)
        if _local_name(child.tag) != "svg"
    ]

    root_attributes = {
        key: value
        for key, value in root.attrib.items()
        if key not in {"x", "y", "width", "height", "viewBox"}
    }

    frames: list[pygame.Surface] = []
    for frame_element in nested_frames:
        frame_attributes = dict(root_attributes)
        frame_attributes.update({
            key: value
            for key, value in frame_element.attrib.items()
            if key not in {"x", "y"}
        })
        standalone = ET.Element(root.tag, frame_attributes)

        for child in shared_children:
            standalone.append(deepcopy(child))
        for child in list(frame_element):
            standalone.append(deepcopy(child))

        svg_data = ET.tostring(
            standalone,
            encoding="utf-8",
            xml_declaration=True,
        )
        frames.append(_rasterize_svg(svg_data, frame_size))

    return tuple(frames)
