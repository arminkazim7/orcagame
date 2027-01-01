"""Regression tests for per-variant alternate boss atlas generation.

Requirements: OG-SPRITE-003, OG-SPRITE-004, OG-TOOL-003.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import struct

import pytest

from orca_game.boss_sprites import COLUMNS, PNG_COLUMNS, ROWS

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "render_alternative_boss_pngs.py"
SPEC = importlib.util.spec_from_file_location("render_alternative_boss_pngs", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
renderer_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer_module)


def _png_header(width: int, height: int, *, color_type: int = 6) -> bytes:
    return (
        b"\x89PNG\r\n\x1a\n"
        + struct.pack(">I", 13)
        + b"IHDR"
        + struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
        + b"\x00" * 4
    )


def _write_svg(folder: Path, width: int, height: int) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sheet.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"/>',
        encoding="utf-8",
    )


def test_custom_six_column_atlas_is_never_overwritten(tmp_path):
    variant = "ruin-colossus-echo"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 3072)  # Legacy SVG has the wrong grid and dimensions.
    target = folder / "Pixel-Art Stone Golem Animation Sheet.png"
    original = _png_header(2048, 1536)
    target.write_bytes(original)

    def forbidden_renderer(**kwargs):
        pytest.fail("renderer must not overwrite an authoritative custom PNG")

    message = renderer_module.render_variant(tmp_path, variant, forbidden_renderer)

    assert "Kept authoritative custom atlas" in message
    assert target.read_bytes() == original


def test_svg_dimensions_must_match_variant_metadata_before_render(tmp_path):
    variant = "abyss-emperor-void"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 1536)

    def forbidden_renderer(**kwargs):
        pytest.fail("invalid SVG must be rejected before rasterization")

    with pytest.raises(ValueError, match="expected 2048x3072"):
        renderer_module.render_variant(tmp_path, variant, forbidden_renderer)
    assert not (folder / "sheet.png").exists()


def test_authoritative_four_by_six_svg_renders_to_its_declared_size(tmp_path):
    variant = "abyss-emperor-void"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 3072)
    calls = []

    def fake_renderer(**kwargs):
        calls.append(kwargs)
        Path(kwargs["write_to"]).write_bytes(_png_header(
            kwargs["output_width"], kwargs["output_height"]
        ))

    message = renderer_module.render_variant(tmp_path, variant, fake_renderer)

    assert len(calls) == 1
    assert calls[0]["output_width"] == 2048
    assert calls[0]["output_height"] == 3072
    assert "4x6" in message


def test_generated_png_must_preserve_alpha_and_dimensions(tmp_path):
    variant = "frost-jotunn-ragnarok"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 3072)

    def opaque_renderer(**kwargs):
        Path(kwargs["write_to"]).write_bytes(_png_header(
            kwargs["output_width"], kwargs["output_height"], color_type=2
        ))

    with pytest.raises(ValueError, match="alpha channel"):
        renderer_module.render_variant(tmp_path, variant, opaque_renderer)


def test_custom_six_by_six_metadata_matches_both_preserved_png_sizes():
    assert renderer_module.VARIANTS["coral-warden-ascendant"] == (
        2048, 3072, 6, False
    )
    assert renderer_module.VARIANTS["ruin-colossus-echo"] == (
        2048, 1536, 6, False
    )


def test_custom_variant_rejects_ambiguous_descriptive_pngs(tmp_path):
    variant = "coral-warden-ascendant"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 3072)
    (folder / "export-a.png").write_bytes(_png_header(2048, 3072))
    (folder / "export-b.png").write_bytes(_png_header(2048, 3072))

    with pytest.raises(ValueError, match="Ambiguous custom PNG atlases"):
        renderer_module.render_variant(tmp_path, variant, lambda **kwargs: None)


def test_generated_png_dimensions_must_match_variant_metadata(tmp_path):
    variant = "kelp-guardian-thorn"
    folder = tmp_path / "assets" / "bosses" / variant
    _write_svg(folder, 2048, 3072)

    def wrong_size_renderer(**kwargs):
        Path(kwargs["write_to"]).write_bytes(_png_header(1024, 1536))

    with pytest.raises(ValueError, match="expected 2048x3072"):
        renderer_module.render_variant(tmp_path, variant, wrong_size_renderer)


def test_generator_column_metadata_stays_in_sync_with_runtime_slicing():
    for boss_id, (_, _, columns, _) in renderer_module.VARIANTS.items():
        assert columns == PNG_COLUMNS.get(boss_id, COLUMNS)
    assert ROWS == renderer_module.ROWS
