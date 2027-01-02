#!/usr/bin/env python3
"""Requirements: OG-TOOL-002."""

"""Install a validated 4x6 raster boss atlas into the game assets.

Example:
    python tools/integrate_boss_sprite.py /path/to/coral_warden_lifelike_prototype.png

The runtime prefers sheet.png when present and otherwise keeps using sheet.svg.
Pass --remove-svg only when you intentionally want to delete the legacy SVG.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile

import pygame

COLUMNS, ROWS, FRAME_SIZE = 4, 6, 512
EXPECTED_SIZE = (COLUMNS * FRAME_SIZE, ROWS * FRAME_SIZE)
BOSS_ID = "coral-warden"


def validate_atlas(source: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"Sprite sheet not found: {source}")
    if source.suffix.lower() != ".png":
        raise ValueError("The replacement sprite sheet must be a PNG file.")
    pygame.init()
    try:
        image = pygame.image.load(str(source))
        if image.get_size() != EXPECTED_SIZE:
            raise ValueError(
                f"Expected {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]} (4x6 512px frames); "
                f"got {image.get_width()}x{image.get_height()}."
            )
        rgba = pygame.image.tostring(image, "RGBA")
        if not any(alpha < 255 for alpha in rgba[3::4]):
            raise ValueError("PNG has no transparent pixels; export with transparency.")
    finally:
        pygame.quit()


def install(source: Path, repository_root: Path, remove_svg: bool = False) -> Path:
    source = source.expanduser().resolve()
    repository_root = repository_root.expanduser().resolve()
    validate_atlas(source)
    asset_dir = repository_root / "assets" / "bosses" / BOSS_ID
    asset_dir.mkdir(parents=True, exist_ok=True)
    target = asset_dir / "sheet.png"

    fd, temporary_name = tempfile.mkstemp(prefix=".sheet-", suffix=".png", dir=asset_dir)
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        shutil.copyfile(source, temporary)
        with temporary.open("rb") as handle:
            os.fsync(handle.fileno())
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)

    legacy_svg = asset_dir / "sheet.svg"
    if remove_svg and legacy_svg.exists():
        legacy_svg.unlink()
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="2048x3072 transparent PNG atlas")
    parser.add_argument(
        "--repo-root", type=Path, default=Path(__file__).resolve().parents[1],
        help="Repository root (defaults to parent of tools/)",
    )
    parser.add_argument(
        "--remove-svg", action="store_true",
        help="Delete the old SVG after successfully installing the PNG",
    )
    args = parser.parse_args()
    try:
        target = install(args.source, args.repo_root, args.remove_svg)
    except (OSError, ValueError, pygame.error) as error:
        print(f"Could not install boss sprite: {error}", file=sys.stderr)
        return 1
    print(f"Installed Coral Warden atlas: {target}")
    print("Runtime now prefers sheet.png over sheet.svg.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
