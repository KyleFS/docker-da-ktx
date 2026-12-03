"""Convert Dungeon Alchemist images to .ktx2 with `toktx` from KTX-Software.

When MAX_RESOLUTION is set, toktx also resizes each image (with --resize) to
its scene's dimensions scaled to fit it (see scale.py), taken from the .json
beside it. An image without one is scaled by its own dimensions, which its scene
may not match.

Configuration is via environment variables:

    SOURCE_EXTENSIONS   image types to convert, e.g. "png,jpg,jpeg"
    TOKTX_ARGS          options passed to toktx
"""

import json
import logging
import math
import os
import shlex
import subprocess
from pathlib import Path

from PIL import Image

import scale

EXTENSIONS = {
    "." + e.strip().lower().lstrip(".")
    for e in os.environ.get("SOURCE_EXTENSIONS", "png,jpg,jpeg").split(",")
    if e.strip()
}
TOKTX_ARGS = shlex.split(
    os.environ.get(
        "TOKTX_ARGS",
        "--encode uastc --uastc_quality 2 --uastc_rdo_l 1.0 --zcmp 19 --genmipmap --target_type RGB",
    )
)
# Pillow only reads each image's size, but maps exported at a high resolution
# would still trip its guard against decompression bombs on opening.
Image.MAX_IMAGE_PIXELS = None

log = logging.getLogger(__name__)


def is_image(path: Path) -> bool:
    return path.suffix.lower() in EXTENSIONS


def target_size(src: Path, size: tuple[int, int]) -> tuple[int, int]:
    """The size to resize src, currently size, to."""
    try:
        data = json.loads(src.with_suffix(".json").read_text(encoding="utf-8-sig"))
        width, height, grid = data["width"], data["height"], data["grid"]
    except (OSError, ValueError, KeyError, TypeError):
        log.warning("No grid in %s, so %s is scaled by its own dimensions", src.with_suffix(".json").name, src)
        width, height = size
        grid = math.gcd(width, height)  # the largest square both sides are a whole number of
    f = scale.factor(width, height, grid)
    if f is None:
        raise ValueError(
            f"no scale of {width}x{height} at {grid} px a square fits MAX_RESOLUTION "
            f"{scale.MAX_RESOLUTION} in multiples of {scale.BLOCK} px"
        )
    return scale.pixels(width, f), scale.pixels(height, f)


def resize_args(src: Path) -> list[str]:
    """The toktx options to resize src with, if it needs resizing."""
    if not scale.MAX_RESOLUTION:
        return []
    with Image.open(src) as image:  # reads only the header
        current = image.size
    size = target_size(src, current)
    if size == current:
        return []
    log.info("Resizing %s from %sx%s to %sx%s", src, *current, *size)
    return ["--resize", f"{size[0]}x{size[1]}"]


def convert(src: Path, tmp: Path) -> bool:
    log.info("Converting %s", src)
    try:
        resize = resize_args(src)
    except (OSError, ValueError) as e:
        log.error("Could not size %s: %s", src, e)
        return False
    result = subprocess.run(["toktx", *TOKTX_ARGS, *resize, str(tmp), str(src)], capture_output=True, text=True)
    if result.returncode != 0:
        log.error("toktx failed (exit %s) for %s\n%s", result.returncode, src, result.stderr.strip())
        return False
    return True
