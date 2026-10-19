#!/usr/bin/env python3
"""Convert SVG images to 1200x630 PNG social-preview images (Open Graph / Twitter cards).

Social platforms (Facebook, LinkedIn, X, most chat apps) do not render SVG link previews,
so each SVG is rasterised to a PNG with the same filename (``foo.svg`` -> ``foo.png``),
placed next to it.  ``_includes/seo.html`` automatically swaps a ``.svg`` social image for
the matching ``.png`` when that PNG exists.

The SVG is scaled to fit inside the card (keeping its aspect ratio, with a margin) and
centred on a white background.

Usage (from the repository root):
    conda run -n jared_website python scripts/svg_to_og_png.py                 # all images/*.svg
    conda run -n jared_website python scripts/svg_to_og_png.py images/foo.svg  # specific files
    conda run -n jared_website python scripts/svg_to_og_png.py --force         # ignore timestamps

Requirements: ``conda install -n jared_website -c conda-forge resvg pillow``
(``resvg`` renders these figures like a browser; ``cairosvg`` mis-renders clipped/nested
content and crashes on some Inkscape markers, so it is not used).
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = REPO_ROOT / "images"

CARD_WIDTH = 1200
CARD_HEIGHT = 630
CARD_MARGIN = 30
BACKGROUND_COLOUR = (255, 255, 255)

# SVGs in images/ that are not social-preview candidates (site icons).
EXCLUDED_NAMES = {"favicon.svg"}


def rasterise_svg(svg_path: Path, size_flag: str, size_pixels: int) -> Image.Image:
    """Rasterise an SVG with ``resvg``, fixing one dimension and keeping the aspect ratio.

    Args:
        svg_path: path of the SVG file to render.
        size_flag: ``"--width"`` or ``"--height"``, the dimension to fix.
        size_pixels: the size in pixels of that dimension.

    Returns:
        An RGBA image (transparent where the SVG draws nothing).
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_png_path = Path(temp_dir) / "render.png"
        subprocess.run(
            ["resvg", size_flag, str(size_pixels), str(svg_path), str(temp_png_path)],
            check=True,
        )
        return Image.open(temp_png_path).convert("RGBA")


def render_svg_card(svg_path: Path) -> Image.Image:
    """Render an SVG, scaled to fit the card with a margin, on a white background.

    Args:
        svg_path: path of the SVG file to render.

    Returns:
        An RGB image of exactly CARD_WIDTH x CARD_HEIGHT pixels.
    """
    max_width = CARD_WIDTH - 2 * CARD_MARGIN
    max_height = CARD_HEIGHT - 2 * CARD_MARGIN

    # Fit to the available width first; if that is too tall, fit to the height instead.
    rendered = rasterise_svg(svg_path, "--width", max_width)
    if rendered.height > max_height:
        rendered = rasterise_svg(svg_path, "--height", max_height)

    card = Image.new("RGB", (CARD_WIDTH, CARD_HEIGHT), BACKGROUND_COLOUR)
    offset_x = (CARD_WIDTH - rendered.width) // 2
    offset_y = (CARD_HEIGHT - rendered.height) // 2
    card.paste(rendered, (offset_x, offset_y), rendered)
    return card


def convert_svg(svg_path: Path, force: bool) -> None:
    """Write ``<name>.png`` next to ``<name>.svg``, unless the PNG is already up to date.

    Args:
        svg_path: path of the SVG file to convert.
        force: if True, regenerate even when the PNG is newer than the SVG.
    """
    png_path = svg_path.with_suffix(".png")
    if not force and png_path.exists() and png_path.stat().st_mtime >= svg_path.stat().st_mtime:
        print(f"up to date: {png_path.relative_to(REPO_ROOT)}")
        return

    card = render_svg_card(svg_path)
    card.save(png_path, "PNG", optimize=True)
    print(f"wrote {png_path.relative_to(REPO_ROOT)} {card.size}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "svg_paths",
        nargs="*",
        type=Path,
        help="SVG files to convert (default: every images/*.svg except site icons).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate PNGs even if they are newer than their SVG.",
    )
    args = parser.parse_args()

    if shutil.which("resvg") is None:
        raise SystemExit("resvg not found: conda install -n jared_website -c conda-forge resvg")

    if args.svg_paths:
        svg_paths = [path.resolve() for path in args.svg_paths]
    else:
        svg_paths = sorted(
            path for path in IMAGES_DIR.glob("*.svg") if path.name not in EXCLUDED_NAMES
        )

    for svg_path in svg_paths:
        convert_svg(svg_path, force=args.force)


if __name__ == "__main__":
    main()
